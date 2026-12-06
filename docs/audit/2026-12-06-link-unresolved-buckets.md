# 链接层 974 条 unresolved：分桶与生成器侧收口（#506）

## 0. 结论与读数

- **卡面漂移**：卡面写 978；盘上 `data/status/link_census.json`（2026-12-05T23:23:40）是 **1120 / 194 units**。完整重跑（2026-12-06，196 单元全编过）得到 **1137**，`1120→1137` 是 units 194→196 的视野扩大（advisory，非退化）。
- **生成器桶修复**：`pipeline/link_probe.py` 链接时加入仓库已有的 **`build/gbengine/gbengine.lib`**（原版 PAL3.exe 的 gbengine.dll 导入库）。导入面 `__imp_?…` 不再误报。
- **真两态**（同树、同 196 单元，各一次完整跑）：

| 状态 | 时刻 | units | unresolved | duplicates | import-lib override |
|---|---|---|---|---|---|
| OFF（`PAL3_LINK_NO_GBENGINE=1`） | 2026-12-06T09:27:11 | 196 | **1137** | **0** | — |
| ON（默认） | 2026-12-06T09:35:0x | 196 | **974** | **0** | 1（`??1gbLightObj`） |

净下降 **−163**（`resolved=163 / new=0`）：135 个 `__imp_?…` 导入形 + 28 个其它导入形全部由导入库解析。
`duplicates=0` 不变。唯一「重复」是 `gbengine.lib(gbengine.dll)` 自带 `??1gbLightObj` 与本地定义同名——这是**导入库 vs 本地**，不是树内 ODR，记入新字段 `lib_overrides`，不计 `duplicates`（判据在 `parse_link_output` 里：`where`/`other` 含 `.lib(` 一律归 `lib_overrides`）。

> 事故记录：ON 首跑（09:28–09:33）撞上他卡 `codegen all` 清树（compiled 1/196、122/196 两次），读数作废；等树恢复 229 cpp 后重跑，上表为干净树读数。

## 1. 分桶（974，ON）

| 桶 | 条数 | 判据 | 代表符号（引用点数） | 代表引用点 → 符号 |
|---|---|---|---|---|
| **FAIL-def** | **405** | 类方法有定义文本，但定义所在单元 `s2` 状态 = fail | `?GetInstance@gbBinkVideo`（34）、`?AudioSetPosition@gbBinkVideo`（27）、`?GetCursorPos@GRPinput`（19）、`?SetShow@UIScene`（16） | `pal3/src/Render/RenderTarget.cpp:368` → `gbBinkVideo::GetInstance()` |
| **missing-def** | **308** | 类方法在头里声明，但树内无定义（SDK 侧实现/未生成） | `?Create@UIFrameWnd`（7）、`?slot_1@PAL3VisNode`（5）、`?ctor@UIProgressBar`（5）、`?UpdateFrame@PalScriptWaitObj`（5） | `pal3/src/UI/UINote.cpp:62` → `gbMatrixStack::Push()`（本桶同类：Push/Pop 各 22、Rotate 12） |
| **free/other** | **257** | 自由函数/全局/CRT-RTTI，按名字找不到定义 | `?ResetContainerState`（26）、`?_TI1_AV_Exception__`（22）、`?AllocObject`（21）、`??0UIWnd`（20）、`?sub_445E50`（16） | `pal3/src/Scene/SceneObj.cpp:655` → `ResetContainerState(...)` |
| **dllimport（未解析）** | **4** | `__imp_` 形，但导入库也没有该导出 | `__imp_?Init@gbLightObj`、`__imp_?GetWorldMatrix@gbGfxManager`、`__imp_?GetViewMatrix@gbGfxManager`、`__imp_??0gbColorQuad@K` | 4 个各 1 站点，见 `data/status/link_census.json` |
| **CRT-RTTI** | （并入 free/other 统计） | `_TI1_AV_Exception__` 22、`_WinMain@16` 1 等 | — | CRT/RTTI 运行时符号 |

行数合计 974。说明：`unresolved` 的站点名是 `link_probe` 的临时 obj 哈希名，不回溯到源码行；上表「引用点」是**源码示例**（grep 同一符号在 `pal3/src` 的首个调用行），站点计数取自 census 的 `set(where)` 大小。

## 2. 三类判定与豁免名单

| 判定 | 桶 | 处置 |
|---|---|---|
| **生成器漏发射/链接面缺失** | 导入面 163 条（已修） | 链接加 `gbengine.lib`；`link_probe.run_link` 一行 + 库存在性判断；OFF/ON −163 |
| **等编译修复（视野扩大）** | FAIL-def 405 | 不属链接层：定义所在单元 fail（gbBinkVideo/GRPinput/UIScene/CEffMgr…），等对应编译卡；本卡**豁免**，不计入生成器桶 |
| **标注/反编译缺失** | missing-def 308 + free/other 257 中未定义者 | 需 annotation/decomp 补定义或签名；本卡**不落注解**，出清单交后续卡 |
| **外部必然** | CRT-RTTI（`_TI1_AV_Exception__` 22、`_WinMain@16` 1）、`dllimport` 4 | 豁免：CRT 启动/RTTI 由运行库提供；4 条 `__imp_` 是导入库里确实没有的导出（gbLightObj::Init 等），属 DLL 版本/导出面差异，记观察项 |

豁免名单（不进门禁）：`??_TI1_AV_Exception__@@3U_s__ThrowInfo@@A`、`_WinMain@16`、4 条 `__imp_` 未解析、`gbengine.lib` 的 `??1gbLightObj` override。

## 3. 实现（生成器桶）

`pipeline/link_probe.py`：

```python
GBENGINE_LIBS = [REPO/'build/gbengine/gbengine.lib',
                 REPO/'thirdparty/pal3-redivivus/thirdparty/gbengine.lib']
# run_link: 取第一个存在的，追加为链接输入；PAL3_LINK_NO_GBENGINE=1 关闭
if not os.environ.get('PAL3_LINK_NO_GBENGINE'):
    for cand in GBENGINE_LIBS:
        if cand.exists(): args.append(pc.wpath(str(cand))); break
```

`parse_link_output` 返回第 4 个值 `lib_overrides`：`LNK2005` 的 `where` 或 `other` 含 `.lib(` 时不计 `duplicates`。`_norm_sym` 把 `"demangled" (?mangled)` 统一成 mangled 名。census 新字段 `lib_overrides`（缺省 `{}`，旧 census 兼容）。

单测：`tests/test_link_probe_lib.py` 3 passed（导入库碰撞不计 ODR / 树内 ODR 仍计 / LNK2001 正常解析）。

## 4. 复现

```bash
# OFF
PAL3_LINK_NO_GBENGINE=1 python3 pipeline/link_probe.py
# ON
python3 pipeline/link_probe.py
```

OFF 读数存 `/tmp/lc506_off.json`（196/1137/0），ON 读数存 `/tmp/lc506_on.json`（196/974/0，lib_overrides 1）；当前 `data/status/link_census.json` 即 ON。

## 5. 边界

- 改两文件：`pipeline/link_probe.py`、`tests/test_link_probe_lib.py`（均在写域 `tools/`、`tests/`）。
- `data/annotations/**` 零改动；未改 `pipeline/gen/`。
- `link_probe.py` 原 dups 判据、diff_census 棘轮语义未变；新增 `lib_overrides` 只增字段。
- 405 FAIL-def 与 308 missing-def 的归因清单以 census 的符号集合为准，未逐符号打开源码；`free/other` 里 22 条 `_TI1_AV_Exception__` 已单独归 CRT。
