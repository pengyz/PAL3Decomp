"""阶段5 第一批：stage5_fixup 路径解析去 cwd + 惰性加载测试。

审计病灶（2026-12-18）：
* 多处 `open('data/annotations/...')` / `glob('data/annotations/...')` 依赖
  调用者 cwd；
* `_load_618_fastcall_names()` 在 4-dirname 路径失败后回退 `os.getcwd()`；
* `_fix_618_free_artifacts._fc = _load_618_fastcall_names()` 在模块导入期做 IO。

本测试在**非仓库 cwd** 下调用 helper，要求结果仍以 PROJECT_ROOT 为准；并断言
获取失败时显式报错（不再静默回退 cwd）、618 fastcall 名单为惰性加载。
"""
from __future__ import annotations

import ast
import os
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
for _p in (str(ROOT), str(ROOT / "pipeline"), str(ROOT / "pipeline" / "gen")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from stages import stage5_fixup as stage5  # noqa: E402


def test_path_helpers_are_project_root_absolute(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    root = stage5._project_root()
    ann = stage5._annotations_dir()
    enums = stage5._annotation_path("enums.json")
    assert root == str(ROOT), root
    assert os.path.isabs(root)
    assert os.path.isabs(ann)
    assert os.path.isabs(enums)
    assert ann == str(ROOT / "data" / "annotations")
    assert enums == str(ROOT / "data" / "annotations" / "enums.json")
    assert os.path.realpath(ann).startswith(os.path.realpath(str(ROOT)))
    assert str(tmp_path) not in enums
    assert os.path.exists(enums)


def test_project_root_missing_raises_instead_of_cwd_fallback(monkeypatch, tmp_path):
    monkeypatch.setattr(stage5.store, "project_root", None)
    monkeypatch.setattr(stage5.store, "annotations_dir", None)
    monkeypatch.delenv("PROJECT_ROOT", raising=False)
    # 伪造一个没有 pipeline/ 目录的源码位置，迫使全部合法来源都失败。
    fake_file = tmp_path / "no_such_project" / "gen" / "stages" / "stage5_fixup.py"
    monkeypatch.setattr(stage5, "__file__", str(fake_file))
    with pytest.raises(RuntimeError, match="cannot resolve PROJECT_ROOT"):
        stage5._project_root()
    with pytest.raises(RuntimeError, match="cannot resolve PROJECT_ROOT"):
        stage5._annotations_dir()


def test_no_getcwd_call_in_stage5_source():
    source = (
        ROOT / "pipeline" / "gen" / "stages" / "stage5_fixup.py"
    ).read_text(encoding="utf-8")
    tree = ast.parse(source)
    calls = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        func = node.func
        if isinstance(func, ast.Attribute) and func.attr == "getcwd":
            calls.append(node.lineno)
        elif isinstance(func, ast.Name) and func.id == "getcwd":
            calls.append(node.lineno)
    assert calls == [], f"stage5_fixup 不应再有 getcwd() 回退调用，行号: {calls}"


def test_reads_from_foreign_cwd_equal_repo_root_cwd(monkeypatch, tmp_path):
    monkeypatch.chdir(ROOT)
    root_enum = stage5._enum_member_types()
    root_globals = stage5._registered_global_types()

    monkeypatch.chdir(tmp_path)
    tmp_enum = stage5._enum_member_types()
    monkeypatch.setattr(stage5, "_REGISTERED_GLOBALS_CACHE", {})
    tmp_globals = stage5._registered_global_types()

    assert tmp_enum == root_enum
    assert tmp_globals == root_globals
    assert tmp_enum, "enums.json 读取为空（可能落到了 cwd）"
    assert tmp_globals, "globals.json 读取为空（可能落到了 cwd）"


def test_registered_global_cache_key_is_absolute_stable(monkeypatch, tmp_path):
    monkeypatch.setattr(stage5, "_REGISTERED_GLOBALS_CACHE", {})
    monkeypatch.chdir(tmp_path)
    stage5._registered_global_types()
    key = stage5._REGISTERED_GLOBALS_CACHE["key"]
    assert len(key) == 3
    assert key[0] == str(ROOT / "data" / "annotations" / "globals.json")
    assert os.path.isabs(key[0])
    assert isinstance(key[1], int) and isinstance(key[2], int)


def test_561_enum_reads_from_foreign_cwd(monkeypatch, tmp_path):
    monkeypatch.setenv("PAL3_ENABLE_561_ENUM", "1")
    sample = "int f(){\n ECPKMode i;\n ++i;\n}\n"
    monkeypatch.chdir(ROOT)
    root_out = stage5._fix_561_buckets(sample)
    monkeypatch.chdir(tmp_path)
    tmp_out = stage5._fix_561_buckets(sample)
    assert tmp_out == root_out
    assert "ECPKMode" in tmp_out or tmp_out == sample


def test_590_globals_reads_from_foreign_cwd(monkeypatch, tmp_path):
    import json

    data = json.loads(
        (ROOT / "data" / "annotations" / "globals.json").read_text(encoding="utf-8")
    )
    name = None
    for value in data.values():
        if isinstance(value, dict) and re.match(
            r"^char\s*\[\d+\]$", str(value.get("type") or "")
        ):
            name = value.get("name")
            if name:
                break
    assert name, "globals.json 中没有 char[N] 全局，夹具失效"
    sample = "int x = sizeof(%s);" % name
    monkeypatch.chdir(ROOT)
    root_out = stage5._fix_590_batch(sample)
    monkeypatch.chdir(tmp_path)
    tmp_out = stage5._fix_590_batch(sample)
    assert tmp_out == root_out
    assert sample != root_out, "sizeof(char[]) 应被替换为注解尺寸"


def test_618_fastcall_names_are_lazy_and_cwd_independent(monkeypatch, tmp_path):
    monkeypatch.setattr(stage5, "_618_FASTCALL_NAMES", None)
    monkeypatch.chdir(ROOT)
    root_names = stage5._load_618_fastcall_names()
    monkeypatch.setattr(stage5, "_618_FASTCALL_NAMES", None)
    monkeypatch.chdir(tmp_path)
    tmp_names = stage5._load_618_fastcall_names()
    assert tmp_names == root_names
    assert set(root_names) >= {
        "PAL3_LoadUICursor",
        "PopMatrixStacks",
        "PushMatrixStacks",
    }


def test_618_missing_read_does_not_raise(monkeypatch):
    monkeypatch.setattr(stage5, "_618_FASTCALL_NAMES", None)

    def _boom():
        raise RuntimeError("annotation_view unavailable")

    monkeypatch.setattr(stage5, "_annotation_view", _boom)
    assert stage5._load_618_fastcall_names() == {}
    # 调用侧也不得炸。
    code = "void foo(void)\n{\n}\n"
    assert stage5._fix_618_free_artifacts(code) == code


def test_618_fastcall_load_is_not_module_import_io():
    source = (
        ROOT / "pipeline" / "gen" / "stages" / "stage5_fixup.py"
    ).read_text(encoding="utf-8")
    tree = ast.parse(source)
    top_level_calls = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue
        for child in ast.walk(node):
            if isinstance(child, ast.Call) and isinstance(child.func, ast.Name):
                if child.func.id == "_load_618_fastcall_names":
                    top_level_calls.append(child.lineno)
            if isinstance(child, ast.Attribute) and child.attr == "_fc":
                top_level_calls.append(child.lineno)
    assert top_level_calls == [], (
        "618 fastcall 名单不得在模块导入期加载，发现顶层调用/赋值: "
        f"{top_level_calls}"
    )
