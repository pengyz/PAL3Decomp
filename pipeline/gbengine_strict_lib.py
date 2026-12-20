#!/usr/bin/env python3
"""Build the strict gbengine import library used by the PAL3 link probe.

Why this exists
---------------
`original/PAL3.exe` contains *both* local definitions and IAT imports for a
few gbengine symbols:

  * gbLightObj::~gbLightObj (local 0x423880, IAT 0x56a200)
  * gbChain1DNode::~gbChain1DNode (local 0x4b70b0, IAT 0x56a3b4)
  * gbChain1DNode::gbChain1DNode(void) (local 0x4b7080; imported only if
    referenced, which the decomp tree does not do after the GBAPI removal)

A stock import library turns every exported symbol into *both* a short
import member thunk (`<symbol>`) and an IAT pointer (`__imp_<symbol>`).
Pulling the member for `__imp_<symbol>` therefore drags in `<symbol>` too,
which collides with the local definition and makes strict VC6 LINK fail
with LNK2005/LNK1169.  `/FORCE:MULTIPLE` only hides that conflict by
discarding the second definition; it is not a production solution.

Solution
--------
Take the ordinary import library generated from the tracked export list
(`modules/gbengine/gbengine.def`) and, for the small conflict set only:

  1. remove the plain `<symbol>` entry from both linker symbol indexes
     (the `__imp_<symbol>` entry stays);
  2. flip the short-import member's TypeInfo from IMPORT_CODE to
     IMPORT_DATA.  LINK then exports only `__imp_<symbol>` from the
     member, with no code thunk.

The import table/ordinal is unchanged, so `call dword ptr [__imp_X]`
keeps going through the IAT while local callers bind to the local
definition.  No local source definition is deleted and no `/FORCE` is
needed.  See ev_0439 / ev_0440 and the strict-link evidence in the
`loss-link` worktree.

Reproducibility
---------------
The base library is regenerated from the tracked
`modules/gbengine/gbengine.def` with the bundled MSVC6 LIB.EXE, so a
fresh checkout only needs the project toolchain + wine (same as LINK).
The base archive's descriptor members carry LIB.EXE timestamps, so
output bytes are not promised to be identical across machines; the
symbol index / import members (the behaviour that matters) are
deterministic for a given .def.
"""
import argparse
import os
import struct
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / 'pipeline'))

DEF_PATH = REPO / 'modules' / 'gbengine' / 'gbengine.def'
STRICT_LIB = REPO / 'build' / 'gbengine' / 'gbengine_strict.lib'
BASE_LIB = REPO / 'build' / 'gbengine' / 'gbengine.lib'
LIB_EXE = REPO / 'tools' / 'compilers' / 'msvc6.0' / 'Bin' / 'LIB.EXE'

# Symbols whose plain import thunks collide with local definitions.  They
# are exported from gbengine.dll by ordinal; converting the member to
# IMPORT_DATA keeps __imp_<sym> (IAT) without defining <sym>.
THUNK_FREE_SYMBOLS = (
    '??0gbChain1DNode@@QAE@XZ',
    '??1gbChain1DNode@@UAE@XZ',
    '??1gbLightObj@@UAE@XZ',
)


def _parse_members(data):
    if data[:8] != b'!<arch>\n':
        raise ValueError('not an ar archive')
    off = 8
    members = []
    while off + 60 <= len(data):
        hdr = data[off:off + 60]
        name = hdr[0:16].decode('latin1').rstrip()
        size_s = hdr[48:58].decode('ascii').strip()
        try:
            size = int(size_s or 0)
        except ValueError:
            raise ValueError('bad ar member size at %d' % off)
        if off + 60 + size > len(data):
            raise ValueError('truncated ar member at %d' % off)
        members.append({'off': off, 'hdr': hdr, 'name': name,
                        'size': size, 'body': data[off + 60:off + 60 + size]})
        off += 60 + size + (size & 1)
    return members


def _read_names(blob, n):
    names = []
    pos = 0
    for _ in range(n):
        end = blob.find(b'\0', pos)
        if end < 0:
            raise ValueError('truncated linker-member symbol name')
        names.append(blob[pos:end])
        pos = end + 1
    return names, pos


def _decode_linker_be(body):
    n = struct.unpack('>I', body[:4])[0]
    offs = list(struct.unpack('>%dI' % n, body[4:4 + 4 * n]))
    names, _pos = _read_names(body[4 + 4 * n:], n)
    return offs, names


def _encode_linker_be(offs, names):
    n = len(offs)
    out = struct.pack('>I', n)
    out += struct.pack('>%dI' % n, *offs)
    out += b''.join(x + b'\0' for x in names)
    if len(out) & 1:
        out += b'\0'
    return out


def _decode_linker_le(body):
    nm = struct.unpack('<I', body[:4])[0]
    moffs = list(struct.unpack('<%dI' % nm, body[4:4 + 4 * nm]))
    pos = 4 + 4 * nm
    ns = struct.unpack('<I', body[pos:pos + 4])[0]
    pos += 4
    idx = list(struct.unpack('<%dH' % ns, body[pos:pos + 2 * ns]))
    pos += 2 * ns
    names, _pos = _read_names(body[pos:], ns)
    return moffs, idx, names


def _encode_linker_le(moffs, idx, names):
    nm, ns = len(moffs), len(names)
    out = struct.pack('<I', nm)
    out += struct.pack('<%dI' % nm, *moffs)
    out += struct.pack('<I', ns)
    out += struct.pack('<%dH' % ns, *idx)
    out += b''.join(x + b'\0' for x in names)
    if len(out) & 1:
        out += b'\0'
    return out


def patch_import_lib_bytes(data, symbols=THUNK_FREE_SYMBOLS):
    """Return a patched copy of import-library archive bytes.

    ``symbols`` are plain (non-__imp_) symbol names to turn into
    data-only imports.  Raises ValueError if a requested symbol or its
    __imp_ counterpart cannot be found.
    """
    targets = {s.encode() if isinstance(s, str) else s for s in symbols}
    members = _parse_members(bytes(data))
    if len(members) < 2 or members[0]['name'] != '/' or members[1]['name'] != '/':
        raise ValueError('expected two leading MS linker members')

    offs0, names0 = _decode_linker_be(members[0]['body'])
    if len(offs0) != len(names0):
        raise ValueError('linker member index mismatch')
    keep0 = [i for i, x in enumerate(names0) if x not in targets]
    removed0 = {names0[i] for i in range(len(names0)) if names0[i] in targets}
    missing0 = {(b'__imp_' + s) for s in targets} - set(names0)
    if missing0:
        raise ValueError('__imp_ symbols missing from import lib: %s'
                         % sorted(x.decode('latin1') for x in missing0))

    moffs, idx, names1 = _decode_linker_le(members[1]['body'])
    keep1 = [i for i, x in enumerate(names1) if x not in targets]
    removed1 = {names1[i] for i in range(len(names1)) if names1[i] in targets}
    if removed0 != removed1:
        raise ValueError('linker members disagree on target symbols')
    missing = targets - removed0
    if missing:
        raise ValueError('symbols not found in import lib indexes: %s'
                         % sorted(x.decode('latin1') for x in missing))

    offs0_keep = [offs0[i] for i in keep0]
    new_names0 = [names0[i] for i in keep0]
    new_idx = [idx[i] for i in keep1]
    new_names1 = [names1[i] for i in keep1]

    # Sizes are independent of the offset values; compute before patching
    # the offsets.  Member headers are NOT all shifted by the same delta:
    # linker member 0 stays at its old offset while members after it move by
    # the size change of the linker members before them.
    new0_len = len(_encode_linker_be([0] * len(offs0_keep), new_names0))
    new1_len = len(_encode_linker_le([0] * len(moffs), new_idx, new_names1))
    d0 = new0_len - len(members[0]['body'])
    d1 = new1_len - len(members[1]['body'])
    new_off_by_old = {members[0]['off']: members[0]['off'],
                      members[1]['off']: members[1]['off'] + d0}
    for m in members[2:]:
        new_off_by_old[m['off']] = m['off'] + d0 + d1

    def _translate(offs):
        unknown = [o for o in offs if o not in new_off_by_old]
        if unknown:
            raise ValueError('linker member offset not at an archive member: %r'
                             % unknown[:4])
        return [new_off_by_old[o] for o in offs]

    new0 = _encode_linker_be(_translate(offs0_keep), new_names0)
    new1 = _encode_linker_le(_translate(moffs), new_idx, new_names1)
    assert len(new0) == new0_len and len(new1) == new1_len

    out = bytearray(b'!<arch>\n')
    for m, b in ((members[0], new0), (members[1], new1)):
        hdr = bytearray(m['hdr'])
        hdr[48:58] = ('%-10d' % len(b)).encode('ascii')
        out += hdr + b

    patched = set()
    for m in members[2:]:
        hdr = bytearray(m['hdr'])
        b = bytearray(m['body'])
        # COFF short import member: 20-byte header, then symbol name.
        if b[:4] == b'\x00\x00\xff\xff' and len(b) > 20:
            sym = bytes(b[20:]).split(b'\0', 1)[0]
            if sym in targets:
                ti = struct.unpack('<H', bytes(b[18:20]))[0]
                ti = (ti & ~0x3) | 1  # IMPORT_DATA
                b[18:20] = struct.pack('<H', ti)
                patched.add(sym)
        out += hdr + b
        if len(b) & 1:
            out += b'\0'
    if patched != targets:
        missing = targets - patched
        raise ValueError('import members not patched: %s'
                         % sorted(x.decode('latin1') for x in missing))
    return bytes(out)


def build_base_implib(def_path=DEF_PATH, out_path=BASE_LIB):
    """Generate the stock gbengine import library from its tracked .def."""
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    # Windows and wine both understand the native path via pc.wpath; on
    # native Windows we still pass a normal path.
    import probe_compile as pc
    cmd = [str(LIB_EXE)] if pc.NATIVE_WIN else ['wine', pc.wpath(str(LIB_EXE))]
    cmd += ['/nologo', '/MACHINE:I386', '/DEF:' + pc.wpath(str(def_path)),
            '/OUT:' + pc.wpath(str(out_path))]
    proc = __import__('subprocess').run(
        cmd, capture_output=True, text=True, errors='replace', timeout=180,
        cwd=str(REPO))
    exp_path = out_path.with_suffix('.exp')
    try:
        if exp_path.exists():
            exp_path.unlink()
    except OSError:
        pass
    if proc.returncode != 0 or not out_path.exists():
        raise RuntimeError('LIB.EXE failed to build base import lib (rc=%s): %s'
                           % (proc.returncode, (proc.stdout + proc.stderr)[-2000:]))
    return out_path


def ensure_strict_lib(out_path=STRICT_LIB, force=False, base_lib=None,
                      def_path=DEF_PATH):
    """Create (or reuse) the strict import library, returning its path.

    ``base_lib`` is an optional prebuilt stock import library (tests or
    explicit offline builds).  By default the base is regenerated from the
    tracked .def with the bundled LIB.EXE.
    """
    out_path = Path(out_path)
    sources = [Path(def_path), Path(__file__)]
    stamp = max(p.stat().st_mtime for p in sources if p.exists())
    if (not force and out_path.exists() and
            out_path.stat().st_mtime >= stamp):
        return out_path
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if base_lib is None:
        base_path = out_path.parent / ('_%s.base.lib' % out_path.stem)
        build_base_implib(def_path, base_path)
        temporary = True
    else:
        base_path = Path(base_lib)
        temporary = False
    try:
        data = base_path.read_bytes()
        out_path.write_bytes(patch_import_lib_bytes(data, THUNK_FREE_SYMBOLS))
    finally:
        if temporary:
            for p in (base_path, base_path.with_suffix('.exp')):
                try:
                    p.unlink()
                except OSError:
                    pass
    return out_path


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--def', dest='def_file', default=str(DEF_PATH))
    ap.add_argument('--base-lib', default=None,
                    help='use an existing stock import lib as input')
    ap.add_argument('--out', default=str(STRICT_LIB))
    ap.add_argument('--force', action='store_true')
    args = ap.parse_args(argv)
    p = ensure_strict_lib(Path(args.out), force=args.force,
                          base_lib=Path(args.base_lib) if args.base_lib else None,
                          def_path=Path(args.def_file))
    print('strict import library ->', p)
    return 0


if __name__ == '__main__':
    sys.exit(main())
