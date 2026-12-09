# N32 虚声明无定义：分桶与 c 类落地（#624）

生成时间：2026-12-09 22:20（Asia/Shanghai）
任务：#624（`tsk_01M9DAQSF45QW51BQ6FWTJ`）
结论：**树已回绿（`check` RC=0，0 new errors + 8 frozen）；c 类落地 0 条**。原因是生成器目前没有 `= 0` 纯虚发射能力；纯虚槽只能作为 #585 输入，不能在数据层硬删/硬改。本卡交付“回退到绿 + 分桶表 + 继承槽清单 + 13 个纯虚槽清单”。

## 0. 口径与快照

- 卡面 `344 条` 是**陈旧快照**，作废。
- 本卡开工时 `PAL3_CHECK_FULL_WARN=1 check` 实测 **404 条 / 91 类**（20:11 快照）。
- 22:14 恢复 #619 的 `UIEmote.json`/`gbBinkVideo.json` 并重生成后，当前 `check` 实测 **343 条 / 90 类**（`N32 合计 343 条虚声明无定义`）。本文分桶以 **343** 为准。
- 中间读数 511 是把 #619 的 UIEmote 两表恢复、但 gbBink 两个继承槽名尚未补全时的过渡值；补 `0x445e70=ShowClipped`、`0x445b90=Create` 后回落到 343。不是“并发他卡”。
- 回绿证据：`PAL3_CHECK_FULL_WARN=1 python3 pipeline/cli.py check` → RC=0，尾行 `0 new errors + 8 frozen(advisory), 28 warnings — PASS`；`N32` 仅是 warning。

## 1. 分桶（343 条 / 90 类）

| 桶 | 条数 | 判定 | 可落地性 |
|---|---:|---|---|
| `inherited_slot` | 65 | 派生类表某槽 addr == 某祖先表同 index 槽 addr，且本类 `methods` 无该 addr | 语义上应“不重复声明、由基类提供”；**生成器不支持**，硬删会改 C++ 覆盖关系 |
| `slot_self_no_method` | 69 | 槽 addr 不在祖先同 index，且本类 `methods` 无该 addr | 需先判定该槽是否纯虚/无体；其中仅 2 条落在 N32 名单且槽值 `0x55434F` |
| `own_method_no_def` | 41 | 槽 addr 在本类 `methods` 中（自有槽），但全树无 `Class::name(` 定义 | 属“真缺定义/待补”，不是删声明可解 |
| `decl_no_slot` | 158 | 头中有该名声明，但注解槽中找不到同名槽（多为槽无 name 的按名回退） | 不能按名删；需按 addr 对槽，未逐条证 |
| `no_ann` | 10 | 类不在 `data/annotations/structs/`（inline 类） | 不在本卡写域，交 arm 类审计 |

合计 65+69+41+158+10 = **343**。逐条行见 `data/status/n32_buckets.json` 的 `rows`；继承槽 65 条完整证据在 `inherited_slots`。

## 2. 继承槽清单（#585 输入）

`inherited_slots` 每条含：派生类、槽序号、槽名、槽 addr、祖先类、祖先同序号槽 addr。判据是 **同 index + 同 addr + 祖先链可达**，不是按名字猜。
样例（前 10 条）：

| 派生类 | slot | 槽名 | 槽 addr | 基类 | 基类槽 addr |
|---|---:|---|---|---|---|
| UIFrameWnd | 0 | ShowClipped | 0x00445e70 | UIWnd | 0x00445e70 |
| UIFrameWnd | 1 | Render | 0x00445cd0 | UIWnd | 0x00445cd0 |
| UIFrameWnd | 3 | HideAll | 0x00445c10 | UIWnd | 0x00445c10 |
| UIFrameWnd | 4 | Create | 0x00445b90 | UIWnd | 0x00445b90 |
| UIFrameWnd | 6 | OnMessage | 0x00445d10 | UIWnd | 0x00445d10 |
| SceneObj | 0 | ShowClipped | 0x00445e70 | UIWnd | 0x00445e70 |
| SceneObj | 2 | Update | 0x00445c60 | UIWnd | 0x00445c60 |
| SceneObj | 3 | HideAll | 0x00445c10 | UIWnd | 0x00445c10 |
| SceneObj | 4 | Create | 0x00445b90 | UIWnd | 0x00445b90 |
| SceneObj | 6 | OnMessage | 0x00445d10 | UIWnd | 0x00445d10 |

这 65 条的正确修法是生成器**识别继承槽后不重复声明**（或按基类声明继承）；当前 codegen 会把派生类槽表整体发射为 `virtual`，因此数据层无论删/改都会碰 C++ 覆盖关系。

## 3. 批量实验（已回退，作为反例）

- 实验：按“同址祖先槽 + 本类无 methods”批量删 68 类 / 202 槽；apply/export + codegen 后 N32 降到 **177（≤200）**，但 `check` 报 **257 new errors + 8 frozen (FAIL)**。
- 错误主体是 `CANON:C9`：删掉派生槽后，派生方法相对基类槽序/签名错位，典型 `CCBControlWindow::HideAll` 与基类 `BOOL(int,int)`、`OnMessage` 与基类 `tagRECT*/UIWnd*` 全不匹配（C2555 前置）。
- 处置：`git checkout` 回退 70 个 structs JSON，apply/export + codegen 重生成；257 条全部消失，`check` RC=0。**最终 diff 只恢复 #619 的 UIEmote/gbBink 两文件，无批量删槽变更**。
- 教训：#587 的“批量纯虚→C2259”与本实验“批量删继承槽→C9”同属“改 C++ 虚声明图”，不是数据层可安全批量完成的动作。

## 4. 纯虚槽清单与 c 类落地（0 条）

按“槽值 == 0x55434F（`_purecall`）”全量整数扫描（不是字符串 grep；此前只 grep `0x55434f` 无前导零，得出“0 命中”是假结论，已更正）：

| 类 | vtable | slot | 槽名 | 槽值 |
|---|---|---:|---|---|
| CEffSParticle | 0x56fb70 | 1 | v2_slot_1 | 0x55434F |
| ScriptObj | 0x56a9bc | 2 | — | 0x55434F |
| RenderTarget3 | 0x56f36c | 0 | — | 0x55434F |
| RenderTarget3 | 0x56f36c | 1 | — | 0x55434F |
| CEffObj | 0x56f62c | 7 | AllocEffect | 0x55434F |
| PAL3VisNode | 0x56f37c | 1 | — | 0x55434F |
| PAL3VisNode | 0x56f37c | 3 | — | 0x55434F |
| PAL3VisNode | 0x56f37c | 4 | — | 0x55434F |
| PAL3VisNode | 0x56f37c | 10 | — | 0x55434F |
| PAL3VisNode | 0x56f37c | 11 | — | 0x55434F |
| Role | 0x56a9c0 | 1 | — | 0x55434F |
| Role | 0x56a9bc | 2 | — | 0x55434F |
| TextureLib | 0x570a58 | 0 | — | 0x55434F |

共 **13 槽 / 7 类**。这是二进制纯虚证据，不是“缺定义”。

**为什么 c 类落地仍为 0**：

1. `emit_headers.py` 的槽声明固定发射 `virtual <ret> <name>(<params>);`（约 3791 行），全文件没有读取 `pure_virtual`/`=0` 的分支；`annotation_schema.json` 虽列了 `pure_virtual` flag，生成器未消费。
2. 标 `=0` 需要改生成器（#585 线）；删槽会改变 vtable 槽表（违反“vtable 槽值基线不退”）。
3. 13 槽所属类里，`CEffObj`/`PAL3VisNode`/`TextureLib` 是抽象基/工具类，`ScriptObj`/`Role`/`RenderTarget3`/`CEffSParticle` 的实例化点未逐一确认；在没有 `=0` 发射能力前，硬标纯虚会重演 C2259。
4. 其中仅 2 槽（CEffSParticle slot1、CEffObj slot7）落在当前 N32 名单内，其余槽的声明本身不在 N32 名单（名字缺失→按名回退到其他行），所以“清这 13 槽”最多再清 2 条。

因此本卡按 owner seq5 的“不能落的写清缺什么”交付：**缺的是生成器纯虚发射能力**，不是数据层证据。纯虚清单已单列在 `n32_buckets.json` 的 `purecall_slots`，可直接作为 #585 输入。

## 5. 复跑

```bash
python3 tools/run_apply_export_idalib.py
python3 pipeline/cli.py codegen headers
PAL3_CHECK_FULL_WARN=1 python3 pipeline/cli.py check   # 期望 RC=0, 0 new + 8 frozen, N32 343
```

## 6. 边界

- 本卡最终改 `docs/audit/2026-12-09-n32-c-class-landing.md`、`data/status/n32_buckets.json`，并恢复 #619 的 `UIEmote.json`/`gbBinkVideo.json`（均在写域内）；无批量删槽。
- 未跑 `probe all`（本卡是注解/头声明审计；check 已覆盖 CANON 不变量）。
- `N32≤200` 一项如实为 false：实验做到 177 但引发 257 条 C9，已回退；按 owner seq3 时限条款交“回绿+分桶+清单”，c 类 0。
