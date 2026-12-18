"""静态门禁：禁止绕过 annotation_view 直读 `data/annotations`（阶段5 第一批）。

背景（2026-12-18 架构审计）：`pipeline/gen/**` 中存在多处直接用路径字面量
（`'data', 'annotations', ...`）读注解 JSON 的位置，绕过了单一读点
`pipeline/gen/annotation_view.py`。本测试用 AST 扫描这些**路径字面量**，
并按文件做精确配额（allowlist）。语义：

* 新增未登记的直读字面量 → 配额超出 → 测试失败（必须改走 annotation_view）；
* 修掉一个已有直读 → 配额少于登记 → 测试也失败（必须同步下调 allowlist，
  防止配额虚高留下"暗门"）。

扫描范围：`pipeline/gen/**/*.py`，排除 `annotation_view.py`（读点本体）与
`test_*.py`（测试夹具）。只统计**非 docstring、非 getattr 属性名、非 `//`
注释串**的字符串常量；判断它为路径字面量的规则是把 `\\` 统一为 `/` 后，
路径段里出现 `annotations`（即恰好是 `'annotations'` 或 `'data/annotations'`
之类）。

当前配额来源（2026-12-18 实测；修复前 43 处、修复后 34 处：总 33 处直接
路径构造 + stage5 的 1 处集中路径 helper 定义 = 34 个字面量）：
* 3 个历史已声明例外中的现存 2 个：
  - `ast_transform.py`：`structs/*.json` 直读（AGENTS.md 历史例外）；
  - `stages/emit_headers.py`：`globals.json` 及同文件多处历史直读（AGENTS.md
    历史例外）。
  （第三个历史例外 `stage3_cleanup.py` 已收敛到 annotation_view，故不在表内。）
* 其余为阶段5 第一批**仅修路径、暂未改读取语义**的存量点（待后续批次迁移）：
  `global_overlap.py`、`ptr_int_compare.py`、`ref_params.py`、
  `stages/collect.py`、`stages/emit_cpp.py`、`stages/recover_extern_decls.py`、
  `stages/scoped_targets.py`、`stages/stage4_substitution.py`、`type_registry.py`。
* `stages/stage5_fixup.py` 的 1 处 = `_annotation_path()` helper 构建
  `data/annotations` 根的路径（该文件其余 5 处读点里，2 处已走
  `annotation_view`，另外 6 个调用 `_annotation_path` 的存量点见
  `test_stage5_path_helpers_quota`）。
"""
from __future__ import annotations

import ast
import sys
import warnings
from collections import Counter
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
GEN_DIR = ROOT / "pipeline" / "gen"

# 文件（相对 pipeline/gen）→ 允许的 annotations 路径字面量数量。
# 任何增减都必须同步更新本表并在 commit message 说明来源。
ALLOWED_DIRECT_READ_LITERALS = {
    "ast_transform.py": 2,                 # 已声明例外：structs/*.json
    "global_overlap.py": 1,                # 存量：globals.json
    "ptr_int_compare.py": 1,               # 存量：annotations 根目录
    "ref_params.py": 1,                    # 存量：structs
    "stages/collect.py": 2,                # 存量：domain_exclude/structs
    "stages/emit_cpp.py": 3,               # 存量：fold_carrier_aliases/structs
    "stages/emit_headers.py": 16,          # 已声明例外：globals 等多处存量
    "stages/recover_extern_decls.py": 1,   # 存量：functions.json
    "stages/scoped_targets.py": 1,         # 存量：structs
    "stages/stage4_substitution.py": 4,    # 存量：mrect_allowlist/structs
    "stages/stage5_fixup.py": 1,           # 阶段5：_annotation_path helper 根
    "type_registry.py": 1,                 # 存量：annotations 根目录
}

# stage5_fixup 中通过本地 helper 的存量直读调用配额（防止"配额 1 个 helper
# 字面量 + 任意新增 helper 调用"绕过门禁）。6 处 = _enum_member_types 2 +
# _registered_global_types 1 + _639_skip_call_map 2 + _fix_561_buckets 1。
ALLOWED_STAGE5_PATH_HELPER_CALLS = 6
ALLOWED_STAGE5_ANNOTATIONS_DIR_CALLS = 1   # 仅 _annotation_path 内部
ALLOWED_STAGE5_PROJECT_ROOT_CALLS = 1      # 仅 _annotations_dir 内部

_ATTR_NAME_FUNCS = {"getattr", "setattr", "hasattr"}


def _is_docstring(node, parents):
    return isinstance(parents.get(id(node)), ast.Expr)


def _is_attribute_name_arg(node, parents):
    parent = parents.get(id(node))
    return (
        isinstance(parent, ast.Call)
        and isinstance(parent.func, ast.Name)
        and parent.func.id in _ATTR_NAME_FUNCS
        and len(parent.args) >= 2
        and parent.args[1] is node
    )


def _mentions_annotations_path(value):
    parts = value.replace("\\", "/").strip("/").split("/")
    return "annotations" in parts


def _annotation_path_literals(source):
    """返回源码里绕过 annotation_view 的 annotations 路径字面量行号列表。"""
    with warnings.catch_warnings():
        # 被扫描源码里存在历史无效转义串（如 `\``），与门禁判定无关。
        warnings.simplefilter("ignore", DeprecationWarning)
        tree = ast.parse(source)
    parents = {}
    for parent in ast.walk(tree):
        for child in ast.iter_child_nodes(parent):
            parents[id(child)] = parent
    hits = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Constant) or not isinstance(node.value, str):
            continue
        if _is_docstring(node, parents) or _is_attribute_name_arg(node, parents):
            continue
        value = node.value
        if "//" in value:          # C/C++ 注释输出串，不是文件读取
            continue
        if _mentions_annotations_path(value):
            hits.append(node.lineno)
    return sorted(hits)


def _scan_all():
    actual = Counter()
    details = {}
    for path in sorted(GEN_DIR.rglob("*.py")):
        if path.name == "annotation_view.py" or path.name.startswith("test_"):
            continue
        rel = path.relative_to(GEN_DIR).as_posix()
        hits = _annotation_path_literals(path.read_text(encoding="utf-8"))
        if hits:
            actual[rel] = len(hits)
            details[rel] = hits
    return actual, details


def test_direct_annotation_reads_match_allowlist():
    actual, details = _scan_all()
    expected = Counter(ALLOWED_DIRECT_READ_LITERALS)
    if actual != expected:
        added = actual - expected
        removed = expected - actual
        raise AssertionError(
            "pipeline/gen 直接拼接 data/annotations 路径的字面量配额变化：\n"
            f"  新增未登记直读: {dict(added)}（行号: "
            f"{ {k: details.get(k) for k in added} }）\n"
            f"  已移除/减少: {dict(removed)}\n"
            "新增直读必须改走 pipeline/gen/annotation_view.py（单一读点）；"
            "若是有意减少存量直读，请同步下调本测试 allowlist。"
        )


def test_detector_flags_new_direct_read():
    source = (
        "import os\n"
        "P = os.path.join('x', 'data', 'annotations', 'foo.json')\n"
    )
    assert _annotation_path_literals(source) == [2]


def test_detector_ignores_docstrings_attribute_names_and_comment_strings():
    source = (
        '"""doc mentions data/annotations/foo.json"""\n'
        "x = getattr(obj, 'annotations')\n"
        "y = '// Auto-generated from data/annotations/globals.json'\n"
    )
    assert _annotation_path_literals(source) == []


def test_new_unregistered_file_would_fail_allowlist(monkeypatch, tmp_path):
    (tmp_path / "stages").mkdir()
    (tmp_path / "stages" / "newmod.py").write_text(
        "import os\n"
        "P = os.path.join('data', 'annotations', 'globals.json')\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(sys.modules[__name__], "GEN_DIR", tmp_path)
    actual, details = _scan_all()
    assert actual["stages/newmod.py"] == 1
    assert details["stages/newmod.py"] == [2]
    assert actual != Counter(ALLOWED_DIRECT_READ_LITERALS), (
        "新增直读未登记时，扫描结果必须与 allowlist 不等（从而测试失败）"
    )


def test_stage5_path_helper_calls_quota():
    stage5 = GEN_DIR / "stages" / "stage5_fixup.py"
    tree = ast.parse(stage5.read_text(encoding="utf-8"))
    counts = Counter()
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            if node.func.id in {
                "_annotation_path",
                "_annotations_dir",
                "_project_root",
            }:
                counts[node.func.id] += 1
    assert counts["_annotation_path"] == ALLOWED_STAGE5_PATH_HELPER_CALLS, (
        f"stage5_fixup 通过 _annotation_path 的直读调用数 {counts['_annotation_path']} "
        f"!= 允许的 {ALLOWED_STAGE5_PATH_HELPER_CALLS}；新增读点请改走 annotation_view"
    )
    assert counts["_annotations_dir"] == ALLOWED_STAGE5_ANNOTATIONS_DIR_CALLS
    assert counts["_project_root"] == ALLOWED_STAGE5_PROJECT_ROOT_CALLS


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-q"]))
