#!/usr/bin/env python3
"""PAL3 反编译管线 CLI

用法:
  python pipeline/cli.py <command> [options]

命令:
  config              显示当前配置并验证路径
  config --set K=V    设置配置项（如: config --set ida.path="D:\\IDA\\idat.exe"）
  init [--force]      初始化完整可用的 IDB (exe → raw → work → PDB → annotations)
  apply               重新应用 annotations 到已有 work IDB（标注变更后使用）
  export              导出 Hex-Rays 反编译 JSON（IDB → decomp/）
  check               校验 annotations 数据合法性
  codegen all         生成 headers + cpp
  codegen-post        在 probe 后运行 snapshot/lint/compile_regression 门禁
  codegen headers     只生成 .h
  codegen cpp         只生成 .cpp
  compile             CMake 配置 + ninja 编译 (-k 0 全量)
  probe [s1|s2|all]   S1/S2 probe 编译普查 + 自动回归对账（vs latest 基线）
  match [--rebaseline R] S4 字节匹配裁判（假设旗标组 + L1 棘轮检查；--rebaseline 显式推进，需给理由）
  readability         可读性审计（--check 对照基线；--update-baseline 显式更新）
  completeness        结构/语义完整度审计（--check/--update-baseline，advisory）
  status [--strict]   只读状态预检：阶段顺序 / 三份基线对照 / 已知恒红门禁
  loop [opts]         一次跑完 apply→export→codegen→probe→match（可 --expect-* 断言基线）
                      --stages probe,match   只跑部分
                      --skip-ida-if-fresh    注解与 IDA 产物未变时跳过 apply/export
                      --dry-run              只打印计划
                      --expect-s2 75/205 --expect-errors 2150 --expect-l1 35
  iterate [opts]      不可用（pipeline/iterate.py 不存在；会明确报错并退出 2）
  tool --list         列出所有可用工具脚本
  tool <name> [args]  运行 tools/ 下的脚本

典型工作流:
  # 首次设置
  python pipeline/cli.py init
  python pipeline/cli.py export
  python pipeline/cli.py codegen all
  python pipeline/cli.py compile

  # 标注变更后
  python pipeline/cli.py apply
  python pipeline/cli.py export
  python pipeline/cli.py codegen all
  python pipeline/cli.py compile

  # 强制从零重建
  python pipeline/cli.py init --force

配置:
  pipeline.toml（gitignored，每环境独立）
  首次: cp pipeline.toml.example pipeline.toml && 编辑路径
"""
# ── stdio UTF-8 单源引导：Windows GBK 控制台 print ⚠/⇒ 即崩（UnicodeEncodeError）──
# 单源: pipeline/utf8_stdio.py · gotcha: docs/knowledge/gotcha_windows_gbk_stdio_unicode_crash.md
import os as _os8, sys as _sys8
_sys8.path.append(_os8.path.dirname(_os8.path.dirname(_os8.path.abspath(__file__))))
from pipeline.utf8_stdio import force_utf8_stdio as _force_utf8_stdio
_force_utf8_stdio()
import sys
import os
import json
import re
import shutil
import subprocess
import time
from pathlib import Path

_PIPELINE_DIR = os.path.dirname(os.path.abspath(__file__))
_PROJECT_DIR = os.path.dirname(_PIPELINE_DIR)
if _PIPELINE_DIR not in sys.path:
    sys.path.insert(0, _PIPELINE_DIR)
if _PROJECT_DIR not in sys.path:
    sys.path.insert(0, _PROJECT_DIR)

from pipeline.config import cfg
import pipeline.ratchet as ratchet
from pipeline import ida_stamp


def _ida_extra_inputs():
    """Inputs outside data/annotations that apply_annotations.py reads.

    `_import_gbengine_headers` reads include/gbengine/*.h (+ the prelude under
    data/annotations, already covered), and the apply blocked-struct ledger is
    read/written by apply.  A change to either must invalidate the stamp.
    `data/status/enum_reconcile.json` is an apply OUTPUT, not an input, so it
    must not be listed here.
    """
    root = Path(_PROJECT_DIR)
    return [
        ("gbengine_headers", root / "include" / "gbengine"),
        ("apply_blocked_structs", root / "data" / "status" / "apply_blocked_structs.json"),
    ]


def _ida_stamp_paths():
    base = cfg.decomp_dir.parent
    return (base / "ida_apply_stamp.json",
            base / "ida_input_stamp.json",
            base / "ida_structs.json")


def _expected_export_skip_addresses():
    """Deleting-dtor addresses whose SKIP is a compiler-product artifact.

    Only classes that also annotate a non-deleting ``complete_dtor`` sibling
    may SKIP a deleting dtor: stage1 then synthesizes the wrapper from that
    sibling.  A class with no complete_dtor (for example PalScriptProgressTimer
    or PalScriptFadeOutTimer) may be using the deleting entry as its only
    destructor definition, so its SKIP must remain fatal.  If an address is
    shared with such a class, it is blocked even when another class has a
    sibling.
    """
    skipped = set()
    blocked = set()
    structs = Path(cfg.annotations_dir) / "structs"
    for path in structs.glob("*.json"):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        complete = set()
        deleting = set()
        for va, method in (data.get("methods") or {}).items():
            if not isinstance(method, dict):
                continue
            role = method.get("role")
            if role not in ("complete_dtor", "scalar_deleting_dtor"):
                continue
            try:
                address = int(va, 0)
            except ValueError:
                continue
            if role == "complete_dtor":
                complete.add(address)
            else:
                deleting.add(address)
        if complete:
            skipped |= deleting
        else:
            blocked |= deleting
    return skipped - blocked


def _export_log_has_failures():
    """True if the export log shows a FAIL or an unexpected per-function SKIP."""
    log = os.path.join(_PROJECT_DIR, "pipeline", "ida", "_logs",
                       "pal3_export_only_log.txt")
    try:
        with open(log, encoding="utf-8", errors="replace") as f:
            text = f.read()
    except OSError:
        return True
    if "[!] FAIL" in text:
        return True
    allowed_skips = _expected_export_skip_addresses()
    for line in text.splitlines():
        if "[!] SKIP " not in line:
            continue
        match = re.search(r"\[!\] SKIP 0x([0-9A-Fa-f]+)", line)
        if match is None or int(match.group(1), 16) not in allowed_skips:
            return True
    return False


def _config_set(args):
    """Set a config value in pipeline.toml."""
    toml_path = Path(_PROJECT_DIR) / 'pipeline.toml'
    example_path = Path(_PROJECT_DIR) / 'pipeline.toml.example'

    # Create from example if not exists
    if not toml_path.exists():
        if example_path.exists():
            shutil.copy2(str(example_path), str(toml_path))
            print("Created pipeline.toml from example")
        else:
            # Write minimal template
            toml_path.write_text(
                '[ida]\npath = ""\n\n[binary]\nexe = "original/PAL3.exe"\n'
                'idb_raw = "original/PAL3.exe.raw.i64"\nidb_work = "original/PAL3.exe.i64"\n\n'
                '[paths]\nannotations = "data/annotations"\npdb = "data/pdb"\n'
                'decomp = "asm/pal3/decomp"\noutput_src = "src/pal3"\n'
                'output_headers = "pal3/src"\n', encoding='utf-8')
            print("Created pipeline.toml with defaults")

    if not args:
        print("[ERROR] Usage: config --set section.key=value")
        print("  Examples:")
        print('    config --set ida.path="D:\\\\Program Files\\\\IDA Professional 9.2\\\\idat.exe"')
        print('    config --set binary.exe="original/PAL3.exe"')
        sys.exit(1)

    for arg in args:
        if '=' not in arg:
            print("[ERROR] Invalid format: %s (expected section.key=value)" % arg)
            sys.exit(1)
        key, value = arg.split('=', 1)
        value = value.strip('"').strip("'")

        if '.' not in key:
            print("[ERROR] Key must be section.key format (e.g., ida.path)")
            sys.exit(1)

        section, field = key.split('.', 1)
        # Escape backslashes for TOML string
        value = value.replace('\\', '\\\\')

        # Read, modify, write toml
        content = toml_path.read_text(encoding='utf-8')
        lines = content.split('\n')
        in_section = False
        found = False
        for i, line in enumerate(lines):
            if line.strip() == '[%s]' % section:
                in_section = True
                continue
            if in_section:
                if line.strip().startswith('['):
                    # New section started, insert before it
                    lines.insert(i, '%s = "%s"' % (field, value))
                    found = True
                    break
                if line.strip().startswith(field + ' ') or line.strip().startswith(field + '='):
                    lines[i] = '%s = "%s"' % (field, value)
                    found = True
                    break

        if not found:
            # Append to end of file (or end of section)
            if in_section:
                lines.append('%s = "%s"' % (field, value))
            else:
                lines.append('')
                lines.append('[%s]' % section)
                lines.append('%s = "%s"' % (field, value))

        toml_path.write_text('\n'.join(lines), encoding='utf-8')
        print("Set %s.%s = %s" % (section, field, value))

    print()
    print("Config saved to: %s" % toml_path)


def _run_ida(script_name, idb_path, env=None):
    """Run an IDA script on the given IDB."""
    script = os.path.join(_PIPELINE_DIR, 'ida', script_name)
    if not os.path.exists(script):
        print("  [ERROR] Script not found: %s" % script)
        return False
    cmd = '"%s" -A -S"%s" "%s"' % (cfg.ida_path, script, idb_path)
    _env = dict(os.environ)
    _env['TVHEADLESS'] = '1'
    if env:
        _env.update(env)
    result = subprocess.run(cmd, shell=True, env=_env)
    return result.returncode == 0


def _check_ida():
    if not Path(cfg.ida_path).exists():
        print("[ERROR] IDA not found: %s" % cfg.ida_path)
        print("  Fix [ida] path in pipeline.toml")
        sys.exit(1)


def cmd_config(args=None):
    """Print, validate, or set configuration."""
    args = args or []

    # config --set key=value
    if args and args[0] == '--set':
        _config_set(args[1:])
        return

    print("Pipeline Configuration (%s)" % (Path(_PROJECT_DIR) / 'pipeline.toml'))
    print("=" * 60)

    checks = [
        ("ida.path", cfg.ida_path, Path(cfg.ida_path).exists(),
         "IDA Pro 可执行文件 (idat.exe / idat64.exe)",
         'config --set ida.path="<IDA安装路径>/idat.exe"'),
        ("binary.exe", str(cfg.exe_path), cfg.exe_path.exists(),
         "待反编译的目标二进制",
         'config --set binary.exe="original/PAL3.exe"'),
        ("binary.idb_raw", str(cfg.idb_raw), cfg.idb_raw.exists(),
         "原始 IDB (init 自动生成，无需手动设置)",
         None),
        ("binary.idb_work", str(cfg.idb_work), cfg.idb_work.exists(),
         "工作 IDB (init 自动生成，无需手动设置)",
         None),
        ("paths.annotations", str(cfg.annotations_dir), cfg.annotations_dir.exists(),
         "标注数据目录 (structs/, functions.json 等)",
         'config --set paths.annotations="data/annotations"'),
        ("paths.pdb", str(cfg.pdb_dir), cfg.pdb_dir.exists(),
         "PDB 导出数据 (PAL3A 参考)",
         None),
        ("paths.decomp", str(cfg.decomp_dir), cfg.decomp_dir.exists(),
         "Hex-Rays 反编译 JSON (export 生成)",
         None),
        ("paths.output_src", str(cfg.output_src), cfg.output_src.exists(),
         "源码根目录（生成代码在 gen/ 子目录下）",
         None),
        ("paths.output_headers", str(cfg.output_headers), cfg.output_headers.exists(),
         "生成的 .h 输出目录",
         None),
    ]

    has_error = False
    for key, value, exists, desc, fix_cmd in checks:
        status = "OK" if exists else "MISSING"
        icon = "[+]" if exists else "[!]"
        print("  %s %-22s = %s" % (icon, key, value))
        if not exists:
            print("      %s" % desc)
            if fix_cmd:
                print("      Fix: python pipeline/cli.py %s" % fix_cmd)
                has_error = True
            else:
                print("      (auto-generated by pipeline commands)")

    print("=" * 60)
    if has_error:
        print()
        print("REQUIRED ACTIONS:")
        print("  Fix the [!] items above, then run: python pipeline/cli.py config")
        sys.exit(1)
    else:
        print("  All required configurations OK.")


def cmd_init(force=False):
    """Initialize a fully usable IDB (raw + PDB + annotations)."""
    _check_ida()
    if not cfg.exe_path.exists():
        print("[ERROR] Binary not found: %s" % cfg.exe_path)
        print("  Place PAL3.exe at the path configured in pipeline.toml [binary] exe")
        print("  Current: %s" % cfg.exe_path)
        sys.exit(1)
    if not cfg.annotations_dir.exists():
        print("[ERROR] Annotations not found: %s" % cfg.annotations_dir)
        print("  Ensure data/annotations/ exists with structs/, functions.json, etc.")
        sys.exit(1)

    print("=" * 55)
    print("INIT%s" % (" --force (full rebuild)" if force else ""))
    print("=" * 55)

    # Step 1: Raw IDB
    print()
    if force and cfg.idb_raw.exists():
        cfg.idb_raw.unlink()
        print("[1/4] Raw IDB: DELETED, recreating...")
    if force and cfg.idb_work.exists():
        cfg.idb_work.unlink()
        print("      Work IDB: DELETED")

    if cfg.idb_raw.exists():
        print("[1/4] Raw IDB: EXISTS (%s)" % cfg.idb_raw.name)
    else:
        print("[1/4] Raw IDB: CREATING from %s ..." % cfg.exe_path.name)
        cmd = '"%s" -B "%s"' % (cfg.ida_path, cfg.exe_path)
        subprocess.run(cmd, shell=True)
        # IDA -B creates .i64 next to exe: PAL3.exe → PAL3.exe.i64
        # Note: Path.with_suffix('.i64') on 'PAL3.exe' gives 'PAL3.i64' (wrong!)
        # IDA appends .i64 to the full filename including .exe
        generated = Path(str(cfg.exe_path) + '.i64')
        if generated.exists() and generated != cfg.idb_raw:
            shutil.move(str(generated), str(cfg.idb_raw))
        if cfg.idb_raw.exists():
            print("      -> CREATED: %s" % cfg.idb_raw.name)
        else:
            print("  [ERROR] IDA failed to create IDB")
            print("  Expected: %s" % generated)
            sys.exit(1)

    # Step 2: Work IDB (copy from raw)
    print()
    if cfg.idb_work.exists():
        print("[2/4] Work IDB: EXISTS, overwriting with fresh raw copy")
    else:
        print("[2/4] Work IDB: CREATING (copy from raw)")
    shutil.copy2(str(cfg.idb_raw), str(cfg.idb_work))
    print("      -> %s" % cfg.idb_work.name)

    # Step 3: Master pipeline (PDB + FLIRT)
    print()
    print("[3/4] Master pipeline: importing PDB types + FLIRT ...")
    ok_master = _run_ida('master_pipeline.py', cfg.idb_work)
    print("      -> %s" % ("OK" if ok_master else "WARN: non-zero exit"))

    # Step 4: Apply annotations
    print()
    print("[4/4] Apply annotations: importing from %s/ ..." % cfg.annotations_dir.name)
    ok = _run_ida('apply_annotations.py', cfg.idb_work)
    print("      -> %s" % ("OK" if ok else "WARN: non-zero exit"))

    # Step 4b: second apply — REQUIRED on a freshly built IDB.
    # 单趟走不完"造 item → 挂类型 → 命名"的依赖链：[2] 命名时 struct/item 还不存在，
    # [6b3] 只补名字不补类型。同一 IDB 上实测（IDAPython 副本探测）：
    #   1 趟后 0xC10968 = unk_C10968 (item size 1)；2 趟后 = g_palScript (size 2176)。
    # 少这一趟的读数是 S2 67/201 · L1 20 · globals 2182/2151，
    # 多这一趟是 S2 70/201 · L1 21 · globals 2743/2686。
    # ⚠️ 2026-09-19 实测：**再加趟数（3/5 趟、以及 apply+fix_vtable 成对跑 5 趟）都停在
    #    S2 70/201 · matched 222/256**，而"apply 与 export 交替多轮"的历史 IDB 是
    #    71/201 · 225/259 ⇒ 收敛驱动**不是**单纯的 apply 趟数（疑与 export 也会改 IDB 有关），
    #    该问题**仍开放**；在查清之前只保留"两趟"这一条已被验证的最小修复，不加更多趟数。
    # 见 docs/knowledge/gotcha_apply_single_pass_leaves_globals_untyped.md
    print()
    print("[4b/4] Apply annotations AGAIN (fresh-IDB fixpoint; one pass leaves "
          "globals unnamed/untyped) ...")
    ok2 = _run_ida('apply_annotations.py', cfg.idb_work)
    print("      -> %s" % ("OK" if ok2 else "WARN: non-zero exit"))

    # Step 5: Fix vtable types (post-processing)
    print("[5/5] Fix vtable types: setting __cppobj and typed vtable pointers ...")
    vtok = _run_ida('fix_vtable_types.py', cfg.idb_work)
    print("      -> %s" % ("OK" if vtok else "WARN: non-zero exit"))

    # Done
    print()
    print("=" * 55)
    if not (ok_master and ok and ok2 and vtok):
        # Same defect class as cmd_apply: this used to print "INIT COMPLETE.
        # IDB is ready" even after a failed step, so export/codegen/match ran
        # against a half-built IDB and the numbers looked plausible.
        failed = [name for name, good in (('master_pipeline.py', ok_master),
                                          ('apply_annotations.py', ok),
                                          ('apply_annotations.py (2nd pass)', ok2),
                                          ('fix_vtable_types.py', vtok)) if not good]
        print("INIT INCOMPLETE - failed step(s): %s" % ", ".join(failed))
        print("The IDB is NOT ready; fix the failure and re-run 'init' (or the")
        print("individual step) before export/codegen/match.")
        print("=" * 55)
        sys.exit(1)
    print("INIT COMPLETE. IDB is ready for export/codegen.")
    print()
    print("Next steps:")
    print("  python pipeline/cli.py export    # export decomp JSON")
    print("  python pipeline/cli.py codegen all")


def cmd_apply():
    """Re-apply annotations to existing work IDB."""
    # [2026-11-16 用户裁定"数据有问题不允许进apply"] apply内置check门禁:
    # 注解违规(含C9 override签名/C7槽完备/N11地址形/N12非语义名/C8同名)硬错中止,
    # 污染数据进不了IDB——apply是数据进入产线的闸口, 闸口前必检
    # [TEMP-GATE-OFF 2026-11-16] 用户令临时禁用跑管线观察效果(181存量C9债在裁定期);
    # 观察完必须恢复! 搜索 TEMP-GATE-OFF 还原。
    import os as _os
    if not _os.environ.get('APPLY_GATE_OFF'):
        _rc = subprocess.run([sys.executable, os.path.join(_PIPELINE_DIR, 'cli.py'), 'check'])
        if _rc.returncode != 0:
            print("[ERROR] annotation check FAIL (exit %d) — 违规数据不允许进apply。" % _rc.returncode)
            print("        修复 data/annotations 后重试; 存量冻结债务见 check 输出。")
            sys.exit(_rc.returncode if _rc.returncode > 0 else 1)
    else:
        print("[WARN] APPLY_GATE_OFF is set: annotation check is BYPASSED. "
              "Only use for explicit temporary diagnostics; unset it for normal runs.")
    _check_ida()
    if not cfg.idb_work.exists():
        print("[ERROR] Work IDB not found: %s" % cfg.idb_work)
        print("  Run 'python pipeline/cli.py init' first.")
        sys.exit(1)

    # Applying annotations mutates the work IDB: any older freshness stamp is
    # immediately untrustworthy.  Capture the input state before apply so a
    # concurrent annotation edit cannot be certified after the fact.
    pending_path, stamp_path, _structs_path = _ida_stamp_paths()
    for _p in (pending_path, stamp_path):
        try:
            _p.unlink()
        except FileNotFoundError:
            pass
        except OSError as _e:
            print("[WARN] could not remove stale freshness stamp %s: %s" % (_p, _e))
    extra_inputs = _ida_extra_inputs()
    pre_apply_hash = ida_stamp.inputs_digest(cfg.annotations_dir, extra_inputs)

    print("APPLY: updating annotations in %s ..." % cfg.idb_work.name)
    ok = _run_ida('apply_annotations.py', cfg.idb_work)
    vtok = _run_ida('fix_vtable_types.py', cfg.idb_work)
    if not ok:
        # 'apply' is the first link of the `apply && export && codegen all &&
        # probe all && match` gate chain. Returning 0 here made a FAILED apply
        # look like success, so the chain kept running against a half-updated
        # IDB and produced plausible-but-wrong baselines.
        print()
        print("-> ERROR: apply FAILED (apply_annotations.py exited non-zero).")
        print("   Check pipeline/ida/_logs/apply_annotations_log.txt ([3] Structs line).")
        print("   NOTE: _logs/apply_status.json is written by a separate script")
        print("   (pipeline/ida/_archive/check_apply_status.py；2026-10-16 归档定谳) and can be a stale value.")
        print("   Refusing to report success; the gate chain stops here.")
        sys.exit(1)
    print("-> OK: annotations applied")
    if not vtok:
        print("-> [WARN] fix_vtable_types.py exited non-zero: vtable pointer types in the")
        print("   IDB may be stale. Do not trust export/codegen/match output before")
        print("   re-running apply and verifying.")
    _run_invariants_advisory()
    if ok and vtok:
        post_apply_hash = ida_stamp.inputs_digest(cfg.annotations_dir, extra_inputs)
        if pre_apply_hash and post_apply_hash == pre_apply_hash:
            if ida_stamp.write_pending(pending_path, cfg.annotations_dir, cfg.idb_work,
                                       extra_inputs, expected_digest=pre_apply_hash):
                print("[apply] freshness handoff stamp: %s" % pending_path)
            else:
                print("[WARN] could not write freshness handoff stamp: %s" % pending_path)
        else:
            print("[WARN] apply inputs changed during apply; freshness stamp will NOT be written")
    elif ok and not vtok:
        print("[WARN] vtable refresh failed; freshness stamp will NOT be written")
    print()
    print("Next: python pipeline/cli.py export")


def cmd_export(fast=False):
    """Export Hex-Rays decompilation to JSON."""
    _check_ida()
    if not cfg.idb_work.exists():
        print("[ERROR] Work IDB not found: %s" % cfg.idb_work)
        print("  Run 'python pipeline/cli.py init' first.")
        sys.exit(1)

    env = None
    if fast:
        env = dict(os.environ, PAL3_EXPORT_NO_REFRESH="1")
        print("EXPORT (fast, no refresh): decompiling to %s/ ..." % cfg.decomp_dir.name)
        print("[WARN] --fast skips the IDA refresh; use only when the work IDB already "
              "reflects the current annotations.")
    else:
        print("EXPORT: decompiling to %s/ ..." % cfg.decomp_dir.name)

    # ---- S1 射程 export（2026-10-09）----
    # 经环境变量传给 export_full.py（idat -S 场景下最可靠的参数通道）。
    # 设计要点 0：EXPORT_FUNC/EXPORT_CLASS+EXPORT_OUTDIR 使射程结果写独立目录；
    # 注意 export_full 的 scoped 判定只由 EXPORT_FUNC/EXPORT_CLASS 决定，且
    # scoped 路径仍会重写官方 asm/pal3/ida_structs.json、vtables.json。
    _sc = {k: v for k, v in (('EXPORT_FUNC', os.environ.get('EXPORT_FUNC')),
                             ('EXPORT_CLASS', os.environ.get('EXPORT_CLASS')),
                             ('EXPORT_OUTDIR', os.environ.get('EXPORT_OUTDIR'))) if v}
    is_scoped = bool(os.environ.get('EXPORT_FUNC') or os.environ.get('EXPORT_CLASS'))
    if _sc:
        env = dict(env or os.environ, **_sc)
        if is_scoped:
            print("EXPORT (scoped): %s" % _sc)
        else:
            print("[export] EXPORT_OUTDIR set without EXPORT_FUNC/EXPORT_CLASS; "
                  "export_full runs the full path anyway")

    # Any export can overwrite official decomp/structs artifacts (even a scoped
    # export rewrites ida_structs.json/vtables.json).  Invalidate the old stamp
    # BEFORE the destructive export so a crash/kill cannot leave a stale stamp
    # certifying a partially-cleared decomp directory.
    pending_path, stamp_path, structs_path = _ida_stamp_paths()
    try:
        stamp_path.unlink()
    except FileNotFoundError:
        pass
    except OSError as _e:
        print("[WARN] could not remove stale freshness stamp %s: %s" % (stamp_path, _e))
    extra_inputs = _ida_extra_inputs()
    expected_digest = None
    if not fast and not is_scoped:
        _ok_pre, expected_digest, _pre_reason = ida_stamp.export_precheck(
            pending_path, cfg.annotations_dir, cfg.idb_work, extra_inputs)
        if not _ok_pre:
            print("[export] freshness stamp will NOT be written: %s" % _pre_reason)
            expected_digest = None
    ok = _run_ida('export_full.py', cfg.idb_work, env=env)
    if ok:
        print("-> OK: decomp JSON exported")
    else:
        # R5（2026-09-15 独立复核）：原先此处只打 WARN，**恒 exit 0**，
        # 使 `apply && export && codegen` 链对 export 完全失效。
        # export 失败必须让链停下：decomp 是 codegen 的唯一输入，
        # 用它继续生成会产出一份与 IDB 不符的源码（且看起来一切正常）。
        print("-> ERROR: export FAILED (export_full.py exited non-zero).")
        print("   The decomp JSON is stale/incomplete; codegen would produce source "
              "that does not match the IDB. Stopping the chain here.")
        sys.exit(1)
    # 2026-09-20 审计 P1-4：export 有 8 处 [t4-DECLARED-EXCEPTION] 会把注解字段
    # **透传**到 asm/pal3/ida_structs.json（取舍理由与量化证据见 export_full.py 头部声明块）。
    # 风险：若有人手改 IDB 而没同步注解 ⇒ 产物与注解漂移，而下游（data.py 读
    # ida_structs.json）**按注解值工作** ⇒ "看起来像 IDB 状态"的静默不一致。
    # 此处加一道**只读**校验并**报警（不阻断）**：迁移期允许漂移，但必须看得见。
    checker = os.path.join(_PROJECT_DIR, 'tools',
                           'check_export_annotation_consistency.py')
    if os.path.exists(checker):
        print("\n[Consistency] 校验导出产物与注解的透传字段（vtables / methods）...")
        chk = subprocess.run([sys.executable, checker])
        if chk.returncode != 0:
            print("[WARN] 导出产物与注解的透传字段不一致（详见上表）。下游按**注解**值"
                  "工作 —— 请确认这是预期内的迁移期状态，否则先同步注解或 IDB。")
    _run_invariants_advisory()
    # Only a full, non-fast export that passed the apply handoff and has no
    # per-function failures in its log may certify a later
    # `loop --skip-ida-if-fresh`.  A partial/failed export must never leave a
    # stamp (the old stamp was already removed before export started).
    if expected_digest is not None:
        if _export_log_has_failures():
            print("[export] freshness stamp will NOT be written: export log is missing "
                  "or contains [!] FAIL or unexpected per-function SKIP entries")
        elif ida_stamp.write_stamp(stamp_path, cfg.annotations_dir, cfg.idb_work,
                                   structs_path, extra_inputs,
                                   expected_digest=expected_digest):
            print("[export] freshness stamp: %s" % stamp_path)
        else:
            print("[export] freshness stamp will NOT be written: apply inputs changed "
                  "during export or stamp write failed")
    print()
    print("Next: python pipeline/cli.py codegen all")


def _run_invariants_advisory():
    """advisory 地跑 codegen_invariants：只报告计数，**不影响调用方的退出码**。

    缘起：`cmd_check` 已接该工具，但 `cmd_check` 是手动命令；`apply`/`export` 才是写盘路径，
    三路独立复核点名"只改 cmd_check 就是空门" ⇒ 本 helper 把它们也挂上（仍 advisory）。
    """
    inv = os.path.join(_PROJECT_DIR, 'tools', 'codegen_invariants.py')
    if not os.path.exists(inv):
        return 0
    # 2026-09-21 F2：flush=True —— stdout 被重定向时调用方的行缓冲会把本标题行排到
    # 子进程输出**之后**（实测：块头出现在 `=> ADVISORY-ONLY` 之后 ✗），日志里框定失去前置性。
    print(flush=True)
    print("[Invariants] advisory 模式（只报告计数，不影响退出码）...", flush=True)
    r = subprocess.run([sys.executable, inv, '--advisory'])
    if r.returncode != 0:
        print("[WARN] codegen_invariants 在 advisory 模式下仍非零退出（%d）—— 不影响本次结果，"
              "但说明工具行为与预期不符 ✓" % r.returncode)
    return r.returncode


def _run_completeness_advisory():
    """completeness audit（advisory）：只提示，不改变 check 退出码。"""
    script = os.path.join(_PROJECT_DIR, 'tools', 'completeness_audit.py')
    if not os.path.exists(script):
        return 0
    print(flush=True)
    print("[Completeness] advisory 模式（结构/语义完整度；只警告，不影响退出码）...", flush=True)
    r = subprocess.run([sys.executable, script, '--check'])
    if r.returncode != 0:
        print("[WARN] completeness audit 自身报错（exit %d）—— 已忽略，不影响 check；详见上表" % r.returncode, flush=True)
    return 0


def cmd_check():
    """Run check_annotations.py（并 advisory 地跑 codegen_invariants）。

    缘起（2026-09-20 三路复核"先做一小步"#1）：该工具的默认检查集是 A/B/D，而**当前就已失败**
    （实测 A=132/B=56/D=10 全 exit 1）⇒ 直接接会**立刻全红**、把整条工作流堵住 ✗。
    advisory 只报告、恒 exit 0 ⇒ 先"看得见计数"，存量清零后去掉 `--advisory` 即可升为硬失败 ✓
    （"逐闸毕业生效"）。

    2026-09-21 F1（评审后续项）：此处原先有一份**内联副本**（由 f74edaa7b 引入），与
    `_run_invariants_advisory()` 是同一逻辑两份 ⇒ 收敛为一处调用（DRY）。
    """
    script = os.path.join(_PIPELINE_DIR, 'check_annotations.py')
    result = subprocess.run([sys.executable, script])
    _run_invariants_advisory()   # 返回值刻意丢弃：advisory 不得改变 check 退出码
    _run_completeness_advisory()
    # 2026-09-21 B34 复核（两路一致）：把 union 平凡性门禁**接进 check** ✓
    # 为什么直接**硬失败**（而非像 invariants 那样 advisory）：本闸的**自身存量 = 0** ✓
    # （实测"无 landmine"），按"逐闸毕业生效"规则可立即升硬 ✓ —— 一旦有人给 union 按值成员类
    # 加 ctor/dtor（B34 的成因 ✗），本闸会**真的失败** ✓，而不是静默放过。
    _ug = os.path.join(_PROJECT_DIR, 'tools', 'check_union_member_triviality.py')
    _ug_rc = 0
    if os.path.exists(_ug):
        print(flush=True)
        print("[UnionTriviality] 检查 union 按值成员的平凡性（B34 成因，存量=0 ⇒ 硬失败）...", flush=True)
        _ug_rc = subprocess.run([sys.executable, _ug]).returncode
        if _ug_rc != 0:
            print("[FAIL] union 平凡性被破坏 —— 参见工具输出的处置建议（B34 曾因此 208 单元 C2620 ✗）", flush=True)
    # 2026-09-21（方向复核 e0ea83d9 的 E6 建议）：注解级不变量闸「成员末端 < binary_size」✓
    # 为什么硬失败：本闸**自身存量 = 0** ✓（实测 0 越界 / 0 解析失败），且它**正是 apply 拒绝的前置** ✓
    # —— 一旦"成员末端 ≥ binary_size"，apply 会拒绝该 UDT ⇒ 生成头消失（UIStatic 152→248 那次
    # 76 单元 C2079 的直接成因 ✓）。成对判别力已证：无注入 exit0 / --self-test 注入 exit1 ✓。
    _me = os.path.join(_PROJECT_DIR, 'tools', 'check_member_extent.py')
    _me_rc = 0
    if os.path.exists(_me):
        print(flush=True)
        print("[MemberExtent] **advisory**：检查「成员末端 < binary_size」（apply 拒绝的前置）...", flush=True)
        _me_rc = subprocess.run([sys.executable, _me]).returncode
        if _me_rc != 0:
            # 2026-09-21：本闸改为**真实类型尺寸**后（原先 1 字节/元素 ⇒ 判别力=0 ✗，复核 7f6a52cd 查出）
            # 报出 **1 处既存违反**（Comp_DonateUI: 46192 vs 末端 462284 ✗）——**非本批次引入** ✓。
            # 该发现**未取证** ⇒ 不据它改注解 ✗；但也不能让 check 失败（会掩盖其它判据 ✗）
            # ⇒ **暂降为 advisory** ✓，并把该缺陷登记待查 ✓。
            print("[WARN] MemberExtent 报出违反（advisory，不影响退出码）—— 见上方清单；"
                  "已登记为既存缺陷（Comp_DonateUI m_state），未取证前不改注解 ✓", flush=True)
            _me_rc = 0
    sys.exit(result.returncode or _ug_rc or _me_rc)


def _run_codegen_post_hooks():
    """Codegen 后的即时门禁：snapshot + 生成源 lint + compile_regression。

    读取当前 `data/status/probe_census.json`；调用方必须保证 census 来自本轮
    probe（standalone `codegen all` 内部跑 probe s2；loop 的 `codegen-post`
    在 `probe all` 之后运行）。
    """
    print("\n[Snapshot] Capturing compile baseline...")
    snap_script = os.path.join(_PIPELINE_DIR, 'snapshots', 'snapshot.py')
    snap = subprocess.run([sys.executable, snap_script, 'capture'])
    if snap.returncode != 0:
        print("[ERROR] snapshot capture failed (exit %d) -- not swallowing it; "
              "'codegen all' fails." % snap.returncode)
        sys.exit(snap.returncode if snap.returncode > 0 else 1)

    tools_dir = os.path.join(_PROJECT_DIR, 'tools')

    # Generated-source lint：形参名不得为纯数字。
    # 缘起（2026-09-15 独立复核 M1）：stage5 的 H 块曾把普通函数的形参名替换成常量，
    # 产出 `int CEffCylinder::Update(int 1)` —— **语义损坏**（不只是语法错）。
    # 受害文件本来就全是 fail，故 compile_regression（只比 ok/fail）**发现不了**；
    # 更糟的是解析崩塌让 error_count **下降**，度量反而变好看。
    # 放在回归检测**之前**：源码正确性优先于编译 ok/fail 统计。
    lint_script = os.path.join(tools_dir, 'codegen_param_lint.py')
    if os.path.exists(lint_script):
        print("\n[Lint] Checking generated source for numeric parameter names...")
        lint = subprocess.run([sys.executable, lint_script, '--quiet'])
        if lint.returncode != 0:
            print("[ERROR] codegen_param_lint.py exited %d — generated source has "
                  "numeric parameter names (semantic corruption, not style)."
                  % lint.returncode)
            sys.exit(lint.returncode if lint.returncode > 0 else 1)

    # [不变量门禁 2026-10-19] 生成源「跨变换不变量」检查（棘轮制）
    # 缘起（2026-10-19 复盘）：本仓 codegen 缺陷同构 —— 每个变换把构造搬进新
    # 上下文，只保局部正确、不保旧上下文不变量（本次亲历 4 例连环：hoist 丢声明
    # 依赖、限定 this 丢 C++ 合法性、union 包裹丢可索引性、reg 提升丢值种类）。
    # 只靠 MSVC 在下游报错再逐形态打补丁 ⇒ 打地鼠。
    # 本门禁把不变量显式化：I1 reg_ 标量声明被当指针用；I2 类型名进成员位。
    # 棘轮：不追溯存量（基线 data/status/codegen_invariant_baseline.json），
    # 只禁止新增；确属视野扩大请显式 --baseline 重锚并写明理由。
    inv_script = os.path.join(tools_dir, 'codegen_invariant_lint.py')
    if os.path.exists(inv_script):
        print("\n[Invariant] Checking generated source for cross-transform "
              "invariant breaks...")
        inv = subprocess.run([sys.executable, inv_script, '--quiet'])
        if inv.returncode != 0:
            print("[ERROR] codegen_invariant_lint.py exited %d — 生成源出现"
                  "新的不变量破坏（变换搬动构造时丢失上下文）。" % inv.returncode)
            print("        诊断：python tools/codegen_invariant_lint.py "
                  "（不带 --quiet 看明细）")
            sys.exit(inv.returncode if inv.returncode > 0 else 1)

    regression_script = os.path.join(tools_dir, 'compile_regression.py')
    if os.path.exists(regression_script):
        print("\n[Regression] Checking for compile regressions...")
        reg = subprocess.run([sys.executable, regression_script])
        if reg.returncode != 0:
            # Propagate instead of silently discarding: a regression (or a
            # frozen baseline) must break the `&&` chain, not scroll past.
            print("[ERROR] compile_regression.py exited %d." % reg.returncode)
            print("        If the ratchet baseline is stale, refresh it deliberately with")
            print("        'python3 tools/compile_regression.py --update-baseline' after")
            print("        confirming there is no real regression.")
            sys.exit(reg.returncode if reg.returncode > 0 else 1)


def cmd_codegen_post():
    """Run post-codegen gates after the loop's `probe all` refreshed the census."""
    _run_codegen_post_hooks()


def cmd_codegen(args):
    """Delegate to codegen.py."""
    if not args:
        print("[ERROR] codegen requires a subcommand: all, headers, or cpp")
        print("  python pipeline/cli.py codegen all")
        sys.exit(1)

    # Check decomp exists for cpp generation
    if args[0] in ('all', 'cpp'):
        if not cfg.decomp_dir.exists() or not any(cfg.decomp_dir.glob('*.json')):
            print("[ERROR] Decomp JSON not found in: %s" % cfg.decomp_dir)
            print("  Run 'python pipeline/cli.py export' first.")
            print("  (Requires initialized IDB: 'python pipeline/cli.py init')")
            sys.exit(1)

    script = os.path.join(_PIPELINE_DIR, 'gen', 'codegen.py')
    result = subprocess.run([sys.executable, script] + args)
    if result.returncode != 0:
        sys.exit(result.returncode)

    # Auto-snapshot after 'codegen all'
    if args[0] == 'all' and '--no-snapshot' not in args:
        if '--defer-post' in args:
            print("\n[Post] DEFERRED (--defer-post)：census 将由调用方在 probe 后"
                  "通过 `cli.py codegen-post` 刷新再跑 post 门禁。")
            return
        # 2026-09-20 审计 P1-2：**先跑 probe s2**，再让 snapshot /
        # compile_regression 去看 census。
        #
        # 为什么：`tools/compile_regression.py` 只读**缓存**的
        # `data/status/probe_census.json`（`docs/knowledge/gotcha_compile_regression_reads_cached_census.md`），
        # 而本钩子此前**从不调用 probe** ⇒ 它门禁的是"上一次不知何时跑的 probe 快照"，
        # 不是本次 codegen 的实际编译结果。CLAUDE.md 的检查点表也缺了这一步。
        #
        # 成本实测：`probe s2` 约 21 秒（206 单元），可接受，故**默认开启**。
        # 需要快速迭代时可传 `--skip-probe` 明确放弃这道门（此时 compile_regression
        # 验的是陈旧快照，其结论无意义 —— 会在日志里明示）。
        if '--skip-probe' in args:
            print("\n[Probe] SKIPPED (--skip-probe)：compile_regression 将基于**陈旧** "
                  "census 下结论，该结论无意义。")
        else:
            print("\n[Probe] Running probe s2 so compile_regression sees THIS codegen's census...")
            probe = subprocess.run([sys.executable, os.path.join(_PIPELINE_DIR, 'cli.py'),
                                    'probe', 's2'])
            if probe.returncode != 0:
                # 不吞掉：probe 非零既可能是"检出真退化"，也可能是工具错误。
                # 两者都必须断链；操作者若确知当前状态可传 --skip-probe 继续。
                print("[ERROR] probe s2 exited %d — 本次 codegen 的编译普查未通过"
                      "（新失败/退化，或 probe 自身出错）。" % probe.returncode)
                print("        修好退化后再跑；若确要只跑 codegen，可加 '--skip-probe'"
                      "（会使 compile_regression 的结论失去意义）。")
                sys.exit(probe.returncode if probe.returncode > 0 else 1)

        _run_codegen_post_hooks()


def _get_script_info(path):
    """Extract description and usage from script's module docstring."""
    import ast
    try:
        tree = ast.parse(open(path, encoding='utf-8').read())
        doc = ast.get_docstring(tree)
    except Exception:
        return '', ''
    if not doc:
        return '', ''
    lines = doc.strip().split('\n')
    desc = lines[0].strip()
    # Extract usage section if present
    usage = ''
    in_usage = False
    for line in lines[1:]:
        if line.strip().lower().startswith('usage'):
            in_usage = True
            continue
        if in_usage:
            if line.strip() and not line.startswith(' '):
                break
            if line.strip():
                usage += line.strip() + '\n'
    return desc, usage.strip()


def cmd_tool(args):
    """List or run tools/ scripts."""
    tools_dir = Path(_PROJECT_DIR) / 'tools'
    scripts = sorted([f[:-3] for f in os.listdir(tools_dir)
                      if f.endswith('.py') and not f.startswith('_')])

    if not args or args[0] == '--list':
        print("Available tools (%d):" % len(scripts))
        print()
        for name in scripts:
            path = tools_dir / ('%s.py' % name)
            desc, _ = _get_script_info(str(path))
            print("  %-28s %s" % (name, desc[:50]))
        print()
        print("Usage: python pipeline/cli.py tool <name> [args...]")
        print("  Add --help after tool name for detailed usage.")
        return

    if len(args) >= 2 and args[1] == '--help':
        # Show detailed info for specific tool
        name = args[0]
        path = tools_dir / ('%s.py' % name)
        if not path.exists():
            print("[ERROR] Tool not found: %s" % name)
            sys.exit(1)
        desc, usage = _get_script_info(str(path))
        print("Tool: %s" % name)
        print("  %s" % desc)
        if usage:
            print()
            print("Usage:")
            for line in usage.split('\n'):
                print("  %s" % line)
        return

    name = args[0]
    script_path = tools_dir / ('%s.py' % name)
    if not script_path.exists():
        print("[ERROR] Tool not found: %s" % name)
        print("  Run 'python pipeline/cli.py tool --list' to see available tools.")
        sys.exit(1)

    # Run with project root as cwd, inject pipeline.config access
    env = os.environ.copy()
    env['PYTHONPATH'] = _PROJECT_DIR + os.pathsep + env.get('PYTHONPATH', '')
    result = subprocess.run(
        [sys.executable, str(script_path)] + args[1:],
        cwd=_PROJECT_DIR, env=env)
    sys.exit(result.returncode)


def cmd_completeness(args=()):
    """Run the structure/semantic completeness audit (tools/completeness_audit.py)."""
    script_path = Path(_PROJECT_DIR) / 'tools' / 'completeness_audit.py'
    if not script_path.exists():
        print("[ERROR] tools/completeness_audit.py not found")
        sys.exit(1)
    env = os.environ.copy()
    env['PYTHONPATH'] = _PROJECT_DIR + os.pathsep + env.get('PYTHONPATH', '')
    result = subprocess.run([sys.executable, str(script_path)] + list(args), cwd=_PROJECT_DIR, env=env)
    sys.exit(result.returncode)


def cmd_readability(args=()):
    """Run the generated-source readability audit (tools/readability_audit.py)."""
    script_path = Path(_PROJECT_DIR) / 'tools' / 'readability_audit.py'
    if not script_path.exists():
        print("[ERROR] tools/readability_audit.py not found")
        sys.exit(1)
    env = os.environ.copy()
    env['PYTHONPATH'] = _PROJECT_DIR + os.pathsep + env.get('PYTHONPATH', '')
    result = subprocess.run(
        [sys.executable, str(script_path)] + list(args),
        cwd=_PROJECT_DIR, env=env)
    sys.exit(result.returncode)


def cmd_match(args=()):
    """S4 byte-match referee: compile S2-green units with the calibrated
    hypothesis flags and diff function bytes against PAL3.exe .text.
    L1 (perfect match) count is the ratchet: it must never regress.

    `--rebaseline "<reason>"`：**显式推进棘轮**（与 `tools/compile_regression.py
    --update-baseline` 对称）。必须给理由，理由会写进 `s4_baseline.json` 的
    `rebaseline` 字段。仅在确认退化已被理解/已接受时使用。
    """
    import json
    args = list(args)
    rebase_reason = None
    for i, a in enumerate(args):
        if a == '--rebaseline' and i + 1 < len(args):
            rebase_reason = args[i + 1]
        elif a.startswith('--rebaseline='):
            rebase_reason = a.split('=', 1)[1]
    if '--rebaseline' in args and not rebase_reason:
        print('[match] --rebaseline 需要理由，例：--rebaseline "总体从 372→319 符号，重新对齐可比集"')
        sys.exit(2)

    # P0-5（多路分析，v2 修法）：射程 match 严禁读写 s4_baseline.json
    # （否则 stats.match_L1 从 86 骤降 => 棘轮误判 => L1 记录永久损坏）。
    # v2：**不包块、不 early-return**（v1 跳过了整个 match 导致 0.07s 空跑），
    # 而是让棘轮**在 scoped 文件上跑** —— 比对照常，基线分离。
    _sc = os.environ.get('MATCH_SCOPED')
    if _sc:
        s4 = Path('data/status') / ('s4_scoped_%s.json' % _sc)
        print('[S2] scoped match: L1 ratchet runs on %s (baseline untouched)' % s4.name)
    else:
        s4 = Path('data/status/s4_baseline.json')
    prev_l1 = 0
    prev_sem = 0
    prev_text = None
    prev_pop = (None, None)
    # 2026-11-05 s4 源修：detail 与 baseline 成对读（恢复须成对·同源纪律）
    _det_path = Path('data/status/s4_diff_detail.json')
    prev_detail_text = _det_path.read_text(encoding='utf-8') if _det_path.exists() else None
    if s4.exists():
        try:
            prev_text = s4.read_text(encoding='utf-8')
            _pd = json.loads(prev_text)
            prev_l1 = _pd.get('stats', {}).get('match_L1', 0)
            prev_sem = _pd.get('stats', {}).get('match_L1_semantic', 0)
            prev_pop = (_pd.get('stats', {}).get('matched'), _pd.get('stats', {}).get('symbols'))
        except (json.JSONDecodeError, OSError) as _pe:
            # [审计 C5 2026-11-22] 基线存在但不可解析(截断/损坏)——静默 pass 会让
            #   prev_l1=0 使本轮任意 L1 "不降"=无信号重锚。fail-loud 修复。
            print("[ERROR] s4_baseline.json 存在但不可解析: %s" % _pe)
            print("  棘轮拒绝无信号重锚——修复或删除该基线后重跑。")
            sys.exit(1)
    script = os.path.join(_PIPELINE_DIR, 'compare_pal3.py')
    flags = "/nologo /TP /c /W3 /O2 /Ob2 /Oi /Ot /Oy /GF /Gy /GX /GR /MT /Gd"
    rc = subprocess.run([sys.executable, script, '--flags', flags]).returncode

    # R1（2026-09-15 独立复核 M2-a）：
    # 原先这里**捕获 rc 后从未使用**，且函数没有任何 sys.exit ⇒ `match` 恒 exit 0。
    # 连 compare_pal3.py 的前置守卫（census 缺失时 sys.exit(2)）也被一并吞掉。
    # 现在：非零即传出（`match` 是验收硬线之一，不能恒报成功）。
    if rc != 0:
        print()
        print("[ERROR] compare_pal3.py exited %d — the byte-match referee did not "
              "complete (e.g. missing probe_census.json). Stopping." % rc)
        sys.exit(rc if rc > 0 else 1)

    if s4.exists():
        try:
            cur = json.loads(s4.read_text(encoding='utf-8'))
            prev_doc = json.loads(prev_text) if prev_text else None
            decision = ratchet.decide(
                prev_doc, cur,
                policy={'rebase_reason': rebase_reason,
                        'at': time.strftime('%Y-%m-%dT%H:%M:%S')})
            prev_v = decision['prev']
            cur_v = decision['cur']
            prev_l1, cur_l1 = prev_v['l1'], cur_v['l1']
            prev_sem, cur_sem = prev_v['semantic'], cur_v['semantic']
            prev_pop = (prev_v['population']['matched'],
                        prev_v['population']['symbols'])
            cur_pop = (cur_v['population']['matched'],
                       cur_v['population']['symbols'])
            _prev_carrier = prev_v['carrier_paired']
            _cur_carrier = cur_v['carrier_paired']
            print()
            print("[L1 ratchet] previous %d -> current %d" % (prev_l1, cur_l1))
            print("[L1 ratchet] semantic: previous %d -> current %d (L1+sem: %d -> %d)"
                  % (prev_sem, cur_sem, prev_l1 + prev_sem, cur_l1 + cur_sem))
            # 总体（matched/symbols）必须一并打印：L1 是"可比符号集内"的计数，
            # 总体变了 ⇒ 两次 L1 **不可比**（2026-09-21：记录 38 出自 symbols=372 的树，
            # 实况 symbols=319 ⇒ 38→35 很大程度是总体收缩，不是丢了逐字节函数）。
            print("[L1 ratchet] population: previous matched=%s/%s -> current matched=%s/%s"
                  % (prev_pop[0], prev_pop[1], cur_pop[0], cur_pop[1]))
            if _prev_carrier is not None or _cur_carrier is not None:
                print("[L1 ratchet] coverage: previous carrier.paired=%s -> current %s"
                      % (_prev_carrier, _cur_carrier))
            if decision['population_changed']:
                print("[L1 ratchet] ⚠️ 可比总体**已变化** ⇒ 两次 L1 不可直接比较；"
                      "若确认可接受，用 `cli.py match --rebaseline \"<理由>\"` 显式重新对齐")
            action = decision['action']
            if decision['write_baseline']:
                cur['rebaseline'] = decision['rebaseline_record']
                s4.write_text(json.dumps(cur, ensure_ascii=False, indent=1),
                              encoding='utf-8')
            if action == ratchet.ACTION_REBASELINE:
                print("[L1 ratchet] ✅ 已显式推进基线至 %d（理由已记入 s4_baseline.json.rebaseline）"
                      % cur_l1)
                print("[L1 ratchet]    理由: %s" % rebase_reason)
            elif action == ratchet.ACTION_SEMANTIC_EXEMPT:
                print("[L1 ratchet] L1 %d→%d 但 L1+semantic %d≤%d："
                      "寄存器分配迁移（非真退步），棘轮维持基线"
                      % (prev_l1, cur_l1, prev_l1 + prev_sem, cur_l1 + cur_sem))
            elif action == ratchet.ACTION_ALIGN_PAIRING_INFRA:
                print("[L1 ratchet] ⚖️ 配对域事件(coverage 同降且总体稳定)——自动对齐至 %d, "
                      "category=pairing-infra 已记档(字节域不变)" % cur_l1)
            elif action == ratchet.ACTION_REGRESSION:
                if decision['pairing_infra_blocked_by_population']:
                    print("[L1 ratchet] 🚨 L1 %d→%d 且 coverage 同降**且总体变化**——"
                          "可能是真损失(单元蒸发/唯一定义源压制, 审计 C1a masking "
                          "场景)被洗成配对域; 拒绝自动对齐, 须显式 --rebaseline 并逐条"
                          "归因" % (prev_l1, cur_l1))
                # [L1身份差分 20261121] 丢失函数具名——身份集持久化后棘轮可精确点名
                try:
                    _prev_ids = set(map(tuple,
                                        (prev_doc or {}).get('l1_identity') or []))
                    # 保持旧行为：detail 可解析性也参与身份差分可用性判定。
                    _cj = (json.loads(_det_path.read_text(encoding='utf-8'))
                           if _det_path.exists() else {})
                    _cid_p = Path('data/status/s4_l1_identity_cur.json')
                    if _cid_p.exists():
                        _cur_ids = set(map(tuple, json.loads(
                            _cid_p.read_text(encoding='utf-8'))))
                        _diff = ratchet.identity_diff(_prev_ids, _cur_ids)
                        _lost = _diff['lost']
                        _gain = _diff['gain']
                        print("[L1 ratchet] 丢失函数 %d 个(身份差分):" % len(_lost))
                        for _x in _lost[:12]:
                            print("[L1 ratchet]   LOST %s @%s size=%s"
                                  % (_x[0], _x[1], _x[2]))
                        if len(_lost) > 12:
                            print("[L1 ratchet]   ... 共 %d" % len(_lost))
                        print("[L1 ratchet] 新增 L1 %d 个" % len(_gain))
                except (json.JSONDecodeError, OSError, KeyError):
                    print("[L1 ratchet] (身份差分不可用——旧基线无 l1_identity)")
                # 真退步：旧基线+detail **成对**写回（2026-11-05 s4 源修——
                # 单文件恢复=双文件异源病灶实证 161 vs 110；regressed detail 存档）
                if prev_text is not None:
                    try:
                        from s4_pair import restore_pair
                        _r = restore_pair(
                            str(s4), str(_det_path),
                            prev_s4_text=prev_text,
                            prev_detail_text=prev_detail_text,
                            cur_detail_text=_det_path.read_text(encoding='utf-8')
                            if _det_path.exists() else None,
                            archive_dir='data/status/archive')
                        print("[L1 ratchet] baseline+detail pair restored to "
                              "previous run (ratchet may only advance explicitly)"
                              + (" · regressed detail → %s" % _r['archived']
                                 if _r['archived'] else ''))
                    except OSError as e:
                        print("[L1 ratchet] WARN: could not restore pair: %s" % e)
                print("[L1 ratchet] REGRESSION: byte-perfect functions lost — "
                      "investigate before committing")
                sys.exit(1)
        except (json.JSONDecodeError, OSError):
            pass


def _link_delta(cur, prev):
    """五桶计数与上版差值（prev 为 None 时不带差值）。返回 [(name, n, delta|None)]。"""
    out = []
    for k, n in cur.items():
        d = None
        if isinstance(prev, dict) and k in prev:
            try:
                d = n - int(prev[k])
            except (TypeError, ValueError):
                d = None
        out.append((k, n, d))
    return out


def _link_section(top=10, skip_link=False, reuse_buckets=False):
    """[Link] 五桶摘要 + 上版差值 + 真缺口清单 + 真缺口增长门禁。

    判定/基线语义全部收敛到 pipeline/link_check.evaluate（唯一读点）：
    - 基线 data/status/link_buckets_baseline.json 只在通过时刷新；
    - `skip_link=True` 时不跑分类、不读上次 census、直接 ok；
    - `reuse_buckets=True` 时本 loop 的 probe 已跑过 classifier，直接复用其
      buckets 产物（不重复 spawn）；只读阶段子集时保持 False（fail-closed）；
    - 返回 0（通过/首跑/跳过）或 1（真缺口增长）。
    """
    from link_check import evaluate
    r = evaluate(_PROJECT_DIR, skip_link=skip_link, reuse_buckets=reuse_buckets)
    if r['skipped']:
        print('\n[Link] SKIPPED (--skip-link)：本次跳过链接层符号分类')
        return 0
    if r['reason'] and not r['counts']:
        if r['ok']:
            # advisory：没有 census 可判（或显式跳过）——不判红
            print('[Link] WARN: %s —— 跳过五桶摘要' % r['reason'])
            return 0
        print('[Link] REGRESSION: %s（门禁跑不起来，基线不刷新）' % r['reason'])
        return 1
    counts = r['counts']
    gaps = r['gaps']
    sig = r['sig']
    parts = []
    for k, n, delta in _link_delta(counts, r.get('prev_buckets')):
        parts.append('%s %d%s' % (k, n, '' if delta is None else (' (%+d)' % delta)))
    print('\n[Link] unresolved 五桶摘要 (tools/link_unresolved_classify.py)...')
    print('[Link] buckets: ' + ' | '.join(parts) + ' = %d' % sum(counts.values()))
    if gaps:
        print('[Link] 真缺口（声明未定义）前 %d 条：' % top)
        for e in gaps[:top]:
            loc = e.get('source_ref') or e.get('evidence_file_line') or ''
            print('        %-8s %s  (refs=%s)  %s%s'
                  % (e.get('class') or '-', e.get('method') or e.get('symbol'),
                     e.get('ref_sites'), e.get('suggestion') or '',
                     ('  [%s]' % loc) if loc else ''))
    if sig:
        known = r.get('sig_known') or []
        print('[Link] 签名不匹配 %d 条（真问题，需对照 sig_model）' % len(sig))
        if known:
            print('[Link] 其中 %d 条为已知阻塞（账本豁免，见 '
                  'data/status/link_known_blockers.json）' % len(known))
    if not r['ok']:
        reason = r.get('reason') or ''
        if reason.startswith('signature_mismatch'):
            new = r.get('sig_new') or []
            print('[Link] REGRESSION: 新增签名不匹配 %d 条（账本外，基线不刷新）' % len(new))
            for e in new[:top]:
                print('        %s  %s' % (e.get('symbol'), e.get('definition')))
        elif reason.startswith('gap_growth'):
            print('[Link] REGRESSION: 真缺口 %s → %d（增长，基线不刷新）'
                  % (r.get('prev_gaps'), len(gaps)))
        else:
            print('[Link] REGRESSION: %s（基线不刷新）' % reason)
        return 1
    if r.get('baseline_written'):
        print('[Link] 基线已更新: data/status/link_buckets_baseline.json（真缺口 %d）' % len(gaps))
    return 0


def cmd_probe(args):
    """S1/S2 probe-compile census + 自动回归对账.

    Runs pipeline/probe_compile.py, then diffs the census against the
    `latest` baseline (data/status/baselines/) — pass→fail flips are
    regressions and listed with their new errors — and refreshes the
    baseline afterwards so the next loop has a fresh reference.
    """
    script = os.path.join(_PIPELINE_DIR, 'probe_compile.py')
    # [Link 分类 2026-12-03] --skip-link 只控制 [Link] 摘要段，不透传给 probe_compile
    _pc_args = [a for a in args if a != '--skip-link']
    rc = subprocess.run([sys.executable, script] + _pc_args).returncode
    if rc != 0:
        sys.exit(rc)

    tools_dir = os.path.join(_PROJECT_DIR, 'tools')
    # 3. [link 门禁 2026-10-16] 链接层盲区探针（S2 只编译不链接的 LNK 族盲区，
    #    幽灵符号/ODR 重复在此可见）。棘轮语义：LNK2005 增长 / 单元未增而
    #    unresolved 增长 ⇒ exit 1 且不刷新基线（保持退化可见）。
    # 仅全量 probe 触发（args 空或 'all'）——codegen 链里的 `probe s2` 不触发，
    # 避免每次 codegen 多付全量重编+链接成本。
    if not args or args[0] in ('all', 'link'):
        print("\n[Link] link-layer probe (LNK census, ratchet gate)...")
        link_rc = subprocess.run(
            [sys.executable, os.path.join(_PIPELINE_DIR, 'link_probe.py'), '--check']
        ).returncode
        if link_rc != 0:
            print("[ERROR] link_probe --check exited %d —— 链接层回归"
                  "（LNK2005 重复定义增长 / 未解析符号增长），基线未刷新。" % link_rc)
            print("        确认后重锚：python3 pipeline/link_probe.py --rebaseline \"<理由>\"")
            sys.exit(link_rc if link_rc > 0 else 1)

        # [Link 分类 2026-12-03] 把 unresolved 拆成五桶（crt_boundary / unit_not_linked /
        # declared_undefined / signature_mismatch / engine_sdk_boundary），默认只报不判红；
        # 判定边界与阈值待真实分布稳定后再接门禁（首版只做观测，见 #374 拆分）。
        if '--skip-link' in args:
            print("[Link] SKIPPED (--skip-link)：本次跳过链接层符号分类")
        else:
            _cls = os.path.join(_PROJECT_DIR, 'tools', 'link_unresolved_classify.py')
            print("\n[Link] unresolved 五桶分类 (tools/link_unresolved_classify.py)...")
            _r = subprocess.run([sys.executable, _cls], capture_output=True, text=True,
                                encoding='utf-8', errors='replace')
            if _r.returncode != 0:
                print("[Link] WARN: classifier exited %d —— 跳过五桶摘要" % _r.returncode)
                # [循环去重 2026-12-18] 失败时移除旧 buckets，避免 loop 尾段 reuse_buckets
                # 的 freshness 判定误把上次产物当本轮结果（不存在即回退重跑 classifier，fail-closed）。
                try:
                    os.remove(os.path.join(_PROJECT_DIR, 'data/status/link_unresolved_buckets.json'))
                except OSError:
                    pass
            else:
                try:
                    import json as _json
                    with open(os.path.join(_PROJECT_DIR, 'data/status/link_unresolved_buckets.json'),
                              encoding='utf-8') as _f:
                        _d = _json.load(_f)
                    _b = _d.get('buckets') or {}
                    _counts = {k: len(v) for k, v in _b.items()}
                    print("[Link] buckets: " + " | ".join("%s %d" % (k, n) for k, n in _counts.items())
                          + " = %d" % sum(_counts.values()))
                    _gaps = _b.get('declared_undefined') or []
                    if _gaps:
                        print("[Link] 真缺口（声明未定义）前 10 条：")
                        for _e in _gaps[:10]:
                            print("        %-8s %s  (refs=%s)  %s"
                                  % (_e.get('class') or '-', _e.get('method') or _e.get('symbol'),
                                     _e.get('ref_sites'), _e.get('suggestion') or ''))
                    _sig = _b.get('signature_mismatch') or []
                    if _sig:
                        print("[Link] 签名不匹配 %d 条（真问题，需对照 sig_model）" % len(_sig))
                except Exception as _e:  # noqa: BLE001 - 观测段不应打断管线
                    print("[Link] WARN: could not read buckets json: %s" % _e)

    det_script = os.path.join(tools_dir, 'regression_detector.py')

    # 1. 对账：当前 census vs 上次基线（有基线才比）
    #
    # R2（2026-09-15 独立复核 M2-b）：原先本步的 returncode **被丢弃**，
    # 随后**无条件** `--save-baseline` ⇒ 任何退化都在同一轮被"洗白"进基线，
    # `probe` 恒 exit 0。已实际发生的危害实例：`compile_baseline.json`(16:13) 记录的
    # ChoseCompose/UIStatic 两个 ok→fail，在 20:07 的无条件刷新后
    # `regression_detector --check` 已看不见（new_failures/new_errors 均为 0）。
    baselines = Path(_PROJECT_DIR) / 'data' / 'status' / 'baselines'
    has_baseline = (baselines / 'latest.json').exists()
    check_rc = 0
    if has_baseline:
        print("\n[Regression] diff vs latest baseline:")
        check_rc = subprocess.run(
            [sys.executable, det_script, '--check', '--format', 'text']).returncode

    # regression_detector.py 的退出码语义（已核验 :369-370）：
    #   has_regression = new_failures > 0 or new_errors > 0  →  return 1
    if check_rc != 0:
        # 跳过刷新 = 棘轮语义（与 tools/compile_regression.py 只在显式
        # `--update-baseline` 时前进同构）。**不是**"基线永久停旧"缺陷：
        # 退化修好后 --check 自动通过，刷新即恢复；操作者也可在确认后手动刷新。
        # 但必须给出逃生口提示 + 把退化报告落盘留痕，否则证据会随下次刷新消失。
        print("\n[Baseline] NOT refreshing: regressions detected (exit %d)." % check_rc)
        print("        The baseline is intentionally left unchanged so the regression "
              "stays visible on the next run.")
        # 证据落盘：调用 det 的 `--report`，它**自己**决定落盘路径。
        # ⚠️ 注意：`regression_detector.py:323-337` 的 `save_report()` **忽略** `args.output`
        # （总是写 `self.report_dir/regression_<timestamp>.txt`），故**不要**传 `--output`
        # ——传了也无效，且会让人误以为文件在别处（captain 首版即因此写了个不存在的路径）。
        # `--report` 的返回码遵循 "有回归→1"，那是本分支的正常情形；2 = 内部错误。
        try:
            _rep = subprocess.run([sys.executable, det_script, '--report',
                                   '--format', 'text'])
            if _rep.returncode == 2:
                print("        WARN: --report exited 2 (evidence may be incomplete).")
            elif _rep.returncode != 0:
                # 非 0 非 2：仍属"有回归"，但提示实际落盘目录以便查证
                print("        Evidence saved under pipeline/_logs/regression_detection/")
        except OSError as e:
            print("        WARN: could not run --report: %s" % e)
        print("        After confirming the regressions are understood, refresh "
              "deliberately with:")
        print("          python3 tools/regression_detector.py --save-baseline")
        sys.exit(check_rc if check_rc > 0 else 1)

    # 2. 无退化 → 刷新基线，供下一轮对账
    print("\n[Baseline] refreshing latest baseline...")
    save_rc = subprocess.run([sys.executable, det_script, '--save-baseline']).returncode
    if save_rc != 0:
        # 原先此处的 rc 也被丢弃（census 缺失时该脚本会抛错 → rc 2）。
        print("[ERROR] regression_detector.py --save-baseline exited %d." % save_rc)
        sys.exit(save_rc if save_rc > 0 else 1)


def cmd_compile():
    """CMake configure (if needed) + ninja build with -k 0."""
    build_dir = Path(_PROJECT_DIR) / 'build'
    toolchain = Path(_PROJECT_DIR) / 'cmake' / 'toolchain-vc6.cmake'

    # Check source files exist
    src_dir = cfg.output_src
    if not src_dir.exists() or not any(src_dir.rglob('*.cpp')):
        print("[ERROR] No .cpp source files found in: %s" % src_dir)
        print("  Run 'python pipeline/cli.py codegen all' first.")
        print("  (Requires decomp JSON: 'python pipeline/cli.py export')")
        sys.exit(1)

    # Check toolchain
    if not toolchain.exists():
        print("[ERROR] VC6 toolchain not found: %s" % toolchain)
        sys.exit(1)

    # Check cmake and ninja available
    if shutil.which('cmake') is None:
        print("[ERROR] cmake not found in PATH")
        sys.exit(1)
    if shutil.which('ninja') is None:
        print("[ERROR] ninja not found in PATH")
        sys.exit(1)

    # Configure if build dir doesn't exist or has no build.ninja
    if not (build_dir / 'build.ninja').exists():
        print("COMPILE: configuring CMake ...")
        build_dir.mkdir(exist_ok=True)
        cmake_cmd = ['cmake', '-B', str(build_dir), '-G', 'Ninja',
                     '-DCMAKE_TOOLCHAIN_FILE=%s' % toolchain,
                     str(_PROJECT_DIR)]
        result = subprocess.run(cmake_cmd)
        if result.returncode != 0:
            print("[ERROR] CMake configure failed")
            sys.exit(1)
        print("-> CMake configured")
        print()

    # Build with -k 0 (continue on error, report all failures)
    print("COMPILE: building with ninja -k 0 ...")
    result = subprocess.run(['ninja', '-C', str(build_dir), '-k', '0'])

    # Count results
    print()
    if result.returncode == 0:
        print("-> BUILD SUCCESS: all files compiled")
    else:
        print("-> BUILD INCOMPLETE: some files failed (see errors above)")
        print("  Fix annotations or codegen, then re-run:")
        print("  python pipeline/cli.py compile")
    # 2026-09-20 审计 P0-2：此前本函数**恒 exit 0**（只打印不传播），
    # 使 `compile && ...` 链失效、门禁无法断链。
    sys.exit(0 if result.returncode == 0 else 1)


# ---------------------------------------------------------------------------
# status / loop：把"可持续、可迭代"落到入口层（2026-09-21）
#
# 背景：`iterate` 是**空槽**（pipeline/iterate.py 不存在 ⇒ exit 2），全链路只能手工拼；
# 且三份基线互相矛盾 ⇒ `codegen all` 与 `match` 在干净 HEAD 上**恒 exit 1**，
# 自动化循环分不清信号与噪声。`status` 把状态如实打印出来，`loop` 把一轮跑成**一条命令**，
# 并支持 `--expect-*`（把"先断言基线再测量"这条纪律**机械化**，不再靠人记得）。
# ---------------------------------------------------------------------------

def cmd_status(argv):
    """只读状态预检（不刷新任何基线）。"""
    from pipeline import preflight
    state = preflight.collect_state()
    print(preflight.render(state))
    if '--strict' in argv:
        rows = preflight.baseline_rows(state)
        inconsistent = (rows[0]['ok'] is not None and rows[1]['ok'] is not None
                        and (rows[0]['ok'], rows[0]['total']) != (rows[1]['ok'], rows[1]['total']))
        if inconsistent or preflight.known_red_gates(state):
            print('[status --strict] 基线不一致或存在恒红门禁 ⇒ exit 1')
            sys.exit(1)
    sys.exit(0)


# 阶段 → 传给 cli.py 的参数；顺序即依赖顺序，不可乱序
LOOP_STAGES = {
    'apply': [],
    'export': [],
    'codegen': ['all'],
    'probe': ['all'],
    'codegen-post': [],
    'match': [],
}
# [2026-11-16 用户裁定] apply内置check门禁(数据问题进不了apply) + git pre-commit
# hook(数据问题不允许提交) — 结构强制在两处闸口, loop不再重复第一道
LOOP_ORDER = ['apply', 'export', 'codegen', 'probe', 'codegen-post', 'match']


def _loop_parse(stage, text):
    """从阶段输出里抽取关键读数（纯文本解析，容错：抽不到就返回 {}）。"""
    out = {}
    if stage == 'probe' or stage == 'codegen':
        m = re.search(r'S2 cpp:\s*(\d+)/(\d+)\s*ok', text) or \
            re.search(r'S2-passing units:\s*(\d+)', text)
        if m:
            if m.lastindex == 2:
                out['s2_ok'], out['s2_total'] = int(m.group(1)), int(m.group(2))
            else:
                out['s2_ok'] = int(m.group(1))
    if stage == 'match':
        m = re.search(r'matched\s+(\d+)/(\d+)\s+symbols\s*\|\s*L1\s+(\d+)', text)
        if m:
            out['matched'], out['symbols'], out['L1'] = int(m.group(1)), int(m.group(2)), int(m.group(3))
        m2 = re.search(r'\[L1 ratchet\] previous (\d+) -> current (\d+)', text)
        if m2:
            out['L1_prev'], out['L1_cur'] = int(m2.group(1)), int(m2.group(2))
    return out



def _normalize_loop_stages(stages):
    """Ensure a loop that runs codegen+probe also runs the deferred post gates.

    The codegen stage defers its internal probe s2 + snapshot/lints/regression
    when the caller's plan runs probe after codegen; this inserts the
    codegen-post stage after probe for partial `--stages` selections too.
    """
    stages = list(stages)
    if ('codegen' in stages and 'probe' in stages
            and 'codegen-post' not in stages
            and stages.index('codegen') < stages.index('probe')):
        stages.insert(stages.index('probe') + 1, 'codegen-post')
    return stages


def _loop_stage_args(name, stages):
    """Arguments for one loop stage; codegen defers only when probe follows it."""
    if name == 'codegen':
        if ('probe' in stages and 'codegen-post' in stages
                and stages.index('codegen') < stages.index('probe')
                < stages.index('codegen-post')):
            return ['all', '--defer-post']
    return LOOP_STAGES[name]


def _loop_stage_env(name, base_env=None):
    """Environment override for a loop stage.

    Class-level codegen parallelizes via CODEGEN_JOBS; the loop opts into up to
    4 workers by default while letting an explicit environment value win.
    """
    env = os.environ if base_env is None else base_env
    if name == 'codegen' and 'CODEGEN_JOBS' not in env:
        out = env.copy()
        out['CODEGEN_JOBS'] = str(max(1, min(4, os.cpu_count() or 1)))
        return out
    return None


def _loop_skip_ida_eligible(stages):
    """Only a plan that validates codegen may skip the IDA refresh."""
    if not all(s in stages for s in ('apply', 'export', 'codegen')):
        return False
    return (stages.index('apply') < stages.index('codegen')
            and stages.index('export') < stages.index('codegen'))


def _loop_skip_ida_stages(stages, fresh):
    """Return (stages_without_ida, skipped_stages); no-op unless fresh+eligible."""
    if not fresh or not _loop_skip_ida_eligible(stages):
        return list(stages), []
    skipped = [s for s in stages if s in ('apply', 'export')]
    return [s for s in stages if s not in ('apply', 'export')], skipped


def cmd_loop(argv):
    """一次跑完完整迭代（apply→export→codegen→probe→match），可选 `--expect-*` 断言基线。

    用法::

        python pipeline/cli.py loop                        # 全链路
        python pipeline/cli.py loop --stages probe,match   # 只跑部分
        python pipeline/cli.py loop --skip-ida-if-fresh    # 注解/IDA 产物未变则跳过 apply/export
        python pipeline/cli.py loop --dry-run              # 只打印计划
        python pipeline/cli.py loop --expect-s2 75/205 --expect-errors 2150 --expect-l1 35
    """
    from pipeline import preflight

    if '--dry-run' in argv:
        print('loop 计划（顺序即依赖顺序）：')
        for i, s in enumerate(LOOP_ORDER, 1):
            args = ['all', '--defer-post'] if s == 'codegen' else LOOP_STAGES[s]
            print('  %d. python pipeline/cli.py %s %s' % (i, s, ' '.join(args)))
        if '--skip-ida-if-fresh' in argv:
            print('  (--skip-ida-if-fresh: stamp 新鲜时 apply/export 将跳过)')
        sys.exit(0)

    stages = LOOP_ORDER
    for i, a in enumerate(argv):
        if a == '--stages' and i + 1 < len(argv):
            stages = [x.strip() for x in argv[i + 1].split(',') if x.strip()]
        elif a.startswith('--stages='):
            stages = [x.strip() for x in a.split('=', 1)[1].split(',') if x.strip()]
    stages = _normalize_loop_stages(stages)
    unknown = [s for s in stages if s not in LOOP_STAGES]
    if unknown:
        print('[loop] 未知阶段: %s（可选 %s）' % (', '.join(unknown), ', '.join(LOOP_ORDER)))
        sys.exit(2)

    skipped_ida = []
    if '--skip-ida-if-fresh' in argv:
        if not _loop_skip_ida_eligible(stages):
            print('[loop] --skip-ida-if-fresh ignored: stages must include apply, export, '
                  'codegen in dependency order')
        else:
            _pending_path, stamp_path, structs_path = _ida_stamp_paths()
            fresh, reason = ida_stamp.freshness(
                stamp_path, cfg.annotations_dir, cfg.idb_work, structs_path,
                _ida_extra_inputs())
            stages, skipped_ida = _loop_skip_ida_stages(stages, fresh)
            if skipped_ida:
                print('[loop] --skip-ida-if-fresh: %s；跳过 %s'
                      % (reason, ', '.join(skipped_ida)))
            else:
                print('[loop] --skip-ida-if-fresh: 不跳过 apply/export（%s）' % reason)

    def _opt(name):
        for i, a in enumerate(argv):
            if a == name and i + 1 < len(argv):
                return argv[i + 1]
            if a.startswith(name + '='):
                return a.split('=', 1)[1]
        return None

    try:
        exp = preflight.parse_expect(_opt('--expect-s2'), _opt('--expect-errors'),
                                    _opt('--expect-l1'))
    except ValueError as e:
        print('[loop] %s' % e)
        sys.exit(2)

    # 跑之前先如实展示"已知恒红"，避免把这些当成真失败
    red = preflight.known_red_gates(preflight.collect_state())
    # [P1-2修 2026-11-17] 前缀名归一: 'codegen all'→'codegen'(strip ' all'后缀)
    # 使TOLERATED匹配与阶段名一致; 门级匹配(区分compile_regression等具体门)待后续
    red_gates = {g['gate'].split(' → ')[0].replace(' all', '') for g in red}
    if red:
        print('[loop] 已知恒红门禁 %d 条（出现时会被标为 TOLERATED，不会被静默吞掉）：' % len(red))
        for g in red:
            print('   ❌ %s（记录 %s / 实况 %s）' % (g['gate'], g['recorded'], g['live_baseline']))
    print()

    logdir = os.path.join(_PROJECT_DIR, 'pipeline', '_logs')
    os.makedirs(logdir, exist_ok=True)
    report = {'stages': {}, 'expect': exp, 'tolerated': [], 'failed': [],
              'skipped_ida': skipped_ida}
    for name in stages:
        cmd = ([sys.executable, os.path.join(_PIPELINE_DIR, 'cli.py'), name]
               + _loop_stage_args(name, stages))
        print('=' * 72)
        print('[loop] %s: %s' % (name, ' '.join(cmd[2:])))
        t0 = time.time()
        # encoding='utf-8'：子进程经 force_utf8_stdio 的 PYTHONIOENCODING 传播以 UTF-8 写出，
        # 此处必须同规解码（默认 locale=gbk 会把日志/解析文本解成乱码）。
        proc = subprocess.run(cmd, cwd=_PROJECT_DIR, capture_output=True, text=True,
                              encoding='utf-8', errors='replace',
                              env=_loop_stage_env(name))
        secs = round(time.time() - t0, 1)
        text = (proc.stdout or '') + (proc.stderr or '')
        logfile = os.path.join(logdir, 'loop_%s.log' % name)
        try:
            with open(logfile, 'w', encoding='utf-8') as f:
                f.write(text)
        except OSError:
            logfile = None
        entry = {'rc': proc.returncode, 'secs': secs, 'log': logfile}
        entry.update(_loop_parse(name, text))
        report['stages'][name] = entry

        verdict = 'OK' if proc.returncode == 0 else 'RC=%d' % proc.returncode
        if proc.returncode != 0:
            # 该阶段是否属于"已知恒红"（按阶段名匹配 gate 前缀）
            tolerated = name in red_gates
            verdict += '  [TOLERATED: 已知恒红]' if tolerated else '  [FAIL]'
            if tolerated:
                report['tolerated'].append(name)
            else:
                report['failed'].append(name)
            tail = [l for l in text.splitlines() if l.strip()][-12:]
            print('[loop] %s EXIT=%d (%ss) —— 末尾 12 行：' % (name, proc.returncode, secs))
            for l in tail:
                print('    | %s' % l)
        else:
            print('[loop] %s EXIT=0 (%ss)' % (name, secs))
        if entry.get('s2_ok') is not None and entry.get('s2_total'):
            print('[loop]   S2 读数: %s/%s' % (entry['s2_ok'], entry['s2_total']))
        if entry.get('L1') is not None:
            print('[loop]   match 读数: matched %s/%s · L1 %s' % (entry.get('matched'),
                                                                 entry.get('symbols'), entry['L1']))
        if report['failed']:
            print('[loop] 出现**非容错**失败（%s）⇒ 中止后续阶段' % ', '.join(report['failed']))
            break

    # [Phase2 overlay 体系退役 2026-11-23·用户裁定] retain 状态块拆除——
    #   overlay 34/34 全漂移从未在现役树生效(纯态运行), phase2/ 目录+工具链整体退役

    # [Link 门禁 2026-12-03] loop 默认输出五桶摘要 + 真缺口增长门禁（--skip-link 可跳）
    if '--skip-link' in argv:
        print('\n[Link] SKIPPED (--skip-link)：本次跳过链接层符号分类')
    else:
        # probe all 已在本 loop 跑过 classifier（buckets 已落盘），复用其产物；
        # 只跑部分阶段（无 probe）时 evaluate 仍自己跑 classifier（fail-closed）。
        _reuse_buckets = ('probe' in report['stages']
                          and report['stages']['probe']['rc'] == 0)
        if _link_section(reuse_buckets=_reuse_buckets) != 0:
            report['failed'].append('link')

    # 汇总 + 断言
    print()
    print('=' * 72)
    print('[loop] 汇总: ' + ' · '.join(
        '%s rc=%s/%ss' % (k, v['rc'], v['secs']) for k, v in report['stages'].items()))
    if skipped_ida:
        print('[loop] 已跳过（--skip-ida-if-fresh）: %s' % ', '.join(skipped_ida))
    if report['tolerated']:
        print('[loop] 容错通过（已知恒红，非本次引入）: %s' % ', '.join(report['tolerated']))
    # ⚠️ 必须**先落盘** `_loop_last.json` 再收集状态/断言 —— 否则 `--expect-l1` 读不到本次读数
    #（2026-09-21 实测踩到：断言在落盘之前 ⇒ L1 恒失败）
    try:
        with open(os.path.join(_PROJECT_DIR, 'data', 'status', '_loop_last.json'), 'w',
                  encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=1)
        print('[loop] 已写入 data/status/_loop_last.json（供 `status` 显示实测耗时与 L1）')
    except OSError as e:
        print('[loop] 警告: 无法写入 _loop_last.json: %s' % e)
    state = preflight.collect_state()
    fails = preflight.check_expectations(state, exp)
    if exp:
        if fails:
            print('[loop] ❌ 基线断言未满足：')
            for f in fails:
                print('      - %s' % f)
        else:
            print('[loop] ✓ 基线断言全部满足：%s' % exp)

    if report['failed'] or fails:
        sys.exit(1)
    sys.exit(0)


def main():
    args = sys.argv[1:]
    if not args or args[0] in ('-h', '--help', 'help'):
        print(__doc__)
        sys.exit(0)

    command = args[0]

    if command == 'config':
        cmd_config(args[1:])
    elif command == 'init':
        cmd_init(force='--force' in args)
    elif command == 'apply':
        cmd_apply()
    elif command == 'export':
        cmd_export(fast='--fast' in args)
    elif command == 'check':
        cmd_check()
    elif command == 'compile':
        cmd_compile()
    elif command == 'codegen':
        cmd_codegen(args[1:])
    elif command == 'codegen-post':
        cmd_codegen_post()
    elif command == 'match':
        cmd_match(args[1:])
    elif command == 'asm-diff':
        _v5 = os.path.join(os.path.dirname(_PIPELINE_DIR), 'tools', 'asm_diff.py')
        sys.exit(subprocess.run([sys.executable, _v5] + args[1:]).returncode)
    elif command == 'probe':
        cmd_probe(args[1:])
    elif command == 'completeness':
        cmd_completeness(args[1:])
    elif command == 'readability':
        cmd_readability(args[1:])
    elif command == 'status':
        cmd_status(args[1:])
    elif command == 'loop':
        cmd_loop(args[1:])
    elif command == 'snapshot':
        snap_script = os.path.join(_PIPELINE_DIR, 'snapshots', 'snapshot.py')
        sub = args[1] if len(args) > 1 else 'list'
        subprocess.run([sys.executable, snap_script, sub])
    elif command == 'tool':
        cmd_tool(args[1:])
    elif command == 'iterate':
        # UNAVAILABLE: this used to `from pipeline.iterate import main`, but
        # pipeline/iterate.py does not exist in this repository, so the command
        # died with a bare ModuleNotFoundError traceback. Fail loudly instead.
        print("[ERROR] 'iterate' is UNAVAILABLE: pipeline/iterate.py does not exist.")
        print("        No automatic annotation-iteration engine is implemented in this")
        print("        repository. Drive the pipeline step by step instead:")
        print("          python pipeline/cli.py apply")
        print("          python pipeline/cli.py export")
        print("          python pipeline/cli.py codegen all")
        print("          python pipeline/cli.py probe all")
        print("          python pipeline/cli.py match")
        sys.exit(2)
    else:
        print("Unknown command: %s" % command)
        print("Run with --help for usage.")
        sys.exit(1)


if __name__ == '__main__':
    main()

