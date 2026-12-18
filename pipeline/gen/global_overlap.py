"""全局地址重叠检测与分解（#357）。

原理（二进制侧唯一判据，不看名字）：
  给定全局表 {addr: (name, type)} 与结构体实例表 [(base,end,name,type)]、
  成员表 {type: {offset: (member, member_type)}}：
  - 若全局 Y@Ay 落在实例 X[Ax, Ax+sizeof(S)) 内，且 S 的成员表里恰有
    offset = Ay-Ax 的成员 m，则 Y 与 X.m 是**同一存储的两个视图**；
  - 分解式：Y  ⇒  X.m（成员路径，必要时逐层下钻）；
  - 找不到精确成员 ⇒ 不是可分解视图（伪影/未标成员），返回 None。

本模块是唯一读点：stage4 引用改写、check_annotations 的 overlap 合法性
判定都调这里，避免两处各写一套地址算术（同型分叉见 gotcha_dual_copy_table_divergence）。
"""
import re

__all__ = ['union_member_path', 'build_overlap_table', 'resolve_named_global', 'member_at_offset', 'types_compatible']

_INT_FAMILY = {'int', 'unsigned int', 'dword', '__int32', 'long', 'unsigned long'}


def types_compatible(alias_type, member_type):
    """视图同一性类型判据：要求文本等价，或同为 32 位整型族；指针按基底比较。"""
    a = (alias_type or '').replace('const ', '').replace(' ', '').lower()
    m = (member_type or '').replace('const ', '').replace(' ', '').lower()
    if not a or not m:
        return False
    if a == m:
        return True
    if a in _INT_FAMILY and m in _INT_FAMILY:
        return True
    if a.endswith('*') and m.endswith('*'):
        return a[:-1] == m[:-1]
    return False


def member_at_offset(store, type_name, offset):
    """返回 (member_path, member_type) 或 None；member_path 形如 '.m' 或 '.m.x'。"""
    members = store.struct_members.get(type_name) or {}
    if offset in members:
        name, typ = members[offset]
        if name:
            return '.%s' % name, typ
        return None
    # 嵌套成员：找 <= offset 的最近成员，递归折算
    for moff in sorted(members, reverse=True):
        if moff > offset:
            continue
        name, typ = members[moff]
        if not name or moff == offset:
            continue
        rel = offset - moff
        arr = re.match(r'^([\w\s\*]+?)\[(\d+)\]$', (typ or '').strip())
        base_type = typ.strip().rstrip('*').strip()
        if arr:
            base_type = arr.group(1).strip()
            count = int(arr.group(2))
            elem_sz = store.struct_sizes.get(base_type, 0)
            if elem_sz and rel < count * elem_sz:
                idx, sub_rel = divmod(rel, elem_sz)
                if sub_rel == 0:
                    return '.%s[%d]' % (name, idx), base_type
                sub = member_at_offset(store, base_type, sub_rel)
                if sub:
                    return '.%s[%d]%s' % (name, idx, sub[0]), sub[1]
            continue
        if '*' in (typ or ''):
            continue
        if store.struct_members.get(base_type):
            sub = member_at_offset(store, base_type, rel)
            if sub:
                return '.%s%s' % (name, sub[0]), sub[1]
    return None


def build_overlap_table(store):
    """枚举所有「全局落在实例范围内且偏移命中成员」的分解。

    返回 [dict(alias, alias_addr, owner, owner_addr, offset, path, member_type)]；
    排序稳定，供 doc/回归对比。
    """
    out = []
    for key, val in sorted((store.global_addrs or {}).items(), key=lambda kv: str(kv[0])):
        if isinstance(val, int):
            name, addr = key, val
        elif isinstance(val, (tuple, list)) and len(val) >= 2:
            name, addr = val[0], val[1]
        else:
            continue
        if not name or not isinstance(addr, int):
            continue
        for base, end, owner, owner_type in store.struct_instances:
            if name == owner or not (base <= addr < end):
                continue
            if base == addr:
                continue                     # 实例自身起点：所有者本体
            hit = member_at_offset(store, owner_type, addr - base)
            if not hit:
                continue
            _at = (store.global_types or {}).get(name)
            if not types_compatible(_at, hit[1]):
                continue
            out.append(dict(alias=name, alias_addr=addr, owner=owner,
                            owner_addr=base, offset=addr - base,
                            path=hit[0], member_type=hit[1]))
            break
    return out


def resolve_named_global(name, addr, store):
    """具名全局的分解：返回替换文本 `owner.path`，不可分解返回 None。"""
    if not name or not isinstance(addr, int):
        return None
    for base, end, owner, owner_type in store.struct_instances:
        if base == addr:
            return None                      # 自身实例，独立对象
        if base < addr < end:
            hit = member_at_offset(store, owner_type, addr - base)
            if hit:
                return '%s%s' % (owner, hit[0])
    return None


def build_annotation_overlap_table(store, globals_json_path=None):
    """从注解 globals.json（地址为键）构造「全局 → 实例成员」分解表（#375）。

    与 build_overlap_table 的区别：数据源是注解（含 decomp 实际使用的具名全局），
    用于把 decomp 产出的 `g_X.member` 改写成 `owner.path.member`。
    """
    import json
    from pathlib import Path
    if globals_json_path is None:
        try:
            import annotation_view as _av
        except ImportError:
            from pipeline.gen import annotation_view as _av
        globals_json_path = _av.annotation_json_path(
            'globals.json', project_root=store.project_root)
    try:
        doc = json.load(open(globals_json_path, encoding='utf-8'))
    except Exception:
        return []
    entries = doc.get('globals') if isinstance(doc, dict) and 'globals' in doc else doc
    if not isinstance(entries, dict):
        return []
    parsed = []
    for key, val in entries.items():
        if not isinstance(val, dict):
            continue
        name, typ = val.get('name'), val.get('type') or ''
        try:
            addr = int(key, 16) if str(key).lower().startswith('0x') else int(key)
        except Exception:
            continue
        if name and isinstance(addr, int) and typ not in ('skip', 'exclude'):
            parsed.append((name, addr, typ))
    instances = list(getattr(store, 'struct_instances', []) or [])
    out = []
    names = {n for n, _a, _t in parsed}
    for name, addr, typ in parsed:
        for base, end, owner, owner_type in instances:
            if base == addr or not (base <= addr < end):
                continue
            # #375 只分解「别名自身是类/结构体类型」的视图（decomp 才会产 .member）；
            # 标量全局落在结构范围里属独立变量，改写会破坏语义（实测 sum +50）。
            if not (typ.strip() in (getattr(store, 'struct_members', {}) or {})
                    or typ.strip() in (getattr(store, 'struct_sizes', {}) or {})):
                continue
            hit = member_at_offset(store, owner_type, addr - base)
            if not hit or not types_compatible(typ, hit[1]):
                continue
            path = owner + hit[0]
            # 防自指/环：owner 路径不能等于自身
            if path == name:
                continue
            out.append(dict(alias=name, alias_addr=addr, owner=owner,
                            owner_addr=base, offset=addr - base,
                            path=hit[0], member_type=hit[1]))
            break
    return sorted(out, key=lambda r: r['alias'])


def rewrite_global_member_access(code, table):
    """把 `g_X.member` 改写成 `owner.path.member`（字符串字面量内不替换）。"""
    if not code or not table:
        return code
    parts = code.split('"')
    for i in range(0, len(parts), 2):
        seg = parts[i]
        for row in table:
            alias = row['alias']
            if alias not in seg:
                continue
            seg = re.sub(r'(?<![\w])%s(?=\s*(?:\.|->))' % re.escape(alias),
                         lambda _m, p=row['owner'] + row['path']: p, seg)
        parts[i] = seg
    return '"'.join(parts)


_INLINE_UNION_CACHE = {}


def _inline_union_variants(store):
    """注解 inline union 的合成名 → 变体表（#477，只读，不改写路径）。"""
    if _INLINE_UNION_CACHE:
        return _INLINE_UNION_CACHE
    ann_dir = getattr(store, 'annotations_dir', None)
    if ann_dir is None:
        return _INLINE_UNION_CACHE
    import json
    from pathlib import Path
    for p in Path(ann_dir, 'structs').glob('*.json'):
        try:
            d = json.loads(p.read_text(encoding='utf-8'))
        except Exception:
            continue
        if not isinstance(d, dict):
            continue
        cname = d.get('name') or p.stem
        for rec in (d.get('known_members') or {}).values():
            if not isinstance(rec, dict):
                continue
            t = rec.get('type')
            if isinstance(t, dict) and isinstance(t.get('union'), list):
                _INLINE_UNION_CACHE['_inline_%s_%s' % (cname, rec.get('name'))] = t['union']
    return _INLINE_UNION_CACHE


def union_member_path(store, owner_type, member, offset, variant=None):
    """[#477] 具名/合成 union 成员折算（只读查询，不做全局改写）。

    返回 (path, type) 或 None；path 形如 `.m_CPKTable[26794].dwPackedSize`，
    调用方负责前缀到 owner 实例（如 `gbVFileSystem.m_cpk.m_tableU`）。
    """
    union = _inline_union_variants(store).get(member) or []
    for v in union:
        if not isinstance(v, dict):
            continue
        if variant and v.get('name') != variant:
            continue
        vt = str(v.get('type') or '').strip()
        m = re.match(r'^([\w\s\*]+?)\[(\d+)\]$', vt)
        if m:
            base = m.group(1).strip()
            count = int(m.group(2))
            esz = store.struct_sizes.get(base, 0)
            if not esz or offset >= count * esz:
                continue
            idx, sub_rel = divmod(offset, esz)
            if sub_rel == 0:
                return '.%s[%d]' % (v.get('name'), idx), base
            sub = member_at_offset(store, base, sub_rel)
            if sub:
                return '.%s[%d]%s' % (v.get('name'), idx, sub[0]), sub[1]
            continue
        if offset == 0:
            return '.%s' % v.get('name'), vt
        sub = member_at_offset(store, vt, offset)
        if sub:
            return '.%s%s' % (v.get('name'), sub[0]), sub[1]
    return None
