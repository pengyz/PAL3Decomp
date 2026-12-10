# 函数体内 static 发射（#661）

## 1. 注解语法

新增字段 `function_statics`，显式声明「函数内 static」：

```json
"function_statics": [
  {"name": "g_fSceneRoleTransitionProgress", "type": "float", "init": "0.0f"}
]
```

- 成员函数：`data/annotations/structs/<Cls>.json` → `methods[<地址>].function_statics`
- 自由函数：`data/annotations/functions.json` → `[<地址>].function_statics`
- `init` 可省略（省略即 `static T name;`）；数组类型 `T[N]` 渲染为 `static T name[N]`。
- 环境开关：`PAL3_DISABLE_FN_STATICS=1` 关闭注入（默认开）。

## 2. 消费点

`pipeline/gen/stages/emit_cpp.py`：

- `_function_statics_for()`：经 `annotation_view` 单读点读注解（成员 `load_struct`、自由函数 `load_annotation_json('functions.json')`），数据损坏返回空表；
- `_function_static_decls()`：渲染声明行（跳过缺 name/type 的坏条目）；
- `_inject_function_statics()`：在函数体首行（`^...{$`）后插入声明；
- 调用点：`generate_class_cpp`（成员，`#661` 注入）与 `generate_free_funcs_cpp`（自由函数，`#661` 注入）。

单测：`tests/test_function_static_emit.py`（6 passed：成员/自由函数注入、无 init、无注解不变、env 关闭、坏条目跳过）。

## 3. 三条判据的执行

1. **多函数引用**：本批 6 条各只被 `asm/pal3/decomp/RenderTarget2_SceneRoleCallbackint_004c0c10.json` 一个文件引用（逐名 `grep -l` 计数=1），可直接放宿主函数内；#657 清单中 9 条多文件者不在此批。
2. **初值**：`g_fSceneRoleTransitionProgress` 等 6 个 VA（`0x00de8df8`–`0x00de8e18`）均**不在 PE 文件镜像内**（原文件仅 2,170,880 字节，按节表映射无 raw 数据）⇒ 属未初始化段 `.bss`，加载即零；故 `init` 统一 `0.0f`，与二进制零初始化一致。
3. **地址**：6 个 VA 均在 `.data` 虚段（0x00DE8xxx），且 `asm/pal3/ida_structs.json` 无任何结构体实例覆盖这些地址（逐址查 `members` 未见包含该范围的类）。

## 4. 落地结果

宿主：`RenderTarget2::SceneRoleCallback`（`0x004c0c10`，`data/annotations/structs/RenderTarget2.json`）。

- 已删除 `data/annotations/globals.json` 对应 6 条：`0x00de8df8/0x00de8dfc/0x00de8e00/0x00de8e08/0x00de8e10/0x00de8e18`（2409→2403）。
- 生成产物：`pal3/src/Render/RenderTarget2.cpp:575-580` 六条 `static float … = 0.0f;`，原全局名引用全部解析为同函数局部 static。
- 分账户/证据：`data/status/function_static_landing.json`。

## 5. 门禁（2026-12-11 01:26）

| 项 | 值 | 来源 |
|---|---|---|
| `probe` S2 | `231/231 ok, own-fail 0, imported-only 0` | `/tmp/cg661b.log:335`，census `2026-12-11T01:26:22` |
| `check` | `0 new errors, 8 warnings — PASS` | `/tmp/check661.log:87` |
| `match` L1 | `535`（previous 535 → current 535） | `/tmp/match661.log` `[L1 ratchet]` |
| `git` | 见 commit | — |

## 6. 未落地 + 原因

| 条 | 原因 |
|---|---|
| `g_CCBStageState`（0x017aa870）/ `g_nCBStageFlags`（0x017aa880），宿主 `CCBStage::ResetAll` | 这两个 VA 仍被 **forced 合成**通道占用：`pal3/src/globals.h:1473` 有 `extern int dword_17AA880[8]`，且函数体内已存在 `static int dword_17AA880;` 等旧形态 ⇒ 新局部 static 与旧声明冲突 `C2040`（`/tmp/cg661b.log` 第一版本实测）。需先让 forced 合成按注解抑制旧名（`emit_headers._forced_global_entries` 与函数内旧 static 声明一并处理），属另一卡。已回退该两条的标注与 globals 删除（globals 恢复 2409→2403 后仅余本批 6 条）。 |
| 其余 44 条 #657 清单 | 未在本卡试标：9 条多文件引用（需 extern/文件级 static 方案）、其余多为 `.data` 非零初值或地址被跨函数取用，按下方白名单不在本批。 |

**白名单（不函数内 static 化）**

1. 跨 TU/多函数引用（需 extern 声明或文件级 static）；
2. 地址被取走存入表/传出本函数且生命周期越界；
3. 初值不可静态初始化（运行期计算）；
4. 同一 VA 仍被 forced 合成/旧局部 static 声明占用（先清旧通道）。

## 7. 复跑

```bash
python3 tools/run_apply_export_idalib.py            # 注解变更后必须先 apply→export
python3 pipeline/cli.py codegen all                 # 内 probe
python3 pipeline/cli.py check --no-write
python3 pipeline/cli.py match
python3 -m pytest tests/test_function_static_emit.py -q
```
