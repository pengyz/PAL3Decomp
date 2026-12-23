#!/usr/bin/env python3
"""
gbengine.dll 字节比对工具

从 VC6 编译的 .obj 提取 COFF text section，
与 original gbengine.dll 中对应函数的字节做比较。

用法:
    python tools/gbengine_compare.py --obj tools/vc6/BEZIER.obj --func "BEZIER::BEZIER(gbVec3D *)"
    python tools/gbengine_compare.py --obj tools/vc6/BEZIER.obj --all
    python tools/gbengine_compare.py --compile src/gbengine/BEZIER.cpp --all
"""

import argparse
import json
import re
import struct
import sys
import subprocess
import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent
ORIGINAL_DLL = PROJECT_ROOT / "original" / "gbengine.dll"
IDA_DIR = PROJECT_ROOT / "asm" / "gbengine_ida"
VC6_DIR = PROJECT_ROOT / "tools" / "vc6"
VC6_BIN = VC6_DIR / "Bin"
VC6_INCLUDE = VC6_DIR / "Include"
VC6_LIB = VC6_DIR / "Lib"

# gbengine.dll base address and .text section info
# Need to parse PE to get actual values
DLL_IMAGE_BASE = 0x10000000


def get_dll_text_section(dll_path):
    """Parse PE header to find .text section offset and VA."""
    with open(dll_path, 'rb') as f:
        # DOS header
        f.seek(0x3C)
        pe_offset = struct.unpack('<I', f.read(4))[0]

        # PE signature
        f.seek(pe_offset)
        sig = f.read(4)
        assert sig == b'PE\x00\x00'

        # COFF header
        machine = struct.unpack('<H', f.read(2))[0]
        num_sections = struct.unpack('<H', f.read(2))[0]
        f.read(12)  # timestamp, symbol table, num symbols
        opt_hdr_size = struct.unpack('<H', f.read(2))[0]
        f.read(2)  # characteristics

        # Skip optional header
        f.seek(pe_offset + 4 + 20 + opt_hdr_size)

        # Section headers
        for i in range(num_sections):
            name = f.read(8).rstrip(b'\x00').decode('ascii', errors='replace')
            virt_size = struct.unpack('<I', f.read(4))[0]
            virt_addr = struct.unpack('<I', f.read(4))[0]
            raw_size = struct.unpack('<I', f.read(4))[0]
            raw_offset = struct.unpack('<I', f.read(4))[0]
            f.read(16)  # relocs, line numbers, characteristics

            if name == '.text':
                return {
        'reloc_target': reloc_target,
                    'virt_addr': virt_addr,
                    'virt_size': virt_size,
                    'raw_offset': raw_offset,
                    'raw_size': raw_size,
                }

    return None


def read_dll_bytes(dll_path, rva, size, text_section):
    """Read bytes from DLL at given RVA."""
    file_offset = rva - text_section['virt_addr'] + text_section['raw_offset']
    with open(dll_path, 'rb') as f:
        f.seek(file_offset)
        return f.read(size)


def parse_coff_obj(obj_path, include_static=False):
    """Parse COFF .obj file, return dict of symbol_name -> (section_data, offset, size).

    include_static=True 时同时收 storage_class==3（STATIC）的代码符号——
    [compiler_init_global 2026-12-23] VC6 为源级全局初始化生成的 `_$E1` body /
    `_$E2` thunk 是 static 函数，只有比对侧显式纳入才能按 globals.json `init`
    的 VA 绑定对齐到原二进制（默认 False 保持既有行为不变）。
    """
    with open(obj_path, 'rb') as f:
        data = f.read()

    # COFF header
    machine = struct.unpack_from('<H', data, 0)[0]
    num_sections = struct.unpack_from('<H', data, 2)[0]
    timestamp = struct.unpack_from('<I', data, 4)[0]
    sym_table_offset = struct.unpack_from('<I', data, 8)[0]
    num_symbols = struct.unpack_from('<I', data, 12)[0]
    opt_hdr_size = struct.unpack_from('<H', data, 16)[0]

    # Parse sections
    sections = []
    sec_offset = 20 + opt_hdr_size
    for i in range(num_sections):
        name_bytes = data[sec_offset:sec_offset+8]
        virt_size = struct.unpack_from('<I', data, sec_offset+8)[0]
        virt_addr = struct.unpack_from('<I', data, sec_offset+12)[0]
        raw_size = struct.unpack_from('<I', data, sec_offset+16)[0]
        raw_offset = struct.unpack_from('<I', data, sec_offset+20)[0]
        reloc_offset = struct.unpack_from('<I', data, sec_offset+24)[0]
        num_relocs = struct.unpack_from('<H', data, sec_offset+32)[0]
        characteristics = struct.unpack_from('<I', data, sec_offset+36)[0]

        # Decode section name
        if name_bytes[0:1] == b'/':
            str_offset = int(name_bytes[1:].rstrip(b'\x00').decode('ascii'))
            str_table_offset = sym_table_offset + num_symbols * 18
            end = data.index(b'\x00', str_table_offset + str_offset)
            sec_name = data[str_table_offset + str_offset:end].decode('ascii')
        else:
            sec_name = name_bytes.rstrip(b'\x00').decode('ascii')

        sec_data = data[raw_offset:raw_offset+raw_size] if raw_offset > 0 else b''

        # Parse relocations for this section
        relocs = set()
        reloc_entries = []   # [T146/P2] 站点级目标核对用：(vaddr, type, sym_index)
        if num_relocs > 0 and reloc_offset > 0:
            for r in range(num_relocs):
                roff = reloc_offset + r * 10
                # [T146/P2 修] COFF reloc 条目布局：VirtualAddress(4) + SymbolTableIndex(4) + Type(2)
                # （PE/COFF 规范）——原实现误读为 VirtualAddress(4) + Type(2) + SymbolTableIndex(4)，
                # 导致 sym index 读成 0x60000（远超 num_symbols=60）⇒ 符号解析全失败
                # （实测 `?sym#393216`，7791/7791 落 unresolved）。
                r_vaddr = struct.unpack_from('<I', data, roff)[0]
                r_sym = struct.unpack_from('<I', data, roff + 4)[0]
                r_type = struct.unpack_from('<H', data, roff + 8)[0]
                reloc_entries.append((r_vaddr, r_type, r_sym))
                # Each relocation covers 4 bytes (32-bit address)
                for b in range(4):
                    relocs.add(r_vaddr + b)

        sections.append({
            'name': sec_name,
            'data': sec_data,
            'raw_size': raw_size,
            'characteristics': characteristics,
            'relocs': relocs,
            'reloc_entries': reloc_entries,
        })
        sec_offset += 40

    # Parse symbol table
    str_table_offset = sym_table_offset + num_symbols * 18
    symbols = []
    sym_by_index = {}   # [T146/P2] 原始符号表序号 → 名字（reloc 的 symbol index 是原始序号）
    i = 0
    while i < num_symbols:
        sym_offset = sym_table_offset + i * 18
        name_field = data[sym_offset:sym_offset+8]
        value = struct.unpack_from('<I', data, sym_offset+8)[0]
        sec_num = struct.unpack_from('<h', data, sym_offset+12)[0]
        sym_type = struct.unpack_from('<H', data, sym_offset+14)[0]
        storage_class = data[sym_offset+16]
        num_aux = data[sym_offset+17]

        # Decode symbol name
        if name_field[0:4] == b'\x00\x00\x00\x00':
            str_off = struct.unpack_from('<I', name_field, 4)[0]
            end = data.index(b'\x00', str_table_offset + str_off)
            sym_name = data[str_table_offset + str_off:end].decode('ascii', errors='replace')
        else:
            sym_name = name_field.rstrip(b'\x00').decode('ascii', errors='replace')

        sym_by_index[i] = sym_name
        symbols.append({
            'name': sym_name,
            'value': value,
            'section': sec_num,
            'type': sym_type,
            'storage_class': storage_class,
        })
        i += 1 + num_aux

    # Build function map: for each EXTERNAL/function symbol in a .text section
    functions = {}
    for sym in symbols:
        if sym['section'] <= 0:
            continue
        sec_idx = sym['section'] - 1
        if sec_idx >= len(sections):
            continue
        sec = sections[sec_idx]
        if not (sec['characteristics'] & 0x20):  # IMAGE_SCN_CNT_CODE
            continue
        # storage class 2 = EXTERNAL, type 0x20 = function
        # include_static=True 时也收 storage class 3（STATIC）的代码符号（`_$E*` 初始化体/跳板）。
        if (sym['storage_class'] == 2 or (include_static and sym['storage_class'] == 3)) and (sym['type'] & 0x20):
            functions[sym['name']] = {
                'section_idx': sec_idx,
                'offset': sym['value'],
            }

    # Calculate function sizes
    # With /Gy (COMDAT), each function is typically in its own section
    # Use the IDA-reported size as the authoritative size for comparison
    # For now, store all available bytes from offset to end of section
    for name, info in functions.items():
        sec_idx = info['section_idx']
        offset = info['offset']
        sec = sections[sec_idx]

        # Find next function in same section
        next_offset = sec['raw_size']
        for other_name, other_info in functions.items():
            if other_info['section_idx'] == sec_idx and other_info['offset'] > offset:
                if other_info['offset'] < next_offset:
                    next_offset = other_info['offset']

        size = next_offset - offset
        info['size'] = size
        info['bytes'] = sec['data'][offset:offset+size]
        # Collect relocation offsets relative to function start
        info['relocs'] = set()
        # [T146/P2] 站点级重定位明细（核对目标用）：[(rel_off, type, sym_name, addend4)]
        info['reloc_sites'] = []
        for (r_vaddr, r_type, r_sym) in sec.get('reloc_entries', ()):
            rel_off = r_vaddr - offset
            if 0 <= rel_off < size:
                info['reloc_sites'].append((rel_off, r_type,
                                            sym_by_index.get(r_sym, '?sym#%d' % r_sym),
                                            sec['data'][r_vaddr:r_vaddr+4]))
        info['reloc_sites'].sort()
        for r in sec['relocs']:
            rel_off = r - offset
            if 0 <= rel_off < size:
                info['relocs'].add(rel_off)

    return functions


def demangle_to_ida_name(mangled):
    """Try to convert mangled name to IDA-style demangled name."""
    # This is a simplified approach - we'll match by searching IDA exports
    pass


def build_ida_index():
    """Build mangled_name -> IDA data index."""
    index = {}
    if not IDA_DIR.exists():
        return index

    for json_file in IDA_DIR.glob("*.json"):
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                d = json.load(f)
            mangled = d.get('mangled_name', '')
            name = d.get('name', '')
            if mangled:
                index[mangled] = d
            if name:
                index[name] = d
        except (json.JSONDecodeError, IOError):
            continue

    return index


def reloc_site_starts(relocs):
    """[T146/P2] 把 parse_coff_obj 的字节偏移集合还原成**站点起点**列表。

    每个 COFF 重定位覆盖 4 个连续字节（parse_coff_obj 每字节入集合一次）。
    相邻站点会连成更长的游程 ⇒ **按 4 字节步进**切游程（不是一整段=1 站点，
    否则连续两站点被并成一个、目标核对少计）。游程尾部不足 4 字节的残段仍取
    起点（越界由调用方用 s0+4 > min_len 判断）。
    """
    out = []
    s = sorted(relocs)
    i = 0
    while i < len(s):
        j = i
        while j + 1 < len(s) and s[j + 1] == s[j] + 1:
            j += 1
        # 游程 s[i..j]：起点 s[i]，随后每 4 字节一个站点
        k = i
        while k <= j:
            out.append(s[k])
            k += 4
        i = j + 1
    return out


def compare_bytes(compiled, original, func_name, verbose=True, relocs=None, reloc_type_map=None,
                  va=None):
    """Compare compiled bytes against original, return match info.
    reloc_type_map: {byte_offset: reloc_type} — 用于区分 DIR32/REL32 目标地址计算。
    va: 该函数在原二进制中的 VA（REL32 目标计算所需上下文；缺省 None ⇒ REL32 站点
        落 unresolved，不猜）。
    """
    if relocs is None:
        relocs = set()
    if reloc_type_map is None:
        reloc_type_map = {}
    min_len = min(len(compiled), len(original))
    matches = 0
    diffs = []
    reloc_diffs = 0

    # [T81/P0c] 重定位目标核对（kiro 口径）：每处重定位的 4 字节值双侧比较——
    # 可解析（双值在 .text 范围内 ⇒ 目标可定位）计入 reloc_ok/total；不可解析
    # （导入/字符串/vtable）计 reloc_unresolved。每处 4 字节跳过+截断比较的判据
    # 不变（完美性判定不被此检查改变——纯计量）。
    # [T146/P2 度量校正] 原实现把 parse_coff_obj 的**字节偏移集合**（每站点 4 个
    # 偏移）逐个当站点遍历 ⇒ 每站点重复计 4 次、比较窗口错位 ⇒ ok 恒 0（实测
    # L1 490 站点全部落 unresolved）。本版按**连续 4 字节=1 站点**聚合后比较，
    # 并把「双值在界内但不同」单列为 mismatch（原实现混入 unresolved）。
    reloc_target = {'total': 0, 'ok': 0, 'mismatch': 0, 'unresolved': 0}
    # [T146/P2] PAL3.exe 节表（image base 0x400000）—— 用于判断重定位目标可解析性
    _VALID_RANGES = ((0x401000, 0x5695d0),   # .text
                     (0x56a000, 0x57f178),   # .rdata（vtable/字符串）
                     (0x580000, 0x1897000),  # .data（全局变量）
                     (0x1897000, 0x189c3ca))  # .rsrc（资源）

    def _in_any_section(v):
        return any(lo <= v < hi for lo, hi in _VALID_RANGES)

    for s0 in reloc_site_starts(relocs):
        if s0 + 4 > min_len:
            continue
        reloc_target['total'] += 1
        # [T146/P2 修] 按 reloc type 区分目标地址计算方式——
        #   type 6 (IMAGE_REL_I386_DIR32)：目标 = 4 字节值（绝对 VA）
        #   type 20 (IMAGE_REL_I386_REL32)：目标 = func_va + s0 + 4 + rel32
        # obj 的 reloc 站点值是**未链接的相对 addend**，exe 的字节是**最终指令流**——
        # 两者不可直接比较（cv == ov 恒假）。改为**只核对 exe 的目标地址是否有效**。
        # 纯计量，不改变 perfect 判据（重定位 4 字节仍是 don't-care）。
        ov = int.from_bytes(original[s0:s0+4], 'little')
        # 查该站点的 reloc type（从 reloc_sites 映射）
        rtype = reloc_type_map.get(s0, 6)  # 默认 DIR32
        if rtype == 20:  # REL32
            # [task-6 修 2026-10-15] 目标公式 +5 → **+4**（A 级）：s0 = COFF reloc
            # VirtualAddress = rel32 **操作数字段**偏移，rel32 相对**指令末尾**=
            # 字段末尾（s0+4）。实测 0x401059 `e8 42 07 00 00 call`：s0=0x0A、
            # rel32=0x742 ⇒ +4 解出 0x4017A0（=AStarPathFinder::Reset ✓），
            # +5 解出 0x4017A1（恒偏 +1 ⇒ 符号法查名字恒查不到）。rel32 读数 =
            # original[s0:s0+4]（signed）。va 缺省时不猜 ⇒ unresolved。
            rel32 = int.from_bytes(original[s0:s0+4], 'little', signed=True)
            if va is None:
                reloc_target['unresolved'] += 1  # 无函数 VA 上下文 ⇒ 不猜
            else:
                tgt = va + s0 + 4 + rel32
                if _in_any_section(tgt):
                    reloc_target['ok'] += 1        # 目标地址有效（在任一节内）
                else:
                    reloc_target['unresolved'] += 1  # 目标地址不在任何节
        else:  # DIR32 或其他
            if _in_any_section(ov):
                reloc_target['ok'] += 1        # 目标地址有效（在任一节内）
            else:
                reloc_target['unresolved'] += 1  # 目标地址不在任何节
    for i in range(min_len):
        if compiled[i] == original[i]:
            matches += 1
        elif i in relocs:
            matches += 1  # Relocation bytes are "don't care"
            reloc_diffs += 1
        else:
            diffs.append(i)

    total = max(len(compiled), len(original))
    match_pct = (matches / total * 100) if total > 0 else 0

    if verbose:
        size_match = "OK" if len(compiled) == len(original) else f"MISMATCH (compiled={len(compiled)}, original={len(original)})"
        print(f"  {func_name}:")
        print(f"    Size: {size_match}")
        reloc_info = f" (reloc_skip={reloc_diffs})" if reloc_diffs else ""
        print(f"    Match: {matches}/{total} bytes ({match_pct:.1f}%){reloc_info}")

        if diffs and len(diffs) <= 20:
            print(f"    Diffs at offsets: {diffs[:20]}")
            for off in diffs[:5]:
                print(f"      +{off:04X}: compiled=0x{compiled[off]:02X} original=0x{original[off]:02X}")
        elif diffs:
            print(f"    First 5 diffs: {diffs[:5]}")
            for off in diffs[:5]:
                print(f"      +{off:04X}: compiled=0x{compiled[off]:02X} original=0x{original[off]:02X}")

    return {
        'name': func_name,
        'compiled_size': len(compiled),
        'original_size': len(original),
        'matches': matches,
        'total': total,
        'match_pct': match_pct,
        'perfect': len(compiled) == len(original) and matches == total,
        # ROI-1（2026-09-19，长线计划）：把差异**偏移**返回出去。
        # 原先这里算完 `diffs`/`reloc_diffs` 就丢掉，是"没有任何工具能解释 partial"的根因
        # （`compare_pal3.compare_units` 拿到 res 后只取 match_pct）。**只增字段，不改判据**。
        'diffs': diffs,
        'reloc_diffs': reloc_diffs,
        'reloc_target': reloc_target,
        'first_diff': diffs[0] if diffs else None,
    }


def _is_linux():
    """Check if running on Linux."""
    return sys.platform.startswith('linux')


def _to_winpath(path):
    """Convert Unix path to Wine Z: drive path."""
    return 'Z:' + str(Path(path).resolve()).replace('/', '\\')


def compile_file(src_path, obj_path):
    """Compile a source file with VC6 (supports Linux via Wine)."""
    cl_exe = str(VC6_BIN / "CL.EXE")
    use_wine = _is_linux()

    if use_wine:
        win_include = _to_winpath(VC6_INCLUDE)
        win_proj_include = _to_winpath(PROJECT_ROOT / 'include')
        win_obj = _to_winpath(obj_path)
        win_src = _to_winpath(src_path)

        cmd = [
            'wine', cl_exe,
            '/nologo',
            '/c',        # compile only
            '/O2',       # optimize for speed
            '/Oi',       # enable intrinsic functions
            '/Ob2',      # auto-inline any suitable function
            '/GF',       # string pooling
            '/Gy',       # function-level linking
            '/Zp4',      # 4-byte struct member alignment (matches original)
            '/GX',       # enable C++ exception handling (SEH frames for new)
            '/DWINVER=0x0500',         # target Win2000+ (matches original DEVMODEA size)
            '/D_WIN32_WINNT=0x0400',   # NT4 SP4+ features
            f'/I{win_include}',
            f'/I{win_proj_include}',
            f'/Fo{win_obj}',
            win_src,
        ]
        env = os.environ.copy()
        env['WINEDEBUG'] = '-all'
    else:
        include_dirs = f"{VC6_INCLUDE};{PROJECT_ROOT / 'include'}"
        env = os.environ.copy()
        env['INCLUDE'] = include_dirs
        env['LIB'] = str(VC6_LIB)

        cmd = [
            cl_exe,
            '/nologo',
            '/c',        # compile only
            '/O2',       # optimize for speed
            '/Oi',       # enable intrinsic functions
            '/Ob2',      # auto-inline any suitable function
            '/GF',       # string pooling
            '/Gy',       # function-level linking
            '/Zp4',      # 4-byte struct member alignment (matches original)
            '/GX',       # enable C++ exception handling (SEH frames for new)
            '/DWINVER=0x0500',         # target Win2000+ (matches original DEVMODEA size)
            '/D_WIN32_WINNT=0x0400',   # NT4 SP4+ features
            f'/Fo{obj_path}',
            str(src_path),
        ]

    result = subprocess.run(cmd, capture_output=True, text=True, env=env)
    if result.returncode != 0:
        print(f"  Compilation FAILED:")
        print(f"    {result.stderr}")
        if result.stdout:
            print(f"    {result.stdout}")
        return False
    return True


def scan_dll_for_func(text_data, text_sec, compiled_bytes, relocs, min_size=20):
    """Search .text section for a function matching compiled bytes.
    Returns list of (VA, match_ratio) tuples."""
    if len(compiled_bytes) < min_size:
        return []

    results = []
    # Build a non-reloc prefix for fast searching
    prefix_bytes = bytearray()
    for i in range(min(8, len(compiled_bytes))):
        if i in relocs:
            break
        prefix_bytes.append(compiled_bytes[i])

    if len(prefix_bytes) < 3:
        return []

    prefix = bytes(prefix_bytes)
    pos = 0
    while True:
        pos = text_data.find(prefix, pos)
        if pos == -1:
            break
        # Full comparison
        compare_len = min(len(compiled_bytes), len(text_data) - pos)
        matches = 0
        total = compare_len
        for i in range(compare_len):
            if i in relocs:
                matches += 1
            elif compiled_bytes[i] == text_data[pos + i]:
                matches += 1
        ratio = matches / total if total > 0 else 0
        if ratio >= 0.85:
            va = pos + text_sec['virt_addr'] + DLL_IMAGE_BASE
            results.append((va, ratio))
        pos += 1

    return results


def main():
    parser = argparse.ArgumentParser(description='gbengine 字节比对')
    parser.add_argument('--obj', help='已编译的 .obj 文件路径')
    parser.add_argument('--compile', help='源文件路径 (自动编译)')
    parser.add_argument('--func', help='比较指定函数 (IDA名称)')
    parser.add_argument('--all', action='store_true', help='比较 .obj 中所有函数')
    parser.add_argument('--scan', action='store_true', help='对未在IDA索引中的函数扫描DLL匹配')
    parser.add_argument('--verbose', '-v', action='store_true', help='详细输出')
    args = parser.parse_args()

    if not args.obj and not args.compile:
        parser.print_help()
        sys.exit(1)

    # Compile if needed
    obj_path = args.obj
    if args.compile:
        src_path = Path(args.compile)
        if not src_path.is_absolute():
            src_path = PROJECT_ROOT / src_path
        obj_path = str(VC6_DIR / (src_path.stem + '.obj'))
        print(f"[*] 编译 {src_path.name} ...")
        if not compile_file(src_path, obj_path):
            sys.exit(1)
        print(f"    -> {obj_path}")

    # Parse original DLL
    print(f"[*] 解析 original/gbengine.dll ...")
    text_sec = get_dll_text_section(ORIGINAL_DLL)
    if not text_sec:
        print("[!] 找不到 .text section")
        sys.exit(1)
    print(f"    .text: VA=0x{text_sec['virt_addr']:X}, size=0x{text_sec['virt_size']:X}, file_offset=0x{text_sec['raw_offset']:X}")

    # Parse .obj
    print(f"[*] 解析 .obj ...")
    functions = parse_coff_obj(obj_path)
    print(f"    找到 {len(functions)} 个函数符号")

    # Build IDA index
    print(f"[*] 构建 IDA 索引 ...")
    ida_index = build_ida_index()
    print(f"    索引 {len(ida_index)} 个条目")

    # Load .text for scan mode
    text_data = None
    if args.scan:
        with open(ORIGINAL_DLL, 'rb') as f:
            f.seek(text_sec['raw_offset'])
            text_data = f.read(text_sec['raw_size'])

    # Compare
    results = []
    scan_results = []
    skipped = []
    for mangled_name, func_info in sorted(functions.items()):
        # Look up in IDA index by mangled name
        ida_data = ida_index.get(mangled_name)

        if args.func:
            if ida_data and args.func not in ida_data.get('name', '') and args.func not in mangled_name:
                continue
            elif not ida_data and args.func not in mangled_name:
                continue

        if ida_data:
            addr = int(ida_data['address'], 16)
            rva = addr - DLL_IMAGE_BASE
            orig_size = ida_data['size_bytes']

            # Read original bytes
            orig_bytes = read_dll_bytes(ORIGINAL_DLL, rva, orig_size, text_sec)

            # Use IDA size as authoritative - trim compiled bytes to match
            compiled_bytes = func_info['bytes'][:orig_size]

            # Compare (pass relocation info to skip reloc bytes)
            result = compare_bytes(compiled_bytes, orig_bytes, ida_data['name'],
                                   verbose=True, relocs=func_info.get('relocs', set()),
                                   va=addr)
            results.append(result)
        elif args.scan and text_data and func_info['size'] >= 20:
            # Scan DLL .text for this function
            matches = scan_dll_for_func(text_data, text_sec, func_info['bytes'],
                                        func_info.get('relocs', set()))
            if len(matches) == 1:
                va, ratio = matches[0]
                # Do full comparison at this address
                rva = va - DLL_IMAGE_BASE
                orig_bytes = read_dll_bytes(ORIGINAL_DLL, rva, func_info['size'], text_sec)
                result = compare_bytes(func_info['bytes'], orig_bytes, f"{mangled_name} @0x{va:08X}",
                                       verbose=True, relocs=func_info.get('relocs', set()),
                                       va=va)
                scan_results.append(result)
            elif len(matches) > 1:
                if args.verbose:
                    addrs = [f"0x{m[0]:08X}({m[1]*100:.0f}%)" for m in matches[:3]]
                    print(f"  [AMBIGUOUS] {mangled_name} -> {addrs}")
            else:
                skipped.append(mangled_name)
        else:
            skipped.append(mangled_name)

    # Summary
    all_results = results + scan_results
    if all_results:
        perfect = sum(1 for r in all_results if r['perfect'])
        print(f"\n[*] 总结: {perfect}/{len(all_results)} 函数完全匹配")
        avg_match = sum(r['match_pct'] for r in all_results) / len(all_results)
        print(f"    平均匹配率: {avg_match:.1f}%")
        if scan_results:
            scan_perfect = sum(1 for r in scan_results if r['perfect'])
            print(f"    (其中扫描匹配: {scan_perfect}/{len(scan_results)})")
    if skipped and not args.func:
        if not results and not scan_results:
            print(f"\n[!] 没有匹配的函数。")
        if args.verbose or (not results and not scan_results):
            print(f"    未匹配符号 ({len(skipped)}):")
            for name in skipped[:5]:
                print(f"      {name}")


if __name__ == '__main__':
    main()


# [PlanB-T3 2026-10-30] 尾跳 L1 空洞补环判据核心——尾跳族（5B E9 rel32）
# 原判据只证 E9 一字节（rel32=reloc don't-care）=假 L1 温床；补环=目标符号等同门。
def is_tail_jump_form(orig_bytes):
    """尾跳族形判据：恰 5 字节且首字节 E9（jmp rel32 全函数体）。"""
    try:
        return len(orig_bytes) == 5 and orig_bytes[0] == 0xE9
    except Exception:
        return False


def decide_tail_jump_verdict(perfect_so_far, orig_bytes, our_target_name, orig_target_name,
                             names_match=None):
    """尾跳补环裁决：perfect 须叠加目标符号等同；不等/未解=partial（不准确=不判定）。
    names_match：可注等价判据（默认名串==；接线用 _rsite_names_match 归一形）。"""
    if not perfect_so_far:
        return 'partial'
    if not is_tail_jump_form(orig_bytes):
        return 'perfect'
    if not (our_target_name and orig_target_name):
        return 'partial'
    eq = (names_match(our_target_name, orig_target_name) if names_match
          else our_target_name == orig_target_name)
    return 'perfect' if eq else 'partial'


# [PlanB-T2a 2026-10-30] 重定位目标类别一致判定（纯计量）——exp 缺名时双证：
# 我方符号形（mangled 语义）× 原方目标地址段 ⇒ class_ok/class_mismatch/unresolved。
# 类别一致≠名等（不准确=不判定）⇒ 新桶纯计量，不入 ok。
def _sym_class(sym):
    """R2a-2 大类格（28/60 假阳根因修）：storage 三形归一（iat/const/data）。
    段界实测：.rdata 0x56A000-0x580000 含 IAT 槽+__real@ 常量池+const 全局。"""
    s = sym or ''
    if s.startswith('__imp_'):            # __imp__ / __imp_? 双形 mangled 导入
        return 'storage'
    if s.startswith('__real@'):           # 浮点常量池（compiler 合成）
        return 'storage'
    if s.startswith('??_C@'):             # 第五形：字符串字面量 mangled（R2a-3c 14/17）
        return 'storage'
    if s.startswith('?g_') or '@@3' in s:
        return 'storage'
    if s.startswith('??3@') or s.startswith('??2@'):
        return 'crt'
    if s.startswith('_') and not s.startswith('?'):
        return 'crt'
    return 'unknown'


def _tgt_class(t):
    if 0x540000 <= t < 0x56A000:
        return 'crt'                      # CRT 供给段（.rdata 起点 0x56A000 实测）
    if t < 0x401000 or t >= 0x56A000:
        return 'storage'                  # rdata/data/bss/动态池
    return 'code'


def classify_reloc_target(tgt, sym):
    """单侧类别视图（符号形优先，地址段回退）。"""
    return _sym_class(sym) if _sym_class(sym) != 'unknown' else _tgt_class(tgt)


def class_agree_bucket(tgt, sym):
    """双证桶：类别一致=class_ok；相斥=class_mismatch；不可判=unresolved。"""
    sc, tc = _sym_class(sym), _tgt_class(tgt)
    if sc == 'unknown' or tc == 'unknown':
        return 'unresolved'
    # 大类格：storage 三形（iat/const/data）互认——rdata 同居三类（段界实测）
    return 'class_ok' if sc == tc else 'class_mismatch'


# [R2a-3 2026-10-30] unresolved 32 收敛二件：$L 局部标签自指向 + sub_ 自动名兜底。
def is_self_local(func_va, func_size, tgt):
    """$L 局部标签目标=本函数界内 ⇒ 自局部（无跨实体归属风险）。"""
    return func_va <= tgt < func_va + func_size


def fallback_autoname(tgt):
    """va_idx 缺自动名兜底：IDA 自动名形 sub_XXXXXXXX。"""
    return 'sub_%X' % tgt if tgt < 0x10000000 else None   # IDA 自动名无填充形


def is_self_local_sym(sym):
    """$L 前缀=MSVC 静态局部标签（工具链语义自证自局部，A 级）。"""
    return (sym or '').startswith('$L')


def sym_direct_name(sym):
    """?Name@@... mangled 形直接抽名（mangled_map 缺键兜底）。"""
    import re
    m = re.match(r'\?(\w+)@@', sym or '')
    return m.group(1) if m else None


# [R2a-4 2026-10-31] 直名等同门——unresolved 3 逐案收敛（exp 有名、mangled_map 缺键）。
# 三案实测（2026-10-30 s4_baseline rsite_unresolved_samples，2026-10-31 逐案定谳）：
#   0x535600→0x535650  UISceneFrm::InitTemplateStrings(void)  vs ?InitTemplateStrings@UISceneFrm@@QAEPADXZ
#     根因：decomp 签名返回型 LPSTR 与 mangler 键拼写差 ⇒ mangled_map 缺键；同实体。
#   0x443CA0→0x4022E0  GRPinput::GetCursorPos(int)            vs ?GetCursorPos@GRPinput@@QAEHPAUtagPOINT@@@Z
#     根因：显示名参表 (int) 与真实形 (LPPOINT*) 不符（corpus 显示名参表不可靠）；同实体。
#   0x41C170→0x41C1E0  ScriptPoolPage_Alloc（裸名）           vs ?ScriptPoolPage_Alloc@_Console@@QAEXXZ
#     根因：build_mangled_map 跳过无 '::' 裸名条目；decomp 签名 (_Console *this) 与 sym 类双证；同实体。
# 判据纯计量（名字层），不改 perfect 判据；「不准确=不判定」——bare 形须叠加 sig this 类复核。
def sym_display_name(sym):
    """mangled 直解显示名形：'?M@C@@...'→'C::M'；'?M@@...'→'M'；其余 None。"""
    m = re.match(r'^\?(\w+)@(\w+)@@', sym or '')
    if m:
        return '%s::%s' % (m.group(2), m.group(1))
    m = re.match(r'^\?(\w+)@@', sym or '')
    return m.group(1) if m else None


def strip_param_list(n):
    """剥尾参表（任意形）：'C::M(int)'→'C::M'。
    corpus 显示名参表实测不可靠（'GRPinput::GetCursorPos(int)' 真实形为 (LPPOINT*)）
    ⇒ 剥表比对是精度改进，非放宽。"""
    return re.sub(r'\s*\([^()]*\)\s*$', '', (n or '').strip())


def sig_this_class(sig):
    """Hex-Rays 签名 this 类抽取：'void __thiscall(_Console *this)'→'_Console'。"""
    m = re.search(r'\(\s*(?:const\s+)?(\w+)\s*\*\s*this', sig or '')
    return m.group(1) if m else None


def rsite_sym_name_equiv(exp_name, sym, sig=None):
    """直名等同门（R2a-4）：'strict'（限定归一相等）| 'bare'（exp 未限定 + 方法名相等
    + sig this 类与 sym 类一致）| None（不判定）。"""
    ours = sym_display_name(sym)
    if not ours:
        return None
    e, o = strip_param_list(exp_name), strip_param_list(ours)
    if e and e == o:
        return 'strict'
    if e and '::' not in e and '::' in o:
        cls, meth = o.split('::', 1)
        if e == meth and sig_this_class(sig) == cls:
            return 'bare'
    return None
