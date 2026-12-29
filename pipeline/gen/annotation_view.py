"""注解的**单一读取视图**（2026-09-20 审计 P1-5，第一批）。

# 为什么需要它

CLAUDE.md 的红线是「**codegen 不读 annotation**：codegen 只读 export 产物」，
但实测该红线在 pipeline 里已被**违反 5 文件 19+ 处**（审计报告 §2/§3）：
`emit_headers.py`（sdk_types / known_methods / template_bases / base_class / globals …）、
`ast_transform.py`、`data.py`、`collect.py`、`stage4_substitution.py`。
其中 `data.py` 自称"The ONLY place codegen reads from annotations"**已不成立**。

**本模块不改变"读不读"这个既成事实**，只做一件事：把散落的直读**收敛到一个读点**，
使"改一处字段名/路径就要动 N 处"变成"只动这里"。

# 设计原则（避免语义漂移）

* **逐处迁移、逐处验证**：每迁一处都要保证 `codegen all` 的产物**字节相同**
  （`diff -r` 验），不符即回退该处。
* 各调用点历史上对**缺字段/坏 JSON 的容错语义不同**（有的 `.get(x, {})`、有的
  `if x in entry`、有的静默 `continue`），所以本模块提供**细粒度**原语，
  由调用方保留自己的容错；**不做"统一容错"这种会改行为的合并**。
* 本模块**只做读取**，不缓存跨 run 的可变状态（除进程内惰性缓存）。
"""
import json
import os
import re

# [归一化单点律 2026-11-01] __ovl_ 后缀剥离——全部调用方统一走此函数
# 对抗审核 F2：__ovl_ 剥离散在 6 处规则互不一致（双副本分叉温床）
# 收口到此，禁止各 stage 私藏副本


def strip_ovl(name):
    """剥离 __ovl_XXXX 后缀（annotation 层 IDB 唯一性标记，生成代码用裸名）。

    归一化单点律：全部 __ovl_ 剥离必须调用此函数，禁止各处私藏正则。
    """
    return re.sub(r'__ovl_[0-9a-fA-F]+$', '', name or '')

_STRUCTS_CACHE = None
_MEMBER_NAMES_CACHE = None


def annotations_dir(store=None, project_root=None):
    """`data/annotations` 目录。

    优先级：`store.annotations_dir` → 显式 `project_root` → 源码位置推导的仓库根。
    显式 `project_root` 供接收自定义根路径的调用方（如 `TypeRegistry.build`、
    `build_annotation_overlap_table(store)`）保持原有根语义；默认路径唯一来自本模块。
    """
    if store is not None and getattr(store, 'annotations_dir', None):
        return os.path.join(str(store.annotations_dir))
    if project_root is not None:
        return os.path.join(str(project_root), 'data', 'annotations')
    return os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(
        os.path.abspath(__file__)))), 'data', 'annotations')


def structs_dir(store=None, project_root=None):
    """注解 structs 目录。优先用 `store.annotations_dir`（唯一获准读注解的模块）。"""
    return os.path.join(annotations_dir(store=store, project_root=project_root), 'structs')


def iter_struct_files(directory, sort=True):
    """按文件名排序遍历 structs/*.json（排序与历史实现一致，避免产物顺序漂移）。

    `sort=False` 供历史上直接 `glob.glob()`（未排序）且顺序会影响结果的调用方保留语义。
    """
    try:
        files = __import__('glob').glob(os.path.join(directory, '*.json'))
        return sorted(files) if sort else files
    except Exception:
        return []


SKIPPED_ANNOTATIONS = []


def load_struct(path):
    """读一个 struct JSON；坏文件返回 None（调用方可自行决定是否 continue）。

    [坏 JSON 盲区治理 2026-10-16] 坏文件**记账 + 响亮告警**（SKIPPED_ANNOTATIONS）
    ——原静默跳过是盲区（并发写半成品/控制字符会被下游静默吞掉；实测
    TaskMgr_SceneObjParam_SceneObj.json 竞态半写：check_annotations 能抓到、
    codegen 侧 iter_structs 无声跳过 ✗）。不改跳过语义（不破 codegen），但
    记账面可查（fail-visible）——`SKIPPED_ANNOTATIONS` 非空即下游应处置。
    """
    try:
        return json.loads(open(path, encoding='utf-8').read())
    except Exception as e:
        SKIPPED_ANNOTATIONS.append((path, str(e)[:120]))
        import sys
        print('[annotation_view] WARN: 坏 JSON 被跳过（记账 fail-visible）: %s -> %s'
              % (os.path.basename(path), str(e)[:80]), file=sys.stderr)
        return None


def iter_structs(directory, store=None):
    """(path, dict) 生成器，跳过坏文件 —— 与原各处的"静默 continue"语义一致。"""
    for p in iter_struct_files(directory if directory else structs_dir(store)):
        d = load_struct(p)
        if isinstance(d, dict):
            yield p, d


def member_names(directory=None, store=None):
    """所有 struct 的 `known_members[*].name` 去重集合（进程内缓存）。

    与 `stage4_substitution._load_member_names()` 的**原逻辑逐字等价**：
    只看 `known_members` 的值里 `isinstance(dict) and m.get('name')`。
    """
    global _MEMBER_NAMES_CACHE
    if _MEMBER_NAMES_CACHE is None:
        names = set()
        for _p, d in iter_structs(directory, store):
            for m in (d.get('known_members') or {}).values():
                if isinstance(m, dict) and m.get('name'):
                    names.add(m['name'])
        _MEMBER_NAMES_CACHE = names
    return _MEMBER_NAMES_CACHE



def annotation_json_path(name, store=None, project_root=None):
    """`data/annotations/<name>` 的路径（顶层注解 JSON，如 sdk_types/globals/functions）。

    提供给调用方"**自己做 exists 与读取**"的场合 —— 有些调用点对异常的捕获是**精确**
    的（例如只捕 `OSError/JSONDecodeError/TypeError`），用 `load_annotation_json`
    （宽捕获 + 返回 None）会**改变语义**；这类调用点应改用本函数取路径，保留原读取与容错。
    """
    return os.path.join(annotations_dir(store=store, project_root=project_root), name)


_ANNOTATION_JSON_CACHE = {}


def load_annotation_json(name, store=None):
    """读 `data/annotations/<name>`（如 `skip_functions.json` / `functions.json` /
    `globals.json`）。坏文件返回 None —— 与历史各处的容错一致。

    这是"**顶层注解 JSON**"的单一读点（structs/*.json 走 `iter_structs`）。
    """
    if name not in _ANNOTATION_JSON_CACHE:
        base = structs_dir(store)
        path = os.path.join(os.path.dirname(base), name)
        try:
            _ANNOTATION_JSON_CACHE[name] = json.loads(open(path, encoding='utf-8').read())
        except Exception as e:
            # [坏 JSON 盲区治理 2026-10-16] 同 load_struct：记账 + 响亮告警
            SKIPPED_ANNOTATIONS.append((path, str(e)[:120]))
            import sys
            print('[annotation_view] WARN: 坏 JSON 被跳过（记账 fail-visible）: %s -> %s'
                  % (name, str(e)[:80]), file=sys.stderr)
            _ANNOTATION_JSON_CACHE[name] = None
    return _ANNOTATION_JSON_CACHE[name]



def sm_text(m):
    """[消费端sig退役迁移 2026-11-17] sig_model结构化标注→旧signature文本格式。

    消费端唯一合法读取路径——signature/sig字段已退役(数据层已清除3759条),
    禁止直读已退役字段(用户裁定)。pending/缺失返回''(与旧读空行为一致)。
    """
    if not isinstance(m, dict):
        return ''
    sm = m.get('sig_model') or {}
    if not sm or sm.get('pending'):
        return ''
    ret = (sm.get('return') or 'void').strip()
    cc = (sm.get('cc') or '').strip()
    ps = []
    for p in (sm.get('params') or []):
        t = str(p.get('type') or '').strip()
        if not t:
            continue
        ps.append(t if t.endswith('*') or t.endswith('&') else t)
    if sm.get('varargs'):
        ps = ps + ['...']
    params = ', '.join(ps)
    _ccp = ('__%s ' % cc) if cc else ''
    return ('%s %s(%s)' % (ret, _ccp, params)).replace('  ', ' ')

def skip_functions(store=None):
    """skip 视图：只从 `store.plan` 的 skip_payload 生成（旧 `skip_functions.json` 已退役 #212）。

    返回 {小写 hex VA: payload dict}；payload 缺失的行不计入。
    """
    try:
        from pipeline.gen.data import store as _ds2
    except ImportError:
        import data as _data_mod2
        _ds2 = _data_mod2.store
    _pl = _ds2.plan
    _pl.load()
    d = {}
    for _r in list(_pl.by_va.values()) + list(_pl.external):
        _va = str(_r.get('va') or '').lower()
        _pay = _r.get('skip_payload') if isinstance(_r, dict) else None
        if not _va or not isinstance(_pay, dict):
            continue
        _key = '0x%08x' % int(_va, 16)
        d[_key] = dict(_pay)
    print('[PLAN] skip 视图=plan payload %d 条（唯一源=decompile_plan；不再读 skip_functions.json）' % len(d))
    return d


_COMPILER_INIT_CACHE = None


def compiler_init_entries(store=None):
    """[compiler_init_global 2026-12-23] 源级动态初始化全局视图（globals.json `init` 字段）。

    字段含义：
      `init`           — 源级初始化表达式；让 VC6 编译器自然生成 `_$E1` body +
                         `_$E2` 5B jmp thunk（原二进制 CRT `.data` 表引用的形态）。
      `init_functions` — 编译器为这个全局生成的两个入口 `{body:{va,size},thunk:{va,size}}`
                         （全局 -> 函数地址的绑定；`name` 从 functions.json 同 VA 条目取）。

    返回按全局 VA 升序的 list：
      [{'global_va': int, 'global_name': str, 'expr': str,
        'body': {'va': int, 'name': str|None, 'size': int|None},
        'thunk': {'va': int, 'name': str|None, 'size': int|None} | None}]
    """
    global _COMPILER_INIT_CACHE
    if _COMPILER_INIT_CACHE is not None:
        return _COMPILER_INIT_CACHE
    g = load_annotation_json('globals.json', store=store) or {}
    f = load_annotation_json('functions.json', store=store) or {}
    fn_name = {}
    for k, v in (f.items() if isinstance(f, dict) else ()):
        try:
            fn_name['0x%08x' % int(str(k), 16)] = (v or {}).get('name') if isinstance(v, dict) else None
        except Exception:
            continue
    out = []
    for k, v in (g.items() if isinstance(g, dict) else ()):
        if not isinstance(v, dict) or not v.get('init'):
            continue
        try:
            gva = int(str(k), 16)
        except Exception:
            continue
        ent = {'global_va': gva, 'global_name': v.get('name') or k,
               'expr': str(v['init']), 'body': None, 'thunk': None}
        ifs = v.get('init_functions') or {}
        for role in ('body', 'thunk'):
            r = ifs.get(role)
            if not isinstance(r, dict):
                continue
            try:
                rva = int(str(r.get('va')), 16)
            except Exception:
                continue
            ent[role] = {'va': rva,
                         'name': fn_name.get('0x%08x' % rva) or r.get('name'),
                         'size': r.get('size')}
        if ent['body'] is not None:
            out.append(ent)
    out.sort(key=lambda x: x['global_va'])
    _COMPILER_INIT_CACHE = out
    return out


_LVAR_OVERRIDES_CACHE = None

def lvar_overrides(addr, store=None):
    """[L-VAR 2026-11-11] 函数内 lvar 类型覆盖（annotation 层，无新文件）。

    数据源（两处，均为**现有函数注解的扩充字段** `lvars`）：
      ① functions.json[addr].lvars           —— 自由函数
      ② structs/<Cls>.json.methods[addr].lvars —— 类方法
    字段形态: {"v22": "CEffectSystem *", "nIndex": "int"}（变量名→诚实 C 类型）。

    取证纪律: 每条覆盖必须有编译器/使用点证据（错误消息 demanded-type、
    全部使用点形态一致），禁止猜测填充。

    返回 {var: type}；该函数无覆盖返回 {}（与 skip_functions 同语义）。
    """
    global _LVAR_OVERRIDES_CACHE
    if _LVAR_OVERRIDES_CACHE is None:
        merged = {}
        # ① 自由函数
        fns = load_annotation_json('functions.json', store=store) or {}
        for a, e in fns.items():
            if isinstance(e, dict) and isinstance(e.get('lvars'), dict):
                merged[a] = e['lvars']
        # ② 类方法（iter_structs 单点遍历）
        for _p, sd in iter_structs(None, store=store):
            for a, me in (sd.get('methods') or {}).items():
                if isinstance(me, dict) and isinstance(me.get('lvars'), dict):
                    merged[a] = me['lvars']
        _LVAR_OVERRIDES_CACHE = merged
    return _LVAR_OVERRIDES_CACHE.get(addr) or {}



def struct_path(cls_name, store=None, project_root=None):
    """`structs/<cls_name>.json` 的路径。"""
    return os.path.join(structs_dir(store, project_root=project_root), '%s.json' % cls_name)


def struct_by_class(cls_name, store=None, project_root=None):
    """按类名读一个 struct JSON。

    **语义**：与各处原写法 `if path.exists(): json.loads(path.read_text(encoding='utf-8'))`
    一致 —— 内部完成 `exists` 守卫（**缺失返回 None**），**不捕获异常**（损坏时抛出，
    由调用方自己的 `try` 决定是否容错）。故调用方应保留原有的 `try`/`if` 结构。
    """
    path = struct_path(cls_name, store=store, project_root=project_root)
    if not os.path.exists(path):
        return None
    return json.loads(open(path, encoding='utf-8').read())


def method_call_sites(cls_name, method_name, store=None):
    """Return ``methods[*].pmf_call_sites`` for one uniquely-named class method.

    The field is annotation-layer binary evidence for overloaded PMF targets:
    each entry is ``{site_va, target, kind}`` in generated-source occurrence
    order.  Missing/ambiguous methods return ``[]`` (caller must fail closed
    when it actually needs a site list).
    """
    d = struct_by_class(cls_name, store=store)
    if not isinstance(d, dict):
        return []
    hits = []
    for _addr, me in (d.get('methods') or {}).items():
        if not isinstance(me, dict):
            continue
        if strip_ovl(str(me.get('name') or '')) == str(method_name or ''):
            hits.append(me)
    if len(hits) != 1:
        return []
    sites = hits[0].get('pmf_call_sites')
    return sites if isinstance(sites, list) else []


_TEMPLATE_BASES_CACHE = None


def template_bases():
    """`data/annotations/template_bases.json`（进程内缓存）。

    **语义与三处原读取一致：不捕获异常** —— 文件缺失或损坏时**同样抛出**
    （原代码是 `if exists: with open: json.load`，没有 try 包裹）。
    这也意味着调用方仍需自行决定是否容错（本模块不替它们做决定）。
    注意：与原代码一致，这里**不指定 encoding**（保持逐字行为）。
    """
    global _TEMPLATE_BASES_CACHE
    if _TEMPLATE_BASES_CACHE is None:
        path = os.path.join(os.path.dirname(structs_dir()), 'template_bases.json')
        with open(path) as _f:
            _TEMPLATE_BASES_CACHE = json.load(_f)
    return _TEMPLATE_BASES_CACHE


def template_bases_path():
    """`template_bases.json` 的路径（供调用方先做 exists 判断，保持原有守卫语义）。"""
    return os.path.join(os.path.dirname(structs_dir()), 'template_bases.json')


def reset_caches():
    """测试用：清空进程内缓存。"""
    global _STRUCTS_CACHE, _MEMBER_NAMES_CACHE
    _STRUCTS_CACHE = None
    _MEMBER_NAMES_CACHE = None
    _ANNOTATION_JSON_CACHE.clear()
    global _TEMPLATE_BASES_CACHE
    _TEMPLATE_BASES_CACHE = None
    global _COMPILER_INIT_CACHE
    _COMPILER_INIT_CACHE = None


def base_names(info):
    """基类名列表 —— **唯一真相源读点**（读 `bases`，不读已废弃的 `base_class`）。

    [真相源迁移 2026-10-20] `base_class`（早期单继承·纯名字）与 `bases`
    （后期 MI 专项·{name,offset}）两字段**名字信息完全冗余**（15/15 重叠一致），
    `bases` 是超集（含 MI 偏移）⇒ 统一到 `bases`，`base_class` 已删除。

    消费方一律经本函数取基类名，禁止直读字段（防双副本分叉复发）。
    """
    if not isinstance(info, dict):
        return []
    bs = info.get('bases')
    out = []
    if isinstance(bs, list):
        for x in bs:
            if isinstance(x, dict):
                n = x.get('name')
                if n:
                    out.append(str(n))
            elif x:
                out.append(str(x))
    return out

def base_entries(info):
    """基类（含 MI 偏移）—— 需要偏移的场景用这个。"""
    if not isinstance(info, dict):
        return []
    bs = info.get('bases')
    return [x for x in bs if isinstance(x, dict) and x.get('name')] if isinstance(bs, list) else []

def base_offset_map(cls_name, store=None):
    """当前类的**非零**基类偏移：`{基类名: offset}`（由 `bases` 派生，不硬编码类/名）。

    供 `stage4` 的 F2 offset 形接线用：把「本类有哪些非零基类」从注解数据推出来，
    取代写死的 `{('CCBRoleState','TaskMgr_SceneObjParam_SceneObj'): 40}`。
    零偏移基类不入表（+0 基类不走 offset 形）。
    """
    info = struct_by_class(cls_name, store=store)
    out = {}
    for x in base_entries(info):
        off = x.get('offset')
        if isinstance(off, int) and off > 0:
            out[str(x.get('name'))] = off
    return out


def ancestor_names(cls_name, store=None, _seen=None):
    """当前类的全部祖先名（传递闭包，防环）。

    供「fn-ptr 限定形」判定用：哪些名字是当前类型的基类/祖先。
    读 `bases`（经 `base_names`），不读退役字段。
    """
    seen = _seen if _seen is not None else set()
    if cls_name in seen:
        return set()
    seen.add(cls_name)
    out = set()
    info = struct_by_class(cls_name, store=store)
    for b in base_names(info):
        if b in seen:
            continue
        out.add(b)
        out |= ancestor_names(b, store=store, _seen=seen)
    return out


def varargs_index(store=None):
    """sig_model.varargs=true 的索引：({名字}, {地址小写}, {(类,方法名)})。

    仅供发射端补 `...`（sm_text 不承载跨来源声明）；数据源仍是注解。
    """
    names, addrs, cls_methods = set(), set(), set()
    for a, e in (load_annotation_json('functions.json', store=store) or {}).items():
        if not isinstance(e, dict):
            continue
        sm = e.get('sig_model') or {}
        if not sm.get('varargs'):
            continue
        nm = str(e.get('name') or '').strip()
        if nm:
            names.add(nm.split('(')[0])
        try:
            addrs.add('%x' % int(str(a), 0))
        except ValueError:
            addrs.add(str(a).lower())
    try:
        for _p, d in iter_structs(None, store=store):
            cls = str(d.get('name') or '')
            for a, e in (d.get('methods') or {}).items():
                if not isinstance(e, dict):
                    continue
                sm = e.get('sig_model') or {}
                if not sm.get('varargs'):
                    continue
                nm = str(e.get('name') or '').split('(')[0].split('::')[-1]
                if nm:
                    cls_methods.add((cls, nm))
                try:
                    addrs.add('%x' % int(str(a), 0))
                except ValueError:
                    addrs.add(str(a).lower())
    except Exception:
        pass
    return names, addrs, cls_methods
