"""字面量伪全局扫描：全局注解的 VA 是否落在「字符串/文本块」中间。

判据（可复跑、只读）：
  以该 VA 为中心，向前最多 24 字节找 NUL 边界，向后直到 NUL；
  若这段字节整体可被 GBK 或 ASCII 连续解码（可打印字符占比 ≥0.9），
  且该 VA 不落在文本起点（即文本从 VA 之前开始），判定为「文本中段切片」。

输入：data/annotations/globals.json（含 name/type）
输出：data/status/fake_literal_globals.json
用法：python3 tools/fake_literal_globals.py [--json PATH]
"""
import argparse
import json
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXE = ROOT / 'original' / 'PAL3.exe'
ANN = ROOT / 'data' / 'annotations' / 'globals.json'
OUT = ROOT / 'data' / 'status' / 'fake_literal_globals.json'


def load_sections(data):
    pe = struct.unpack_from('<I', data, 0x3c)[0]
    nsec = struct.unpack_from('<H', data, pe + 6)[0]
    opt = pe + 24
    sizeopt = struct.unpack_from('<H', data, pe + 20)[0]
    imgbase = struct.unpack_from('<I', data, opt + 28)[0]
    sec = opt + sizeopt
    out = []
    for i in range(nsec):
        o = sec + i * 40
        name = data[o:o + 8].rstrip(b'\0').decode('ascii', 'replace')
        vsize, vaddr, rsize, raddr = struct.unpack_from('<IIII', data, o + 8)
        out.append((name, imgbase + vaddr, vsize, raddr, rsize))
    return out


def va_to_off(secs, va):
    for name, vaddr, vsize, raddr, rsize in secs:
        if vaddr <= va < vaddr + max(vsize, rsize):
            off = raddr + (va - vaddr)
            return name, off
    return None, None


def decodable(bs):
    if not bs:
        return False
    for enc in ('gbk', 'ascii'):
        try:
            s = bs.decode(enc)
        except UnicodeDecodeError:
            continue
        if not s:
            continue
        ok = sum(1 for ch in s if ch.isprintable() or ch in '\r\n\t')
        if ok / len(s) >= 0.9:
            return enc, s
    return None, None


def text_run(data, off, lo=128, hi=256):
    if off >= len(data):
        return None
    start = off
    while start > 0 and off - start < lo and data[start - 1] != 0:
        start -= 1
    end = off
    while end < len(data) and data[end] != 0:
        end += 1
        if end - off > hi:
            return None
    return start, end


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--json', default=str(OUT))
    args = ap.parse_args()
    data = EXE.read_bytes()
    secs = load_sections(data)
    ann = json.loads(ANN.read_text(encoding='utf-8'))
    rows = []
    for k, v in ann.items():
        if not re.fullmatch(r'0x[0-9a-fA-F]{6,8}', str(k)):
            continue
        va = int(k, 16)
        sec, off = va_to_off(secs, va)
        if off is None or off >= len(data):
            continue
        end = off
        while end < len(data) and data[end] != 0 and end - off <= 256:
            end += 1
        blob = data[off:end]
        if len(blob) < 4:
            continue
        enc, s = decodable(blob)
        if not enc or len(s) < 4:
            continue
        at_start = off == 0 or data[off - 1] == 0
        kind = 'string_as_scalar' if at_start else 'text_interior_slice'
        rows.append({
            'va': k, 'name': v.get('name'), 'type': v.get('type'),
            'section': sec, 'kind': kind,
            'encoding': enc, 'text': s or '',
            'value_at_va': '0x%08X' % struct.unpack_from('<I', data, off)[0],
        })
    out = {'generated_at': __import__('datetime').datetime.now().isoformat(timespec='seconds'),
           'criterion': 'global VA 落在可 GBK/ASCII 连续解码文本块中段（非起点）',
           'count': len(rows), 'rows': rows}
    Path(args.json).write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    scal = [r for r in rows if r['kind'] == 'string_as_scalar'
            and r['type'] not in ('skip',) and 'char[' not in str(r['type'])]
    print('scanned globals:', len(ann), 'text-like globals:', len(rows),
          'string-as-scalar:', len(scal))
    for r in rows[:20]:
        print(' ', r['va'], r['name'], r['type'], '->', r['text'][:24].replace('\n', ' '))
    return 0


if __name__ == '__main__':
    sys.exit(main())
