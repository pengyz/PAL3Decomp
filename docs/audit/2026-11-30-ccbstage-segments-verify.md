# #109 复核：CCBStage 分段表与步长证据

任务：`tsk_01M8K7WSWB6RHHT0ZGC2E4`（#109），独立复核 #107 `tsk_01M8K7W967G5B4A9KF2RMM` rev3。
对象：`data/status/ccbstage_segments_20261130.json`（sha256 `2c5a3578…`）与 `docs/audit/2026-11-30-ccbstage-arena-model.md`（sha256 `b13c67f1…`，130 行）。
结论：**通过**；一处非阻断口径偏差（#107 doc §6 的「空」字面不实），不影响表与结论。

## 1 分段表复算（checklist 1）

来源：`data/annotations/structs/CCBStage.json`：`binary_size=672040=0xA4128`、`base_size=72`、`known_members=17`。

| 段 | 区间 | bytes | stride | 索引上限 | 性质 |
|---|---|---|---|---|---|
| S_base | `0x0–0x48` | 72 | 4 | 18 | 既有注解 |
| S0 | `0x48–0x58` | 16 | 4 | 4 | 洞 |
| S1 | `0x58–0xA8` | 80 | 4 | 17 | 既有注解 |
| S2 | `0xA8–0xA3E60` | 671,160 | 2632 | 255 组（0..254） | 洞 |
| S3 | `0xA3E60–0xA4128` | 712 | 2632 | 第 256 组截断尾 | 洞 |

- 首尾相接：`0x0..0xA4128`，**0 重叠、0 越界**。
- 每段 `end−start==bytes`：S2 `0xA3E60−0xA8=0xA3DA0=671160`；S3 `0xA4128−0xA3E60=0x2C8=712`。
- 洞合计：`16+671160+712=671888`，与 #107 口径一致。
- 修正验证：旧值 `0xA3E48` 已消失（两文件 grep 0 命中）；`0xA8+255×2632=0xA3E60`。

## 2 步长独立复算（checklist 2）

```text
$ grep -rho '2632 \*' asm/pal3/decomp | wc -l        # 49
$ grep -rl  '2632 \*' asm/pal3/decomp | wc -l        # 45
$ grep -rho '60 \*' asm/pal3/decomp/CCBStage_*.json | wc -l   # 5
$ grep -c 'add *eax,0xa48' data/status/_disasm_cache.txt       # 3
```

与 #107 doc §2.3 完全一致。补充口径：

- `60 *` 在**全库 decomp** 为 21，但 #107 的命令限定 `CCBStage_*.json`，故 5 正确；两者作用域不同，不矛盾。
- 2632 的直接步长只有 `add eax,0xa48` 3 处；其余生成形态是 lea/shl 链（`0x4FDB43/46/4F/55`），所以 add-only 计数 3 不能理解为「只有 3 次使用」。

## 3 证据抽查（checklist 3）

**S0**

- decomp：`asm/pal3/decomp/CCBStage_Create_be50void_004fbe50.json:74`，`v13 = (CCBStageShadow *)*((_DWORD *)&this->UIListBox + 18);`（+18 dword = `0x48`）。
- disasm：`326296:  4fbf4e:  89 5e 48   mov DWORD PTR [esi+0x48],ebx`。

**S2**

- decomp：`asm/pal3/decomp/CCBStage_GetRoleIndexint_void_const_char_004fc700.json:15`，`v8 = (char *)this + 2632 * v5;`。
- disasm：`326962:  4fc725:  8d 83 ec 0a 00 00  lea eax,[ebx+0xaec]`（组基+0x44）、`326966:  4fc731:  05 48 0a 00 00  add eax,0xa48`。

**S3**

- 无直接访问样本；由步长推导：`0xA8+255×2632=0xA3E60`，`0xA4128−0xA3E60=0x2C8=712`。
- disasm：`326967:  4fc736:  81 fd 00 01 00 00  cmp ebp,0x100`（上限 256 组）。
- 说明：S3 是第 256 组的截断体，非独立访问点；文档已标注「组头 16B + 8 槽 + 56B」为推定（B 级），不是实测写点。checklist 3 要求「任一对不上即退回」——三条对回 `_disasm_cache` 均一致，S3 的推导算式也可复算。

## 4 注解形态判据（checklist 4）

#107 选「留白 + `name_note`」，两条结构性判据成立：

1. 256 组需要 `0xA48A8`，比对象尾 `0xA4128` 多 `0x780=1,920B`；声明 `[256]` 会越过 `binary_size`。（#107 doc §4 原作 1,984B 是算术错，本卡 rev4 已改；#107 已结案不重开，只在此记录。）
2. 声明 `[255]` 会丢掉第 256 组的 712B（组头 16B + 8 个真实槽 + 56B）。
3. 组 0 的 `slot[2..31]` 与实例上下文（cursor/token/roleIndex/96B 队列）同字节不同解释，固定数组会把 overlay 钉成单一视图。

## 5 只读与范围（checklist 5）

本卡只新增两个验收产物：

```text
?? docs/audit/2026-11-30-ccbstage-segments-verify.md
?? data/status/ccbstage_segments_verify_20261130.json
```

- 未改 `data/annotations`；`git status --porcelain -- data/annotations` 仅 `?? data/annotations/archive/gbBinkVideo_retired_20261125.json`（mtime 2026-11-25 18:35，属其他卡归档）。
- 未跑 `apply/export/codegen/probe/match`。
- 其余 `M` 均为在途其他卡的共享树改动，不归本卡。

**偏差记录**：#107 doc §6 写 `git status --porcelain -- data/annotations pal3/src` 为「空」，实际有上述一个 untracked 归档文件（非 #107 改动）。这是文档措辞不精确，不影响分段表与「本卡零注解改动」的结论；不重开 #107，下次该文档被改动时修正措辞。

另两条非阻断偏差：

- #107 doc §4 把 `0xA48A8−0xA4128` 写成 1,984B，实际 `0x780=1920B`；本卡 rev4 已按 1920B 修正，不复制该错。
- #107 JSON 的 `meta.hole_from="0x0"` 把 S_base（`0x0–0x48`，annotated）也算进洞起点；实际 true 洞从 `0x48` 起。分段表用 `kind` 区分 annotated/hole，不影响本卡断言；建议下次修订把 `hole_from` 改为 `0x48`。

## 6 结论

- checklist 1：通过（5 段连续、0 重叠/0 越界、end−start==bytes、洞 671,888）。
- checklist 2：通过（49/45/5/3 与文档一致；全库 60* =21 与 CCBStage 作用域 5 的差别已解释）。
- checklist 3：通过（S0/S2/S3 三条对回 `_disasm_cache`；S3 为截断尾推导，已注明无直接样本）。
- checklist 4：通过（留白+note 的两条结构理由成立）。
- checklist 5：通过（本卡只读；annotations 无本卡改动；#107 doc §6 的「空」为措辞偏差）。

**判定：通过。**
