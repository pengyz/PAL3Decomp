# #772 probe/match 留 obj + build manifest：partial 的 comp_hex 可复算

日期：2026-12-15
任务：`#769 #772`（writeScopes：`pipeline/probe_compile.py`、`pipeline/compare_pal3.py`、`pipeline/cli.py`、`pipeline/gen/tests/`、本文件）

## 1. 目标与判据

- `data/status/s4_diff_detail.json` 的 2701 条 partial 行带 `comp_hex`，但 `probe_compile` 结束后 obj 被删、match 的 obj 在 `/tmp` 也会丢，**无法事后复算**。
- 卡面判据：默认保留 obj 并写 `manifest.json`；`s4_diff_detail` 能反查当次 obj；`PAL3_KEEP_OBJS=0` 回退；OFF 与 HEAD 等价；ON 抽 5 条 partial 用 manifest 复算 `comp_hex` 命中 **5/5**；单测覆盖 manifest 校验两类错误。

## 2. 实现

### 2.1 `pipeline/probe_compile.py`

- 主流程末尾（`shutil.rmtree(OBJ_DIR)` 之前）调用 `keep_build(report, generated_at)`：
  - `PAL3_KEEP_OBJS=0` 直接返回（不拷贝、不写 manifest，HEAD 等价）；
  - 拷贝 `OBJ_DIR/*.obj` 到 `data/status/match_objs/<build_id>/`；
  - `build_id = sha256(generated_at|tree_sha256|idb_sha256)[:16]`；
  - `manifest.json` 字段：`build_id/generated_at/git_head/tree_sha256/idb_sha256/flags/obj_dir/units[unit,obj,obj_sha256,obj_mtime,comp_hex_sha256]`；
  - `index.json` 保留最近 5 次（LRU by 插入序），更早目录删除；
  - 体积阈值 `PAL3_KEEP_OBJS_MAX_GB`（默认 1.5G）：超阈值时只保留 `PAL3_KEEP_OBJS_ONLY`（逗号分隔 obj 名）指定的文件。
- `--check-manifest <path>`：校验 obj 存在 + sha256，失败 exit 1。

### 2.2 `pipeline/compare_pal3.py`

- match 用 hypothesis flags 编译（`/O2 /Ob2 /Oi /Ot /Oy /GF /Gy /GX /GR /MT /Gd`）后调用
  `pc.keep_build_for_units(passing, flags)`：保留 `s4_*.obj` 并写同结构 manifest（flags 记录实际编译参数）。
- `s4_diff_detail.json`：
  - 头部：`build_id`、`manifest_path`、`obj_dir`；
  - 每行：`obj_sha256`、`comp_hex_sha256`；
  - `PAL3_KEEP_OBJS=0` 时不附 manifest 字段（与 HEAD 等价）。

> 注：`probe s2` 的 obj 用 probe 默认 flags（`/nologo /TP /c /W3`），其字节与 match 的 hypothesis flags 不同；
> 复算 `comp_hex` 必须用 **match 那次的 `s4_*.obj`**（manifest `flags` 可核对）。probe 的留存用于其它离线分析。

## 3. 复算命令与实测

```bash
# 1) 正常跑 probe + match（默认保留 obj）
python3 pipeline/cli.py probe s2
python3 pipeline/cli.py match

# 2) 用 manifest 复算任意 partial 行（抽 5 条，随机种子固定）
python3 pipeline/probe_compile.py --verify-detail 5
```

实测（ON，2026-12-15 04:4x）：

```
  HIT  pal3/src/Combat/CCBUI.cpp ?ShowDialogWindow@CCBUI@@QAEXXZ
  HIT  pal3/src/Misc/ScreenEffectRingNode.cpp ?UpdateAnimation@ScreenEffectRingNod
  HIT  pal3/src/Script/PalScript.cpp ?Op_TeamOpen@PalScript@@QAEXXZ
  HIT  pal3/src/Role/ObjectCamera.cpp ?SetCameraRotate@ObjectCamera@@QAEXM
  HIT  pal3/src/UI/UIListBox.cpp ?ClearAll@UIListBox@@QAEHXZ
[#772] 抽 5 条复算命中 5/5
```

manifest 校验：

```
python3 pipeline/probe_compile.py --check-manifest data/status/match_objs/<build_id>/manifest.json
manifest ...: OK
```

## 4. 两态与体积

| 态 | S2 | matched | partial | L1 | s4_diff_detail 头 |
|---|---|---|---|---|---|
| OFF（`PAL3_KEEP_OBJS=0`） | 231/231 | 3489/3861 | 2701 | 554 | 无 `build_id/manifest_path/obj_dir`，行无 `obj_sha256/comp_hex_sha256` |
| ON（默认） | 231/231 | 3489/3861 | 2701 | 554 | 有上述字段 |

- OFF 行在去掉 `obj_sha256/comp_hex_sha256` 后与 ON 逐字段相等（本次实测 `strip(a)==strip(b)` True）。
- 体积：单次 8.6MB（远低于 1.5GB 阈值）；LRU 保留 5 次，磁盘上限约 50MB 量级。

## 5. 单测

`pipeline/gen/tests/test_obj_manifest.py`（4 passed）：

1. manifest 校验 OK；
2. obj 缺失报 `obj 缺失`；
3. sha 不符报 `obj sha 不符`；
4. `_update_index` 保留最近 5 个 build、latest 指向最后一个。

## 6. 回退与注意事项

- 回退：`PAL3_KEEP_OBJS=0`（probe/match 均不写 `data/status/match_objs/`）。
- 清理：`data/status/match_objs/` 可整体删除，不影响管线；`index.json` 会在下次 ON 运行重建。
- 已知边界：`comp_hex` 截断 256B，`comp_hex_sha256` 为截断后字节的 sha256；大于 256B 的函数按前 256B 复算一致。
- 并发：manifest 写入在 match 结束按顺序执行，`index.json` 是最后写者赢；与其它管线任务并发时，以 `build_id` 目录内 manifest 为准。
