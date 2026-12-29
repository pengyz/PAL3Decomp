"""Global data store for codegen pipeline.

Loaded once at startup, accessed by transforms via `from .data import store`.
"""
from annotation_view import base_names as _base_names, base_entries as _base_entries, sm_text as _sm_text
import json
import os
import re
import struct as _struct
from pathlib import Path


# [T1 修 2026-10-28·病灶层三问实证] 自由函数 decl 合成分类器。
# 原内联判据仅认 __thiscall/__cdecl/__stdcall：①__fastcall 静默落空档
# （Destroy__ovl_03 ⇒ 无声明 ⇒ 10 单元 C2065）②名字插在 cc 与 `(` 之间的形
# （`int __thiscall Destroy(int nMode)`）三正则皆不匹配 ⇒ 同样静默丢弃。
# __fastcall 是唯一 ABI 等价自由形（ecx 传首参=this 入口；MSVC6 禁自由 __thiscall）。
# [ev_0485 2026-12-21 实测] MSVC6 12.00.8168 对自由函数/自由 fnptr typedef 的
# __thiscall 报 error C4234（/W0..4 /w 均 exit2，无 obj）；#pragma warning(disable:4234)
# （include/pal3/ida_defs.h:301 同款）下 exit0 但静默忽略，按 cdecl 发射（与 __cdecl 同体）。
# 故此处丢 cc 按 cdecl 发射是唯一合法编译形；__fastcall 仅在 this 后无整型参数时 ABI
# 等价（float/double 仍上栈 callee ret N；第二个整型参会改走 EDX，不等价）。
_FREE_SIG_CC_RE = re.compile(r'^(.+?)\s*(__thiscall|__cdecl|__stdcall|__fastcall)\s*\((.*)\)$')
# decomp 渲染名字夹在 cc 与 ( 之间（`void __fastcall Destroy__ovl_03(int self)`）——同样合法输入
_FREE_SIG_CC_NAMED_RE = re.compile(r'^(.+?)\s*(__thiscall|__cdecl|__stdcall|__fastcall)\s+~?[A-Za-z_]\w*\s*\((.*)\)$')


def _split_free_params(params):
    """Split a C parameter list at top-level commas (works for simple sigs)."""
    out, buf, depth = [], [], 0
    for ch in params:
        if ch == '(':
            depth += 1
        elif ch == ')':
            depth -= 1
        if ch == ',' and depth == 0:
            out.append(''.join(buf).strip()); buf = []
        else:
            buf.append(ch)
    if ''.join(buf).strip():
        out.append(''.join(buf).strip())
    return out


def free_thiscall_fastcall_compatible(sig):
    """True when a free `__thiscall` signature can use `__fastcall` ABI.

    MSVC6 rejects free-function `__thiscall` (C4234) and pragma suppression
    silently emits cdecl (ev_0485).  A guarded `__fastcall` is ABI-equivalent
    only when every stack argument after the implicit `this` is float/double
    (those stay on the stack; no int/pointer argument may move to EDX), or
    when there are no stack arguments at all.  Not a substitute for a real
    member-function owner; this is only the compilable ABI carrier.
    """
    m = _FREE_SIG_CC_RE.match(sig) or _FREE_SIG_CC_NAMED_RE.match(sig)
    if not m or m.group(2) != '__thiscall':
        return False
    params = (m.group(3) or '').strip()
    if not params or params == 'void':
        return True
    if '...' in params:
        return False
    parts = _split_free_params(params)
    if len(parts) <= 1:
        return True
    for p in parts[1:]:
        t = p.strip()
        if re.search(r'[*&\[\]()]', t):
            return False
        if not re.match(r'^(?:const\s+|volatile\s+)*(?:float|double)(?:\s+(?:const|volatile))*\s*(?:[A-Za-z_]\w*)?$', t):
            return False
    return True


def free_sig_decl(name, sig):
    """自由函数前向声明合成：返回 decl 串；不适用（无 cc / 名字夹在 cc 与 ( 间）⇒ None。

    约定：sig 形如 `ret __cc(params)`（cc 与 `(` 之间不得有名字——名字取 name 字段）。
    __thiscall 不能直接出现在 MSVC6 自由函数（C4234，ev_0485）：
    - this 后只有 float/double 或无栈参数时，用 `__fastcall`（ECX=this，
      float/double 仍上栈）；ABI 等价，不再是语义降级；
    - 其余签名仍按 cdecl 发射（不可用 fastcall：第二整型参会改走 EDX），
      该残余降级由上游 free_helper 审计记录。
    this→_this；__cdecl 丢 cc；__stdcall/__fastcall 保 cc。
    """
    m = _FREE_SIG_CC_RE.match(sig) or _FREE_SIG_CC_NAMED_RE.match(sig)
    if not m:
        # [无cc默认cdecl 2026-11-18] 'bool(CHAR*, DWORD, ...)'形(hexrays对无原型
        # 函数的默认渲染, cc缺省=C调用约定)——拒收=声明缺失=C2065级联
        # (Initialize_8190×102错单元族实证)。仅对'名紧跟('形态兜底。
        m2 = re.match(r'^(.*?)\s*\((.*)\)\s*$', sig)
        if m2 and '__' not in (m2.group(1) or ''):
            return '%s %s(%s)' % ((m2.group(1) or 'int').strip() or 'int', name, (m2.group(2) or 'void').strip() or 'void')
        return None
    ret = re.sub(r'\bvirtual\s+', '', m.group(1).strip())
    cc = m.group(2)
    params = m.group(3).strip() or 'void'
    if cc == '__thiscall':
        params = re.sub(r'\bthis\b', '_this', params)
        if free_thiscall_fastcall_compatible(sig):
            return '%s __fastcall %s(%s)' % (ret, name, params)
        return '%s %s(%s)' % (ret, name, params)
    if cc == '__cdecl':
        return '%s %s(%s)' % (ret, name, params)
    return '%s %s %s(%s)' % (ret, cc, name, params)


class PlanStore:
    """`data/annotations/decompile_plan/` 三份真源的运行期查询面（#208）。

    真源只有三份文件：class_exclusions / external_exclusions / entity_decisions。
    本类**不落盘、不生成**，只在 load() 时读一次，之后按 va / class 查。
    优先级：entity > class > external（越具体越优先，命中即停）。
    """

    def __init__(self, annotations_dir):
        self.dir = str(annotations_dir) + '/decompile_plan'
        self.loaded = False
        self.by_va = {}
        self.by_class = {}
        self.external = []
        self.class_rows = []
        self._class_rules = None
        self._imported_methods = None
        import os as _os
        self.legacy = _os.environ.get('PAL3_EXCL_LEGACY') == '1'

    def load(self):
        if self.loaded:
            return
        import json as _json

        def _read(name, default):
            import os as _os
            fp = _os.path.join(self.dir, name)
            if not _os.path.exists(fp):
                return default
            with open(fp, encoding='utf-8') as f:
                return _json.load(f)

        def _rows(x):
            if isinstance(x, dict):
                return [v for v in x.values() if isinstance(v, dict)]
            return x if isinstance(x, list) else []

        self.class_rows = _rows(_read('class_exclusions.json', []))
        self.external = _rows(_read('external_exclusions.json', []))
        for r in _rows(_read('entity_decisions.json', [])):
            va = str(r.get('va', '')).lower()
            if va:
                self.by_va[va] = r
        self.all_va = set(self.by_va)
        self.external_va = set()
        for r in self.external:
            va = str(r.get('va', '')).lower()
            if va:
                self.all_va.add(va)
                self.external_va.add(va)
        for r in self.class_rows:
            nm = r.get('name')
            if nm:
                self.by_class[nm] = r
        self.loaded = True

    def from_va(self, va):
        self.load()
        return self.by_va.get(str(va).lower())

    def from_class(self, cls):
        self.load()
        return self.by_class.get(cls)

    def from_symbol(self, module, symbol):
        # 目前没有 module!symbol 形态的来源（imported_dll.json 为空），显式返回 None，
        # 不用 reason 间接判据冒充符号判据。
        self.load()
        for r in self.external:
            if r.get('module') == module and r.get('symbol') == symbol:
                return r
        return None

    def is_excluded(self, va=None, cls=None):
        """va/class 任一命中即排除（优先级由 from_* 各自保证）。"""
        if va is not None:
            _v = str(va).lower()
            if self.from_va(_v) is not None or _v in self.external_va:
                return True
        if cls and self.from_class(cls) is not None:
            return True
        return False

    # ---- 类级排除（#210 唯一实现点）----
    def _class_rules_load(self):
        """类级排除规则：class_exclusions 已含 121 类；prefix/suffix 取自
        domain_exclude.json types 段（数据），gbengine 头按声明扫描（数据源，
        非代码常量）。只在本模块内组装，不落盘。"""
        if self._class_rules is not None:
            return self._class_rules
        import json as _json
        import os as _os
        import re as _re
        import glob as _glob
        ann = _os.path.dirname(self.dir)
        names, prefixes, suffixes = set(), (), ()
        try:
            with open(_os.path.join(ann, 'domain_exclude.json'), encoding='utf-8') as f:
                _ty = (_json.load(f) or {}).get('types') or {}
            names = set(_ty.get('system_names') or [])
            prefixes = tuple(_ty.get('system_prefixes') or [])
            suffixes = tuple(_ty.get('system_suffixes') or [])
        except Exception:
            pass
        gb = set()
        proj = _os.path.dirname(_os.path.dirname(ann))  # data/annotations → 仓库根
        gbdir = _os.path.join(proj, 'include', 'gbengine')
        # 与旧 emit_headers._class_decl_name 同口径：去 __declspec(...)，
        # 再剥导出宏前缀（宏清单单一定义点 type_registry._EXPORT_MACROS）。
        try:
            from pipeline.gen.type_registry import _EXPORT_MACROS as _macros
        except ImportError:
            _macros = ('GBAPI', 'DLLAPI', 'DLLEXPORT', 'DECLSPEC', 'EXPORT', 'API')
        decl = _re.compile(r'^(?:class|struct|enum)\s+(\w+)')
        try:
            for hf in _glob.glob(_os.path.join(gbdir, '*.h')):
                with open(hf, encoding='utf-8', errors='replace') as fh:
                    for line in fh:
                        z = _re.sub(r'__declspec\s*\([^)]*\)\s*', '', line)
                        for mac in _macros:
                            z = _re.sub(r'^(class|struct|enum)\s+%s\s+' % mac, r'\1 ', z)
                        m = decl.match(z)
                        if m:
                            gb.add(m.group(1))
        except Exception:
            pass
        self._class_rules = {'names': names, 'prefixes': prefixes,
                             'suffixes': suffixes, 'gbengine': gb}
        return self._class_rules

    def is_excluded_class(self, name):
        """类名是否属系统/外部域（替代 emit_headers 的本地集合判定）。"""
        self.load()
        if not name or len(name) <= 1:
            return True
        if name.startswith('_inline_'):   # IDA 合成名（语法产物，非域排除）
            return True
        r = self._class_rules_load()
        if name in r['names'] or name in r['gbengine']:
            return True
        if name in self.by_class and not self.legacy:
            # by_class 让类级判定与 scope_tree 同源；legacy 仅用于同窗口对照
            return True
        for p in r['prefixes']:
            if name.startswith(p):
                return True
        for sf in r['suffixes']:
            if name.endswith(sf):
                return True
        return False

    def system_type_rule(self):
        """域系统类型名单+前缀（`_system_type_names()` 的唯一数据源）。"""
        r = self._class_rules_load()
        return set(r['names']), r['prefixes']

    def system_class_roots(self):
        """scope_tree 需要的 (names∪gbengine, prefixes)——同一数据源。"""
        self.load()
        r = self._class_rules_load()
        return (set(r['names']) | set(r['gbengine']), r['prefixes'])


    def exclusion_addrs(self):
        """地址级排除集合（供 emit_headers 的合成物命名址闸使用）。

        唯一源：三份真源里带 payload name 的行（旧 skip_functions.json 已退役，
        #212；PAL3_EXCL_LEGACY 只保留给数据迁移期对照，现无旧集可读 ⇒ no-op）。"""
        self.load()
        out = {}
        for va, row in self.by_va.items():
            if (row or {}).get('name'):
                out[va] = row
        for row in self.external:
            if not isinstance(row, dict):
                continue
            _va = row.get('va')
            if _va and row.get('name'):
                out[str(_va).lower()] = row
        return out

    def declaration_only_addrs(self):
        """声明收编地址集（#212 迁移字段；旧字段删除前的唯一数据源）。

        唯一源：plan 行 `reason='declaration_only'`（entity+external）；
        旧注解字段已删（#212），无 LEGACY 分支。返回小写 `0x%08x` 集合。"""
        self.load()
        if getattr(self, '_decl_addrs', None) is not None:
            return self._decl_addrs
        out = set()
        for row in list(self.by_va.values()) + list(self.external):
            if isinstance(row, dict) and row.get('reason') == 'declaration_only':
                out.add('0x%08x' % int(str(row.get('va')), 16))
        self._decl_addrs = out
        return out

    def imported_method_addrs(self):
        """imported_dll=true 类的 methods 地址集（IAT 槽，链接器产物）。"""
        self.load()
        if self._imported_methods is not None:
            return self._imported_methods
        import glob as _glob
        import json as _json
        import os as _os
        ann = _os.path.dirname(self.dir)
        out = set()
        for fp in _glob.glob(_os.path.join(ann, 'structs', '*.json')):
            try:
                with open(fp, encoding='utf-8') as f:
                    d = _json.load(f)
            except Exception:
                continue
            if not d.get('imported_dll'):
                continue
            for a in (d.get('methods') or {}):
                try:
                    out.add(int(str(a), 16))
                except (ValueError, TypeError):
                    pass
        self._imported_methods = out
        return out


def _globals_addr_key(k):
    try:
        return '0x%08x' % int(str(k), 16)
    except (TypeError, ValueError):
        return str(k)


def merge_globals(export_globs, ann_globs, referenced_names=None):
    """合并导出 globals 与注解 globals 的单一消费视图。

    优先级（可执行判据）：
      1. 同址两者都有 ⇒ 导出优先（name/type 以导出为准，注解仅提供 name/evidence）；
      2. 注解独有 ⇒ 仅当 (a) 类型不是 skip/exclude、(b) 有 evidence_level、
         (c) 名字被 decomp 引用（referenced_names）三者同时成立才进入视图；
      3. 注解独有条目在视图中标记 `_src='annotation'`，供发射层区分。
    返回 {addr_str: info}，info 带 `_src` 与可选 `_ann_evidence`。
    """
    referenced = set(referenced_names or ())
    ann_by_addr = {}
    for k, a in (ann_globs or {}).items():
        if isinstance(a, dict):
            ann_by_addr[_globals_addr_key(k)] = a
    out = {}
    for k, v in (export_globs or {}).items():
        if not isinstance(v, dict):
            continue
        ak = _globals_addr_key(k)
        e = dict(v)
        e['_src'] = 'export'
        ann = ann_by_addr.get(ak)
        if ann and ann.get('type') not in ('skip', 'exclude'):
            ev = ann.get('evidence_level') or ann.get('evidence')
            if ev:
                e['_ann_evidence'] = ev
                e['_src'] = 'export+ann'
            if ann.get('name'):
                if e.get('name') and e.get('name') != ann['name']:
                    e.setdefault('_aliases', []).append({'name': e['name'], 'type': e.get('type')})
                e['name'] = ann['name']
        if ak in out:
            _prev = out[ak]
            if e.get('name') and e.get('name') != _prev.get('name'):
                _prev.setdefault('_aliases', []).append({'name': e.get('name'), 'type': e.get('type')})
        else:
            out[ak] = e
    for ak, a in ann_by_addr.items():
        if ak in out:
            if a.get('name') and a.get('name') != out[ak].get('name'):
                out[ak].setdefault('_aliases', []).append({'name': a.get('name'), 'type': a.get('type')})
            continue
        if a.get('type') in ('skip', 'exclude'):
            continue
        ev = a.get('evidence_level') or a.get('evidence')
        if not ev:
            continue
        nm = a.get('name')
        if referenced and nm not in referenced:
            continue
        out[ak] = {'name': nm, 'type': a.get('type'), '_src': 'annotation', '_ann_evidence': ev}
    return out


class DataStore:
    """All annotation + binary resources needed by codegen transforms."""

    def __init__(self):
        self.loaded = False
        # Paths from config
        # Paths from pipeline config (must be configured)
        from pipeline.config import cfg
        self.annotations_dir = cfg.annotations_dir
        self.plan = PlanStore(self.annotations_dir)   # [#208] 三份真源查询面
        self.decomp_dir = cfg.decomp_dir
        self.project_root = cfg.annotations_dir.parent.parent
        self.header_dir = cfg.output_headers
        self.output_dir = cfg.output_src
        self.pipeline_root = self.project_root / "pipeline"

        # Data tables (populated by load())
        self.literals = {}          # "flt_XXX" -> "1.0f", "aXxx" -> '"string"'
        self.thunks = {}            # "sub_XXX" -> "TargetFunc"
        self.globals_map = {}       # "dword_XXX" -> "g_SceneMgr"
        self.global_types = {}      # "dword_XXX" -> "int[4]"
        self.struct_instances = []  # [(base, end, name, type)]
        self.struct_members = {}    # type -> {offset: (name, member_type)}
        self.struct_bases = {}      # type -> {base_name: offset}（限定形 __vftable 的偏移解析用）
        self.struct_base_names = {} # type -> [直接基类名, 按声明顺序]
        self.game_classes = set()   # class names with .h files
        self.thunk_classes = set()  # j_ClassName thunk type names
        self.static_methods = set() # "ClassName::Method" for __cdecl methods
        self.method_sigs = {}       # "ClassName::Method" -> decomp signature (ret-type lookup)
        self.declared_globals = set()  # already in globals.h
        self.free_func_sigs = {}    # "FuncName" -> "ret FuncName(params)" declaration
        self.free_func_addrs = {}    # "FuncName" -> decomp VA (int); init header skip
        # [R91 2026-10-24·重归属战役] 地址归属索引 + 路由判定结果（reattrib.py 判定）
        self._free_candidates = []       # [(name, addr, sig)] decomp 无 :: 且 __thiscall
        self.method_addr_index = {}      # int addr -> (cls, method)
        self.method_addr_multi = {}      # (cls, method) -> [addr, ...]（撞名检测）
        self.routed_free = {}            # int addr -> (cls, method)  本批路由进类
        self.routed_free_by_name = {}    # name -> (cls, method, nparams) 转写器消费
        self._decomp_text_parts = []     # G6 值引用扫描语料（load 期临时，决策后清空）
        self.exe_data = b''         # raw exe for .rdata string lookup
        self.global_addrs = {}      # name -> base_address (from ida_structs.json _globals)
        self.struct_vtables = {}    # "ClassName" -> {slot_index: method_name} (from annotations)
        self.skip_globals = {}      # {name: addr} — annotation-skipped globals
        self.skip_funcs = set()     # function names from skip_functions.json (non-thunk)
        self.annotated_globals = {} # "dword_ADDR" -> (name, type) from globals.json
        self.raw_view_globals = set() # explicit raw-name globals that must not fold into struct fields

    def load(self):
        """Load all resources from disk. Call once at startup."""
        if self.loaded:
            return
        self._load_game_classes()
        self._load_globals_h()
        self._load_exported_data()
        self._load_vtable_data()
        self._load_struct_bases()
        self._load_annotated_globals()
        self._load_binary()
        self.loaded = True

    def _load_game_classes(self):
        for h in self.header_dir.glob("*.h"):
            self.game_classes.add(h.stem)
        gb_dir = self.project_root / "include" / "gbengine"
        if gb_dir.exists():
            for h in gb_dir.glob("*.h"):
                self.game_classes.add(h.stem)
        # Add struct names from ida_structs.json keys (already exported)
        ida_structs_path = self.project_root / "asm" / "pal3" / "ida_structs.json"
        if ida_structs_path.exists():
            try:
                _ida_data = json.load(open(ida_structs_path, encoding='utf-8'))
                for _k in _ida_data:
                    if not _k.startswith('_'):
                        self.game_classes.add(_k)
            except:
                pass
        self.game_classes.update([
            'gbVec3D', 'gbVec2D', 'gbVec4D', 'gbMatrix4', 'gbColorQuad',
            'gbResManager', 'gbLight', 'gbMaterial', 'gbViewPort',
            'gbQuaternion', 'gbPlane', 'gbBoundingBox', 'gbRay',
            'string', 'basic_string',
        ])

    def _load_globals_h(self):
        # [C2065 修 2026-10-19·双副本分叉根治] **单副本原则**：只读**被 include** 的
        # include/pal3/gen/globals.h（cpp `#include "pal3/gen/globals.h"` 实际指向 ✓）
        # ——原读 pal3/src/globals.h ✗✗ 读错文件 ⇒ unk_* 被误标"已声明" ⇒ undef
        # 误清空 ⇒ 就地 extern 不生成 ⇒ 但 include 件无声明 ⇒ C2065 ×1114
        # （gotcha_dual_copy_table_divergence 同族 ✓）。
        # [对抗复核修正 2026-11-09] 优先序反转：include/pal3/gen/globals.h 是
        # 10-17 死副本（1028 externs vs pal3/src 2868），R90 后全部消费者只认
        # pal3/src（emit_cpp.py:801 注记同源结论）——旧优先序让 declared_globals
        # 消杀集被十月旧名毒化（stale-only 70 名污染 / fresh 1910 名缺席）。
        globals_h = self.project_root / "pal3" / "src" / "globals.h"
        if not globals_h.exists():
            globals_h = self.project_root / "include" / "pal3" / "gen" / "globals.h"  # 回退（旧址）
        if globals_h.exists():
            for line in open(globals_h, encoding='utf-8', errors='replace'):
                m = re.search(r'extern\s+\S.*?\b(\w+)\s*(?:\[|;)', line)
                if m:
                    self.declared_globals.add(m.group(1))

    def _load_exported_data(self):
        """Load all data from exported JSONs (NOT from annotations).

        Sources:
          - asm/pal3/ida_structs.json: struct defs, globals, methods
          - asm/pal3/decomp/*.json: function signatures for free funcs, static methods
        """
        ida_structs_path = self.project_root / "asm" / "pal3" / "ida_structs.json"
        ida_structs = {}
        if ida_structs_path.exists():
            try:
                ida_structs = json.load(open(ida_structs_path, encoding='utf-8'))
            except:
                pass

        # 1. Globals: name mapping + type info from ida_structs._globals
        _globals = ida_structs.get('_globals', {})
        # Separate skip entries from real globals
        _skip_names = set()
        for _addr_s, _ginfo in list(_globals.items()):
            if _ginfo.get('type') in ('skip', 'exclude'):
                _skip_names.add(_ginfo.get('name', ''))
                _skip_addr = int(_addr_s, 16) if isinstance(_addr_s, str) else _addr_s
                self.skip_globals[_ginfo.get('name', '')] = _skip_addr
        ida_prefixes = ('dword', 'byte', 'word', 'stru', 'off', 'unk', 'flt')
        for addr_str, ginfo in _globals.items():
            gname = ginfo.get('name', '')
            gtype = ginfo.get('type', '')
            if gname and gtype:
                self.global_types[gname] = gtype
            if gname in _skip_names:
                continue
            # Build name->address lookup for identifier resolution in stage4
            if gname:
                addr_int = int(addr_str, 16) if isinstance(addr_str, str) else addr_str
                self.global_addrs[gname] = addr_int
            if gname and not any(gname.startswith(p + '_') for p in ida_prefixes):
                addr_int = int(addr_str, 16) if isinstance(addr_str, str) else addr_str
                addr_hex = '%X' % addr_int
                for pfx in ida_prefixes:
                    self.globals_map['%s_%s' % (pfx, addr_hex)] = gname

        # 1b. [导入引擎接口族 2026-11-19] IAT 槽方法表——imported_dll=true 类的
        #     .rdata 方法条目(item 名, IDA dedup 后缀 Rotate_0) → 真方法名。
        #     证据链: gbengine.dll 导出 ?Push@gbMatrixStack@@QAEXXZ(QAEX=成员
        #     __thiscall) + ECX 装载(mov ecx,edi; call [0x56a578]) → 源级=
        #     dllimport 成员调用, IAT 槽非源实体(11-18"函数指针表"判读被
        #     导出表证据推翻)。消费方:
        #       路由器 rewrite_routed_free_calls(bare IAT 调用形 → 成员调用;
        #       经 routed_free_by_name 合流——三条改写器收敛律: 同变换多数据源)
        #       emit_headers _imported_slot_addrs(globals 发射跳过)
        self.import_method_names = {}    # item_name -> method_name
        self.import_method_nparams = {}  # item_name -> nparams (该 item 槽自己的 sig)
        self.import_slot_addrs = set()   # slot addrs (.rdata)
        try:
            _av_imp = annotation_view
        except NameError:
            try:
                import annotation_view as _av_imp
            except ImportError:
                from pipeline.gen import annotation_view as _av_imp
        _slot2meth = {}
        _slot2np = {}
        for _sp_imp, _sd_imp in _av_imp.iter_structs(None, store=self):
            if not _sd_imp.get('imported_dll'):
                continue
            for _ai_imp, _mi_imp in (_sd_imp.get('methods') or {}).items():
                try:
                    _a_imp = int(str(_ai_imp), 16)
                except (ValueError, TypeError):
                    continue
                self.import_slot_addrs.add(_a_imp)
                _meth_imp = str(_mi_imp.get('name') or '')
                if _meth_imp:
                    _slot2meth[_a_imp] = _meth_imp
                    # [重载槽 nparams 2026-11-19] nparams 按**槽自己的 sig_model**
                    # 取——同方法多槽(重载: Translate 1参 vs Translate_0 3参)不可按
                    # 方法名聚合(后写覆盖前写: Translate nparams 曾被毒成 3 的实证)
                    _sm_imp = _mi_imp.get('sig_model') or {}
                    _slot2np[_a_imp] = len(_sm_imp.get('params') or [])
        _addr2item = {a: n for n, a in self.global_addrs.items()}
        for _a_imp, _meth_imp in _slot2meth.items():
            _item_imp = _addr2item.get(_a_imp)
            if _item_imp:
                self.import_method_names[_item_imp] = _meth_imp
                self.import_method_nparams[_item_imp] = _slot2np.get(_a_imp, 0)

        # 2. Struct members from ida_structs data_members
        for sname, sinfo in ida_structs.items():
            if sname.startswith('_'):
                continue
            dms = sinfo.get('data_members', [])
            if dms:
                variants = sinfo.get('_variants', {})
                self.struct_members[sname] = {}
                for dm in dms:
                    mname = dm['name']
                    mtype = dm.get('type', 'int')
                    off = dm['offset']
                    # Restore annotation-preserved array type (IDA truncates arrays to span)
                    # W5 键纪律修（2026-09-28）：旧式 `get(str(off)) or get(str(int(off)))` 两查恒同
                    # （第二查空转）⇒ N_N/hex 键形成员的数组型回填静默丢失。归一化：键去 N_N
                    # 后缀解析基数（含 hex 形），基数命中即取其数组型。
                    var_info = None
                    for vk, vv in variants.items():
                        try:
                            vbase = int(str(vk).split('_')[0], 0)
                        except Exception:
                            continue
                        if vbase == off:
                            _vt = (vv or {}).get('type', '')
                            if isinstance(_vt, str) and _vt.endswith(']') and '[' in _vt:
                                var_info = vv
                                break
                    if var_info:
                        vt = var_info.get('type', '')
                        if isinstance(vt, str) and vt.endswith(']') and '[' in vt:
                            mtype = vt
                    self.struct_members[sname][off] = (mname, mtype)

        # 3. Struct instances from _globals + struct sizes
        _struct_sizes = {
            sname: sinfo.get('size', 0)
            for sname, sinfo in ida_structs.items()
            if not sname.startswith('_') and sinfo.get('size', 0)
        }
        self.struct_sizes = dict(_struct_sizes)  # for _resolve_offset array resolution
        import re as _re
        for addr_str, ginfo in _globals.items():
            gtype = ginfo.get('type', '')
            gname = ginfo.get('name', '')
            if not gname or not gtype:
                continue
            if gtype in _struct_sizes:
                base = int(addr_str, 16) if isinstance(addr_str, str) else addr_str
                self.struct_instances.append(
                    (base, base + _struct_sizes[gtype], gname, gtype))
            else:
                arr_m = _re.match(r'^(\w+)\[(\d+)\]$', gtype)
                if arr_m:
                    elem_type = arr_m.group(1)
                    count = int(arr_m.group(2))
                    elem_size = _struct_sizes.get(elem_type, 0)
                    if elem_size and elem_type in self.struct_members:
                        base = int(addr_str, 16) if isinstance(addr_str, str) else addr_str
                        for idx in range(count):
                            elem_base = base + idx * elem_size
                            elem_name = '%s[%d]' % (gname, idx)
                            self.struct_instances.append(
                                (elem_base, elem_base + elem_size, elem_name, elem_type))
        self.struct_instances.sort()

        # 3b. Skip function names from export metadata
        self.skip_funcs = set(ida_structs.get('_skip_function_names', {}).get('_names', []))

        # 4. Thunks from skip_functions.json (manually curated thunk replacements)
        # 2026-09-20 审计 P1-5（第三批）：直读收敛到单一读点 annotation_view。
        # 逻辑等价：原路径 `project_root/data/annotations/skip_functions.json` 与
        # `annotation_view.structs_dir(self)` 的父目录相同（已实测确认）；
        # 差别仅在于文件缺失/坏 JSON 时本版返回 {} 而原版抛异常被同层 except 吞掉
        # —— 在文件存在且合法时**行为完全相同**，最终判据以 codegen 字节 diff 为准。
        try:
            import annotation_view as _av
        except ImportError:
            from pipeline.gen import annotation_view as _av
        _skip_data = _av.skip_functions(store=self)
        _short_candidates = {}
        if _skip_data:
            try:
                for _addr_s, _tinfo in _skip_data.items():
                    if _tinfo.get('reason') != 'thunk':
                        continue
                    _tname = _tinfo.get('name', '')
                    _ttarget = _tinfo.get('target_name', '')
                    if not _tname or not _ttarget:
                        continue
                    # [#618] 目标限定类的类名必须在已建模集合内：退役/排除类
                    # （class_exclusions 的 pal3a_only）不能作为重命名目标，
                    # 否则会把自由函数定义/调用改写成未知类的 `Cls::Method`
                    if '::' in _ttarget:
                        _tcls = _ttarget.split('::')[0]
                        if (_tcls not in self.game_classes
                                and _tcls not in (self.struct_members or {})
                                and _tcls not in (getattr(self, 'struct_base_names', None) or set())):
                            continue
                    self.thunks[_tname] = _ttarget
                    self.thunks[_tname.replace('~', '_')] = _ttarget.replace('~', '_')
                    if '::' in _tname:
                        _short = _tname.split('::')[1]
                        # 类名同形的短名（如 CCBAI）不是方法名；修饰名目标
                        # （??0CCBAI@@…，构造/析构 thunk）也不是可写的源码名。
                        if _short == _tname.split('::')[0] or not re.match(
                                r'^[A-Za-z_]\w*::', _ttarget):
                            continue
                        _short_candidates.setdefault(_short, set()).add(_ttarget)
                        _short_candidates.setdefault(
                            _short.replace('~', '_'), set()).add(_ttarget.replace('~', '_'))
                        self.thunk_classes.add(_tname.split('::')[0] if '::' in _tname else '')
            except:
                pass
        # [D2 #293] 短名别名只在「目标唯一」时才建：短名是多意的通用动词，
        # 全局别名会把不同类的方法指向同一目标；唯一目标才无歧义。
        for _short, _targets in _short_candidates.items():
            if len(_targets) == 1 and _short not in self.thunks:
                self.thunks[_short] = next(iter(_targets))
        self.thunk_classes.add('j_std')
        self.thunk_classes.add('j_j_codecvt_base')

    def _load_vtable_data(self):
        """Load vtable slot→method mapping from struct annotations.

        This is the ONLY place codegen reads from annotations (architectural exception).
        Vtable slot resolution requires method names that only exist in annotations.
        """
        # 2026-09-20 审计 P1-5（第五批）：同批收敛到 annotation_view。
        # 等价：原为 `.exists()` 守卫 + sorted glob + 逐文件 json.load（坏文件 continue）；
        # iter_structs 对缺失目录返回空、同样排序并跳过坏文件，名字仍取 `_ann['name']`。
        try:
            import annotation_view as _av
        except ImportError:
            from pipeline.gen import annotation_view as _av
        for _f, _ann in _av.iter_structs(directory=str(self.annotations_dir / "structs")):
            _name = _ann.get('name', '')
            _vtables = _ann.get('vtables', [])
            _methods = _ann.get('methods', {})
            if not _vtables or not _methods:
                continue
            _slot_map = {}
            for _vt in _vtables:
                for _i, _slot in enumerate(_vt.get('slots', [])):
                    _addr = _slot.get('addr', '')
                    if _addr in _methods:
                        _mname = _methods[_addr].get('name', '')
                        if _mname:
                            if '::' in _mname:
                                _method = _mname.split('::')[-1]
                            else:
                                _method = _mname  # short name, use directly
                            if _method not in _slot_map.values():
                                _slot_map[_i] = _method
            if _slot_map:
                self.struct_vtables[_name] = _slot_map

        # 5a. Load globals.json annotations for extern generation

    def _load_struct_bases(self):
        """type -> {base_name: offset}，供 `_fold_vftable_mask` 解析**限定形**
        `this->A::B::__vftable` 的总偏移（限定形原先被整块跳过 —— 见该函数 docstring 的
        "qualified base accesses `X->Base::__vftable` — base offset unknown"）。

        offset 来源，**优先显式、绝不猜**：
          1. 注解 `bases` 里的显式 `offset`（每个写入的类都在 `bases_source` 里附 A 级依据）；
          2. 若无 `bases`：**只给"首个基类"填 0** —— 这是 MS C++ ABI 的事实
             （主基类子对象必在偏移 0），不是猜测；**其余基类不写入**，
             于是 `_fold_vftable_mask` 对它们保持"原样跳过"的旧行为。
        """
        # 2026-09-20 审计 P1-5（第四批）：直读收敛到单一读点 annotation_view。
        # 逻辑逐字等价：原为 `annotations_dir/"structs"` 下 sorted glob + 逐文件 json.load
        # （坏文件静默 continue），与方法名回退 `_f.stem`；iter_structs 提供同样的
        # "排序 + 坏文件跳过"，路径用 basename 去掉 .json 得到同样的 stem。
        try:
            import annotation_view as _av
        except ImportError:
            from pipeline.gen import annotation_view as _av
        for _f, _ann in _av.iter_structs(directory=str(self.annotations_dir / "structs")):
            _name = _ann.get('name') or os.path.basename(str(_f))[:-5]
            _bases = _ann.get('bases')
            m = {}
            if isinstance(_bases, list) and _bases and isinstance(_bases[0], dict):
                for _b in _bases:
                    if 'name' in _b and 'offset' in _b:
                        m[_b['name']] = _b['offset']
            else:
                _bc = _base_names(_ann)
                _names = _bc if isinstance(_bc, list) else ([_bc] if _bc else [])
                if _names:
                    m[_names[0]] = 0        # ABI: 主基类子对象在偏移 0
            if m:
                self.struct_bases[_name] = m
            # 直接基类名单（含无 offset 的）—— 供"某名字到底是不是基类"的判定，
            # 该判定**不需要偏移**，故名单本身即可用。
            _bc2 = _base_names(_ann)
            _n2 = _bc2 if isinstance(_bc2, list) else ([_bc2] if _bc2 else [])
            if _n2:
                self.struct_base_names[_name] = [x for x in _n2 if x]

    def _load_annotated_globals(self):
        """Load globals.json for extern generation of non-IDA globals."""
        # 2026-09-20 审计 P1-5（第四批）：同批收敛到 annotation_view。
        # 等价：原路径 `<root>/data/annotations/globals.json` == annotation_view 的
        # `load_annotation_json('globals.json', store=self)`（后者读不出时返回 None）。
        try:
            import annotation_view as _av
        except ImportError:
            from pipeline.gen import annotation_view as _av
        _data = _av.load_annotation_json('globals.json', store=self)
        if not _data:
            return
        ida_prefixes = ('dword_', 'byte_', 'word_', 'stru_', 'off_', 'unk_', 'flt_')
        for _addr_s, _info in _data.items():
            if _info.get('type') in ('skip', 'exclude'):
                continue
            _name = _info.get('name', '')
            _type = _info.get('type', '')
            if not _name or not _type:
                continue
            try:
                _addr = int(_addr_s, 16) if isinstance(_addr_s, str) else int(_addr_s, 0)
            except ValueError:
                continue
            _addr_hex = '%X' % _addr
            # Add all possible raw names for extern generation and name resolution
            for _pfx in ('dword', 'byte', 'word', 'flt', 'off', 'stru', 'unk', 'asc', 'qword'):  # P-A7: +asc/qword(asc_族字符串引用此前不进替换链→C2065)
                _raw = '%s_%s' % (_pfx, _addr_hex)
                self.annotated_globals[_raw] = (_name, _type)
                self.globals_map[_raw] = _name
            if _info.get('raw_view'):
                self.raw_view_globals.add(_name)

        # 5b. Free function sigs + static methods + scalar_dtor detection from decomp JSONs
        _decomp_dir = self.project_root / "asm" / "pal3" / "decomp"
        if _decomp_dir.exists():
            # Pre-scan for _scalar_dtor classes (needed before header generation)
            import re as _re2
            _IDA_MACROS = {'Func', 'JUMPOUT', 'NAN', 'LOBYTE', 'HIBYTE',
                           'LOWORD', 'HIWORD', 'LODWORD', 'HIDWORD'}
            for _df in sorted(_decomp_dir.glob("*.json")):
                try:
                    _dd = json.load(open(_df, encoding='utf-8'))
                except Exception as _e:
                    print("  [data-ERR] %s: %s" % (_df.name, _e))
                    continue
                # [R91] G6 值引用扫描语料（reattrib 决策用，load 末清空）
                self._decomp_text_parts.append(_dd.get('decompiled_c') or '')
                _name = _dd.get('name', '')
                _sig = _dd.get('signature', '')
                # N1 注记（回退教训 2026-09-29）：曾加"成员地址不进 free_func_sigs"排除——
                # 拆掉生成代码裸调用（SetEnable/RemoveAt 族）的声明拐杖 ⇒ C2065 +75 / S2 100→67
                # 洪泛。free_func_sigs 对**限定调用无害**（重载决议走类声明）且是裸调用的唯一声明源
                # ⇒ **不排除成员函数**；N1 的正确闭合在调用形转写（rewrite_unqualified_member_call）。
                # Normalize IDA __hidden this marker (apply_annotations writes
                # method types as `Cls *__hidden this`; consume as `Cls *this`)
                from pipeline.gen.normalization import strip_hidden as _sh
                _sig = _sh(_sig)  # 单点律收编
                # Normalize Hex-Rays struct-return sret param (not a real param);
                # the sret spelling means by-value return, so drop one '*' from ret
                if '__return_ptr' in _sig:
                    from pipeline.gen.normalization import strip_return_ptr as _srp
                    _sig = _srp(_sig)  # 单点律收编(治理 2026-11-10)
                if not _name or not _sig:
                    continue
                if '::' in _name:
                    # Class method: keep signature for return-type lookups.
                    # decomp `name` carries a param list ("Cls::M(int)") — index
                    # by the bare "Cls::M"; first overload wins (best-effort).
                    # FIX(2026-09-18)：`_name` 是 decomp 的**带参数表**名字
                    # （"Cls::M(int)"），而所有消费方都用**裸名**比：
                    #   ast_transform:529 / :702   ('%s::%s' % (class_name, method_name))
                    #   stage4_substitution:721   ('%s::%s' % (cls, meth))
                    # ⇒ 只要名字带参数表，`in static_methods` 就**恒为假**，
                    # "__cdecl 静态成员的第一个实参是数据、不是 this" 这条守卫从未生效。
                    # 实测 104 条里 96 条带参数表。上行 method_sigs 已 split，这里漏了。
                    # 归一化为裸名（与 method_sigs / 消费方同形）。
                    self.method_sigs.setdefault(_name.split('(')[0], _sig)
                    # detect __cdecl for static_methods
                    # [T11 2026-10-12] 可变参补洞：IDA 的 dstr() 对**可变参**函数型
                    # 丢调用约定（对照实证：`bool(const CHAR *, const CHAR *, ...)`
                    # 无 cc vs `PAL3 *__cdecl()` 有 cc；**且 __thiscall 也丢**——
                    # `char(Combat *this, char *a2, ..., ...)` 无 cc 却是真成员）⇒
                    # 明写 __cdecl 的可变参静态成员恒漏本判定 ⇒ ast_transform.py:1345
                    # 的 static 守卫永不触发 ⇒ stage2 OOP 吞首实参（T10 注册表族根因）。
                    # 判据（三段）：①明写 __cdecl 且无 __thiscall（原判据）；
                    # ②可变参且无 __thiscall 且**首形参不是显式 this**——可变参渲染
                    # 连 __thiscall 都丢，唯一可靠的成员标记是首形参 `Cls *this`
                    # （实测反例：Combat::LogMessage 首参 `Combat *this`，误判静态
                    # 会产生 11 处 C2664——2026-10-12 实测后回退该误判）。
                    _pm = _sig.find('(')
                    _first = _sig[_pm + 1:].split(',')[0] if _pm >= 0 else ''
                    _is_this = bool(_re2.search(r'\*+\s*(this|_this)\s*$', _first)) \
                        or bool(_re2.search(r'\b(this|_this)\s*$', _first.strip()))
                    # [L-DLGPROC 2026-11-11] 判据四段: + '__stdcall'——DLGPROC 族
                    #   (对话框过程, Windows API 契约 stdcall) 的 IDB 导出签名即
                    #   __stdcall, 无 this; 漏判 ⇒ 显式this改写吃掉 arg1 真参
                    #   (DlgProcCameraEdit C2660 实证)。_is_this 守卫继续防误判。
                    if '__thiscall' not in _sig and not _is_this \
                            and ('__cdecl' in _sig or '...' in _sig or '__stdcall' in _sig):
                        self.static_methods.add(_name.split('(')[0])
                else:
                    # Free function: build forward declaration
                    if (_name.startswith('_') and not _name.startswith('_todo_')) \
                            or _name.startswith('$') or _name.startswith('?'):
                        # [#391] `_Cls_N`（IDA 同名消歧）曾是路由盲区：这里先 continue，
                        # 候选都没进 ⇒ G3 归一永远见不到它。候选只喂 decide_routing，
                        # G1 地址归属 + G3 名归一 + G5 范围门会把无关名挡在外面。
                        if '__thiscall' in _sig and not _name.startswith(('$', '?')) \
                                and 'unknown_libname' not in _name and 'nullsub' not in _name:
                            self._free_candidates.append(
                                (_name.split('(')[0], _dd.get('address', ''), _sig))
                        continue
                    if 'unknown_libname' in _name or 'nullsub' in _name:
                        continue
                    # [R91 2026-10-24·重归属战役] 收集自由候选（无 :: 且 __thiscall）
                    # —— 交 reattrib.decide_routing 做"裸名→地址→归属唯一"判定（spec v2 §3）
                    if '__thiscall' in _sig:
                        self._free_candidates.append(
                            (_name.split('(')[0], _dd.get('address', ''), _sig))
                    if not _re2.match(r'^[A-Za-z_]\w*$', _name):
                        continue
                    if _name in _IDA_MACROS:
                        continue
                    # Parse signature: "ret __cc(params)"
                    # Strip 'virtual' from free function signatures (Hex-Rays adds it
                    # for vtable-related thunks, but free functions cannot be virtual).
                    # [T1 修 2026-10-28] 分类器抽出为 free_sig_decl（补 __fastcall 空档，
                    # 名字夹 cc 与 ( 间的形明确不适用——旧行为为静默丢弃，现为显式 None）
                    _decl = free_sig_decl(_name, _sig)
                    if _decl is not None:
                        self.free_func_sigs[_name] = _decl
                        try:
                            self.free_func_addrs[_name] = int(str(_dd.get('address') or ''), 16)
                        except (ValueError, TypeError):
                            pass

        # [T27] 裸名方法的 method_sigs 喂入（补挂账：feed 断点）：注解
        # structs/*.json 的 methods 条目名多为**裸名**（ScriptPoolPage_Alloc /
        # ProcessKeyboard），上行 `if '::' in _name` 门直接漏掉 ⇒ 裸名方法的
        # rewrite 通路断（stage2 注记「裸名方法的喂入路径仍断」的病灶根）。
        # 类名=拥有者 JSON 的 name 字段（唯一权威）；注解读取走
        # annotation_view.iter_structs（CLAUDE.md 单一读点规则）。
        # setdefault ⇒ decomp 形优先。
        try:
            try:
                import annotation_view as _av_t27
            except ImportError:
                from pipeline.gen import annotation_view as _av_t27
            for _sp, _sd in _av_t27.iter_structs(None, store=self):
                _cls_t27 = _sd.get('name') or ''
                if not _cls_t27:
                    continue
                # [R91 2026-10-24·重归属战役] 地址归属索引（addr→(cls,method)）
                # + 类内同名multi表（撞名拒绝 G2：PAL_GDB 0x479080/0x4791E0 实证）
                for _addr_k, _mv in (_sd.get('methods') or {}).items():
                    if not isinstance(_mv, dict):
                        continue
                    _mn = str(_mv.get('name') or '').split('(')[0]
                    _ms = _sm_text(_mv)  # [sig退役迁移] signature字段已清除
                    if _mn and _ms and '::' not in _mn:
                        self.method_sigs.setdefault('%s::%s' % (_cls_t27, _mn), _ms)
                    try:
                        _a = int(str(_addr_k), 16)
                    except ValueError:
                        continue
                    if _mn:
                        self.method_addr_index[_a] = (_cls_t27, _mn)
                        self.method_addr_multi.setdefault((_cls_t27, _mn), []).append(_a)
        except Exception:
            pass

        # Supplement: functions.json annotations for free functions missing from decomp
        # (e.g. 1-byte empty functions like NullCallback that Hex-Rays cannot decompile)
        # 2026-09-20 审计 P1-5（第五批）：同批收敛到 annotation_view（读不出时 None ⇒ {}）。
        try:
            import annotation_view as _av
        except ImportError:
            from pipeline.gen import annotation_view as _av
        _ann_funcs = _av.load_annotation_json('functions.json', store=self)
        if _ann_funcs:
            for _addr_s, _info in _ann_funcs.items():
                if not isinstance(_info, dict):
                    continue
                _name = _info.get('name', '')
                # [sig 退役收尾 20261123] signature→_sm_text(sig_model 唯一真相源)
                _sig = _sm_text(_info)
                if not _name or not _sig:
                    continue
                if '::' in _name:
                    continue  # class method, not a free function
                if _name in self.free_func_sigs:
                    continue  # already have it from decomp
                # Same filters as above（_todo_ 豁免——真名未知许可形（挂账③ E 接线））
                if (_name.startswith('_') and not _name.startswith('_todo_')) \
                        or _name.startswith('$') or _name.startswith('?'):
                    continue
                # NOTE: do NOT filter unknown_libname/nullsub here — annotation
                # entries are manually curated and may reference such functions
                # (e.g. atexit cleanup handlers).
                if not re.match(r'^[A-Za-z_]\w*$', _name):
                    continue
                # Parse signature — 两格式统一交 free_sig_decl（T1 修 2026-10-28 二诊：
                # 原判据仅 __cdecl/__stdcall——__fastcall 同空档二演 ⇒ 补洞并 DRY 收敛）
                from pipeline.gen.normalization import strip_hidden as _sh2
                _sig_n = _sh2(_sig)  # 单点律收编
                _decl = free_sig_decl(_name, _sig_n)
                if _decl is not None:
                    self.free_func_sigs[_name] = _decl
                    try:
                        self.free_func_addrs[_name] = int(str(_addr_s), 16)
                    except (ValueError, TypeError):
                        pass

        # [R91 2026-10-24·重归属战役 1b/1c] 路由决策（裸名→地址→归属唯一，spec v2 §3）
        # 命中集 = 本批路由进类（collect/emit_headers 消费 routed_free）+ 自由声明移除
        # （此处 pop free_func_sigs）。**必须与调用形转写（stage2 rewrite_routed_free_calls）
        # 同批** —— N1 教训：单侧拆声明拐杖 ⇒ C2065 洪泛（2026-09-29 S2 100→91）。
        # 默认 scope=batch0（复核核实的 28 条零裸调用名单）；REATTRIB_SCOPE=all/off 可调。
        try:
            try:
                import reattrib as _reattrib
            except ImportError:
                from pipeline.gen import reattrib as _reattrib
            (self.routed_free,
             self.routed_free_by_name) = _reattrib.decide_routing(
                self._free_candidates, self.method_addr_index, self.method_addr_multi,
                corpus_text='\n'.join(self._decomp_text_parts))
            self._decomp_text_parts = []   # 55MB 级临时语料，决策后即弃
            for _rn in self.routed_free_by_name:
                self.free_func_sigs.pop(_rn, None)
            if self.routed_free_by_name:
                print('  [R91] 重归属路由 %d 条（scope=%s）: %s%s'
                      % (len(self.routed_free_by_name),
                         os.environ.get('REATTRIB_SCOPE', 'batch0'),
                         ', '.join(sorted(self.routed_free_by_name)[:6]),
                         ' ...' if len(self.routed_free_by_name) > 6 else ''))
        except Exception as _e:
            print('  [R91] 路由决策失败（保守回退全自由形态）: %s' % _e)
            self.routed_free, self.routed_free_by_name = {}, {}

        # [导入引擎接口族 2026-11-19] IAT 槽方法合流路由表——喂**既有路由器**
        # rewrite_routed_free_calls（裸调用形→成员调用形统一机制），不新增第三条
        # 改写器（三条器收敛律：同变换多数据源喂数，机制唯一）。
        # 值形态 (cls, method, nparams)：nparams=sig_model params 数（thiscall 不含
        # this 槽）——hexrays 对 IAT 项渲染 "item名(this实参,...)"，路由器元数门
        # args == nparams+1 恰好匹配（Push(pStack) 1=0+1 ✓）。
        # Rotate_0/Translate_0（IDA dedup item 名）→ 真方法名（重载解析归编译器）。
        # nparams=import_method_nparams（槽级 sig，重载槽不被同名方法聚合毒化）。
        _imp_merged = 0
        if getattr(self, 'import_method_names', None):
            try:
                _av_m = annotation_view
            except NameError:
                try:
                    import annotation_view as _av_m
                except ImportError:
                    from pipeline.gen import annotation_view as _av_m
            _imp_cls = None
            for _sp_m, _sd_m in _av_m.iter_structs(None, store=self):
                if _sd_m.get('imported_dll'):
                    _imp_cls = _sd_m.get('name') or None
                    break
            for _item, _meth in self.import_method_names.items():
                if _item in self.routed_free_by_name:
                    continue  # 路由判定优先（真函数归属压过 IAT 槽）
                if _imp_cls is None:
                    continue
                _np = self.import_method_nparams.get(_item)
                if _np is None:
                    continue
                self.routed_free_by_name[_item] = (_imp_cls, _meth, _np)
                self.free_func_sigs.pop(_item, None)  # 同批声明移除（N1 教训）
                _imp_merged += 1
            if _imp_merged:
                print('  [导入引擎接口族] IAT 槽方法合流路由 %d 条: %s'
                      % (_imp_merged, ', '.join(sorted(self.import_method_names)[:6])))

    def _load_binary(self):
        exe_path = self.project_root / "original" / "PAL3.exe"
        if not exe_path.exists():
            return
        self.exe_data = open(exe_path, 'rb').read()

        # .rdata float literals
        rdata_start = 0x56A000
        rdata_end = 0x571000
        for off in range(rdata_start - 0x400000, rdata_end - 0x400000, 4):
            va = off + 0x400000
            val = _struct.unpack_from('<f', self.exe_data, off)[0]
            if abs(val) < 1e10 and (abs(val) > 1e-10 or val == 0.0):
                key = 'flt_%X' % va
                if val == int(val) and abs(val) < 1000000:
                    self.literals[key] = '%d.0f' % int(val)
                else:
                    self.literals[key] = '%.7gf' % val

        # IDA aXxx string names
        astring_path = self.pipeline_root / "ida" / "_logs" / "ida_astring_names.json"
        if astring_path.exists():
            astrings = json.load(open(astring_path, encoding='utf-8'))
            for aname, ainfo in astrings.items():
                aval = ainfo.get('value', '')
                if aval:
                    escaped = aval.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n').replace('\t', '\\t')
                    self.literals[aname] = '"%s"' % escaped

    def try_read_rdata_string(self, va):
        """Try to read a null-terminated string at a .rdata virtual address."""
        off = va - 0x400000
        if off < 0 or off >= len(self.exe_data):
            return None
        end = self.exe_data.find(b'\x00', off)
        if end <= off or end - off > 260:
            return None
        raw = self.exe_data[off:end]
        if len(raw) < 1:
            return None
        try:
            s = raw.decode('gbk')
        except (UnicodeDecodeError, ValueError):
            return None
        if not all(c == '\t' or c == '\n' or ('\x20' <= c) for c in s):
            return None
        return s

    def try_read_rdata_dword(self, va):
        """Read a dword value from .rdata section by virtual address."""
        import struct
        off = va - 0x400000
        if off < 0 or off + 4 > len(self.exe_data):
            return None
        if 0x16A000 <= (va - 0x400000) < 0x16A000 + 0x16000:
            return struct.unpack_from('<I', self.exe_data, off)[0]
        return None


# Module-level singleton
store = DataStore()
