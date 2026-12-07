"""导出面补声明（#553）：被代码引用的数据符号，按引用宽度推出 C 声明类型。

纯函数，供 export_full 与单测共用；判据只有「有没有代码 xref + 数据字节/宽度」，
不含任何符号名字面量表。
"""
import re

_C_IDENT = re.compile(r'^[A-Za-z_][A-Za-z0-9_]*$')


def is_c_ident(name):
    return bool(name) and bool(_C_IDENT.match(name))


def _as_c_string(data):
    """data 是「可读 ASCII 串 + NUL 结尾（允许尾部 padding）」时返回长度，否则 None。"""
    if not data:
        return None
    end = data.find(b'\x00')
    if end <= 0:
        return None
    body = data[:end]
    if all(32 <= b < 127 or b in (9, 10, 13) for b in body):
        return end + 1
    return None


def infer_decl_type(name, data, size, strings_only=False):
    """按「引用宽度」给被引用数据符号推 C 类型。

    name  : IDB 名（必须是合法 C 标识符）
    data  : 该地址起的原始字节（可为 None）
    size  : 该地址的 item/引用宽度（字节，1/2/4/...）
    → 'char[N]' / 'unsigned char' / 'unsigned short' / 'unsigned long' / 'char[N]' / None
    只有「有 xref」由调用方判断；本函数只看形态。
    """
    if not is_c_ident(name):
        return None
    n = _as_c_string(data or b'')
    if n:
        return 'char[%d]' % n
    if strings_only:
        return None
    w = int(size or 0)
    if w == 1:
        return 'unsigned char'
    if w == 2:
        return 'unsigned short'
    if w == 4:
        return 'unsigned long'
    if w > 4:
        return 'char[%d]' % w
    return None
