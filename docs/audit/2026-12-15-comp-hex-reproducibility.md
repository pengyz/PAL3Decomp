# `s4_diff_detail.comp_hex` 可复算性：生产链追溯与 obj 留存设计

> 任务：#768（从 #765/#766 暴露的 “comp_hex 不可复算” 继续追根因）。
> 只读：本文只做追溯与设计，不改代码、不跑 codegen、不改注解。
> 结论先行：**comp_hex 不是天然不可复算，而是被 `/tmp` 临时目录 + `probe_compile` 的无条件清理毁掉了上下文**；当前 `/tmp/pal3_probe` 里恰好留下 214 个 obj，抽样 200/200 能复算，但下一次 `probe` 会删掉它们。仓库 `build/` 的 CMake 全量产物是另一批（抽样 63 个存在 obj，`comp_hex` 命中 **0/63**），不能当复算源。

## 0 生产链与清理点

### 0.1 `match` 的字节从哪里来

- `pipeline/cli.py:755`：`match` 调用 `pipeline/compare_pal3.py`。
- `pipeline/compare_pal3.py:538`：`os.makedirs(pc.OBJ_DIR, exist_ok=True)`，进入编译。
- `pipeline/compare_pal3.py:563`：每个 unit 编译到
  `os.path.join(pc.OBJ_DIR, 's4_%s.obj' % md5(unit)[:8])`。
- `pipeline/compare_pal3.py:805`：partial 行把 **`obj` 路径**写进 `s4_diff_detail`。
- `pipeline/compare_pal3.py:812`：`comp_hex = compiled[:256].hex()`，即 obj `.text` 的前 256B。
- `pipeline/compare_pal3.py:1040`：`s4_diff_detail.json` 头部只写
  `generated_by` / `flags` / `l1` / `partial`，**没有 build_id、IDB sha、tree sha、obj_sha**。

### 0.2 `OBJ_DIR` 在哪、谁清理

- `pipeline/probe_compile.py:40`：
  `OBJ_DIR = os.path.join(os.environ.get('TEMP','/tmp') if NATIVE_WIN else '/tmp', 'pal3_probe')`
  ⇒ **Linux 固定 `/tmp/pal3_probe`**。
- `pipeline/probe_compile.py:115`：probe 单 unit 输出到
  `OBJ_DIR/<tag>_<md5(unit)[:10]>.obj`。
- `pipeline/probe_compile.py:282`：`probe_compile.main()` 末尾
  `shutil.rmtree(OBJ_DIR, ignore_errors=True)`
  ⇒ **任何一次 `probe` 结束都会删除整个 obj 目录**，包括 `match` 留下的 obj。
- `pipeline/compare_pal3.py` 自身**没有**删除 `OBJ_DIR`；`match` 退出后 obj 本来还在。
  但下一次 `probe all/s2`、或别的成员跑 probe，就会把它们清掉；`/tmp` 还会被系统清理。

### 0.3 根因组合（不是单选）

1. **临时目录**：`OBJ_DIR=/tmp/pal3_probe`，不在仓库、不受版本管理；
2. **probe 清理**：`probe_compile.py:282` 无条件 `rmtree`，且 `match` 与 `probe` 共用同一个 `OBJ_DIR`；
3. **元数据缺失**：`s4_diff_detail` 只有 `obj` 路径和 `comp_hex`，没有 `obj_sha256`、`build_id`、`IDB sha`，无法判断“这份 comp_hex 属于哪次构建”；
4. **重编覆盖**：同一路径的 `s4_<hash>.obj` 会被下一次 `match` 覆盖，旧 comp_hex 与旧 obj 失去一一对应。

## 1 复算失败/成功的实证（抽样 ≥200）

时间：2026-12-15T00:52:41（`s4_diff_detail.json` mtime）；对象目录：`/tmp/pal3_probe`（mtime 00:52:40）。

| 指标 | 值 |
|---|---:|
| `s4_diff_detail` partial 行 | 2697 |
| `/tmp/pal3_probe` `.obj` 数 | 214 |
| obj 总大小 | 3,029,090 B（约 2.9 MiB） |
| 抽样 200 行：`obj` 存在且首 256B == `comp_hex` | **200 / 200** |
| 抽样 200 行：路径不存在或字节不符 | 0 |
| `build/pal3/CMakeFiles/PAL3.dir/src/*.obj`（CMake 全量构建） | 255 个 obj |
| 同一 200 行映射到 `build/`：存在 obj | 63 / 200（137 无对应 CMake obj） |
| 同一 63 行：`build/` obj 首 256B == `comp_hex` | **0 / 63** |

⇒ **当前这一批**在 `/tmp/pal3_probe` 是可复算的（因为 `s4` 与 `/tmp/pal3_probe` 正好同一批）；
但换成仓库 `build/` 的 CMake 产物是 **0/63**：CMake 全量构建的 flags/单元/目标名与 `match` 的 probe 编译不是同一批，不能作为 `comp_hex` 的复算来源。
而 `/tmp` 本身又是“碰巧还在”：下一次 `probe` 的 `rmtree` 就会让同一份 `s4_diff_detail` 变成 0/200。

> 复算脚本（只读）：按 `s4_diff_detail` 每行 `obj` 打开 COFF，取 `.text` 前 256B 与 `comp_hex` 比。
> `s4_diff_detail` 没有 `generated_at` 字段；mtime 只能作为弱证据，不能替代 manifest。

## 2 留存设计（不改代码）

### 2.1 目录与 manifest

建议 `match` 使用**仓库内持久目录**，与 probe 临时目录分离：

```
data/status/match_objs/<build_id>/
  manifest.json
  s4_<unit_hash>.obj
```

`build_id` 建议：
`sha256(sorted(unit → obj_sha256))[:16]`，或
`sha256(HEAD_tree + IDB_sha + flags + generated_at)[:16]`。

`manifest.json` 至少：

```json
{
  "build_id": "…",
  "generated_at": "2026-12-15T00:52:41+08:00",
  "git_head": "…",
  "tree_sha256": "…",
  "idb_sha256": "…",
  "flags": ["/nologo", "/TP", "…"],
  "obj_dir": "data/status/match_objs/<build_id>",
  "units": [
    {"unit": "pal3/src/Misc/UIWnd.cpp",
     "obj": "s4_00c7f0ad.obj",
     "obj_sha256": "…",
     "obj_mtime": "…",
     "comp_hex_sha256": "…"}
  ]
}
```

### 2.2 `comp_hex` 与 obj 的对应

- `s4_diff_detail` 头部增加 `build_id`、`manifest_path`、`obj_dir`；
- 每个 partial 行增加 `obj_sha256`、`comp_hex_sha256`（以及现有 `obj` 相对路径）；
- 读取 `comp_hex` 时先按 `obj_sha256` 校验，再取 obj `.text` 前 256B；不需要重新编译。

### 2.3 清理策略

- **probe 只清自己的 `/tmp/pal3_probe`**，不再清 `data/status/match_objs/<build_id>`；
- `match` 每次新建 `build_id` 目录，不覆盖旧目录；
- 保留最近 N 次 `match`（N=5 即可，约 5×3MB），按 manifest 的 `generated_at` 做 LRU；
- 任何 GC 必须先写“归档/删除”日志，不能静默 `rmtree`。

### 2.4 体积估算

实测 214 个 obj 共 **2.9 MiB**，平均约 13.5 KiB/obj。
按 231 单元估算 **≈3.0–3.5 MiB/build**；manifest 小于 1 MiB。
保留 5 个 build ≈15–20 MiB，完全可接受；不需要存 `.cpp`/`.exe`。

## 3 落地顺序（另卡实现，本卡不改）

1. `probe_compile.OBJ_DIR` 与 `match` 缓存分离（先只加环境变量 `PAL3_MATCH_OBJ_DIR`，默认仓库内）；
2. `compare_pal3` 在 `main()` 入口创建 `build_id` 目录，编译时输出到该目录；
3. 写 manifest + `comp_hex_sha256`；`s4_diff_detail` 头部/行增加字段；
4. 在 `probe_compile.main()` 的 `rmtree` 前加“只清 probe 目录”的断言；
5. 加一个只读校验命令：`python tools/verify_comp_hex.py --detail data/status/s4_diff_detail.json`，抽样/全量报命中率。

## 4 复现本次证据

```bash
stat -c '%y %n' data/status/s4_diff_detail.json /tmp/pal3_probe
python3 - <<'PY'
import json, os, sys
sys.path.insert(0, 'tools')
import gbengine_compare as gc

d = json.load(open('data/status/s4_diff_detail.json'))
rows = [r for v in d['units'].values() for r in v]
hit = miss = nofile = 0
for r in rows[:200]:
    p = r.get('obj')
    if not p or not os.path.exists(p):
        nofile += 1
        continue
    funcs = gc.parse_coff_obj(p)
    f = funcs.get(r['symbol'])
    ch = bytes.fromhex(r['comp_hex'])
    if f is not None and f['bytes'][:len(ch)] == ch:
        hit += 1
    else:
        miss += 1
print({'rows': len(rows), 'sample': min(200, len(rows)),
       'hit': hit, 'miss': miss, 'nofile': nofile})
PY
```

（正文的 200/200 是该脚本在 2026-12-15T00:52:41 的 `s4_diff_detail` + `/tmp/pal3_probe` 上跑出的；`comp_hex` 是 `compiled[:256].hex()`，用 obj 同函数 `bytes` 前 `len(comp_hex)` 比较。）
