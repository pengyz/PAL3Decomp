#!/usr/bin/env python3
"""Validate asm_truth JSON produced for V5 assembly differential.

Contract (schema_version 1):
  unit, functions[] where each function has demangled, address ("0x..."),
  size (bytes), instructions[] with address/bytes/mnemonic/operands.
Rules checked:
  * first instruction address == function address
  * instruction addresses strictly increase and stay below VA+size
  * bytes are even-length hex and code bytes are contiguous
  * every included function's last instruction is ret/ret N
  * excluded_functions entries must carry reason and are reported, not failed
  * source_sha256 matches original/PAL3.exe when present
Exit code 0 only when every file passes.
"""
import argparse, hashlib, json, sys
from pathlib import Path

def die(where, msg, errors):
    errors.append(f"{where}: {msg}")

def check_function(path, func, errors, samples):
    where = f"{path}:{func.get('demangled') or func.get('symbol') or '?'}"
    if not func.get('demangled'):
        die(where, 'missing demangled', errors)
    try:
        va = int(str(func['address']), 0)
        size = int(func['size'])
    except (KeyError, ValueError, TypeError):
        die(where, 'bad address/size', errors); return 0
    if size <= 0:
        die(where, 'size must be > 0', errors)
    ins = func.get('instructions') or []
    if not ins:
        die(where, 'empty instructions', errors); return 0
    end = va + size
    prev_end = None
    for i, x in enumerate(ins):
        try:
            a = int(str(x['address']), 0); b = x['bytes']
            int(b, 16)
            if len(b) % 2 or not b:
                raise ValueError
        except (KeyError, ValueError, TypeError):
            die(where, f'instruction {i} bad address/bytes', errors); return 0
        n = len(b) // 2
        if not (va <= a < end):
            die(where, f'instruction {i} at 0x{a:X} outside [{va:#x},{end:#x})', errors)
        if prev_end is not None and a != prev_end:
            die(where, f'instruction {i} not contiguous: expected 0x{prev_end:X}, got 0x{a:X}', errors)
        prev_end = a + n
    last = ins[-1]
    if not str(last.get('mnemonic', '')).lower().startswith('ret'):
        die(where, f'last instruction is {last.get("mnemonic")!r}, not ret', errors)
    if i == 0 and a != va:
        die(where, f'first instruction 0x{a:X} != function 0x{va:X}', errors)
    if len(samples) < 3:
        samples.append(f"{func.get('demangled')} 0x{va:08X}+{size}  last={last.get('address')} {last.get('bytes')} {last.get('mnemonic')} {last.get('operands')}".strip())
    return len(ins)

def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('files', nargs='*', default=None)
    ap.add_argument('--exe', default='original/PAL3.exe')
    ap.add_argument('--verbose', action='store_true')
    args = ap.parse_args(argv)
    files = [Path(x) for x in args.files] if args.files else sorted(Path('data/status/asm_truth').glob('*.json'))
    if not files:
        print('FAIL: no asm_truth JSON found'); return 1
    exe_sha = None
    if Path(args.exe).exists():
        exe_sha = hashlib.sha256(Path(args.exe).read_bytes()).hexdigest()
    all_errors = []; samples = []; total_f = total_i = 0
    for p in files:
        try:
            d = json.loads(p.read_text())
        except Exception as e:
            all_errors.append(f'{p}: unreadable JSON: {e}'); continue
        if d.get('schema_version') != 1:
            die(str(p), 'schema_version must be 1', all_errors)
        if exe_sha and d.get('source_sha256') and d['source_sha256'] != exe_sha:
            die(str(p), 'source_sha256 does not match original/PAL3.exe', all_errors)
        funcs = d.get('functions') or []
        if not funcs:
            die(str(p), 'no functions', all_errors)
        for f in funcs:
            total_i += check_function(str(p), f, all_errors, samples)
            total_f += 1
        for f in d.get('excluded_functions') or []:
            if not f.get('reason'):
                die(str(p), f"excluded function {f.get('demangled')} missing reason", all_errors)
        print(f"{p}: functions={len(funcs)} excluded={len(d.get('excluded_functions') or [])} instructions={sum(len(f.get('instructions') or []) for f in funcs)}")
        if args.verbose:
            for f in (d.get('excluded_functions') or []):
                print(f"  excluded {f.get('address')} {f.get('demangled')} reason={f.get('reason')}")
    print('--- last-instruction samples ---')
    for s in samples[:3]: print(s)
    print(f"TOTAL functions={total_f} instructions={total_i} errors={len(all_errors)}")
    for e in all_errors[:50]: print('ERROR:', e)
    print('RESULT:', 'PASS' if not all_errors else 'FAIL')
    return 0 if not all_errors else 1

if __name__ == '__main__':
    sys.exit(main())
