# skip_functions 双注清理（#176）——V1 落地记录

> 状态：**已落地 9 条（V1），frozen 31→22**。lead 裁决见 thread seq9：卡面「31→15」改判为「31→22」，差额 9 条（7 条 dtor 族 + 2 条单删除形）转 #182；V3（删 skip 条目）不批。

## 1. 现场

- `data/annotations/skip_functions.json` sha256 `adc1179273b99bc51a8cc7ba9348301f983ffd6d0e736c23397f7feaed761023`（本卡未改）
- 落地前 `git status --porcelain data/annotations`：`M globals.json`（#173 已验收未提交）、`?? archive/gbBinkVideo_retired_20261125.json`（既存）
- 落地前 check：`0 new errors + 31 frozen(advisory), 112 warnings — PASS`

## 2. 豁免标记的位置（实测纠正）

`pipeline/check_annotations.py:883-903`：skip 地址若在 methods 集合中，取 `funcs.get(addr)` 或 structs `methods[addr]` 的**条目本身**，判 `bool(entry.get("declaration_only"))` 或 `sig_model` 变参签名；**不读 skip_functions.json 条目内的任何标记**。

> 初版本文写「`_reg.declaration_only`」是误读：代码里 `_reg` 变量持有的是整个条目（`entry`），`declaration_only` 在**条目顶层**。首轮把标记写进 `_reg` 后 check 仍报 31 frozen，改为顶层后 22。

## 3. 落地内容（只改 9 条）

| addr | owner struct | skip 名 | 落点字段 |
|---|---|---|---|
| 0x004b7ba0 | UI3DModelNode | sub_4B7BA0 | `declaration_only: true` |
| 0x004b7f70 | CEffGroupNode | nullsub_11 | 同 |
| 0x00541dd9 | UICursor | std_logic_error_vf1_logic_error | 同 |
| 0x005420fc | ParticleVisNode | SceneVisNode_adjthunk_20FC | 同 |
| 0x004c0620 | CEffObj | RenderTarget2::scalar_deleting_dtor | 同 |
| 0x0054211a | RenderTargetNode | ?Update@gbVisNode@@UAEXXZ | 同 |
| 0x004c27c0 | EffBinkNode | sub_4C27C0 | 同 |
| 0x00551c66 | MagicUI | InitComItem | 同 |
| 0x0054210e | RenderTargetNode | SceneVisNode_adjthunk_210E | 同 |

8 个文件（`data/annotations/structs/`）与 sha256 前 16 位：

| 文件 | 字节 | sha256[:16] | 标记数 |
|---|---|---|---|
| CEffGroupNode.json | 4,985 | `9245051b8dc33f97` | 1 |
| CEffObj.json | 6,774 | `01ac50e98deb4d12` | 1 |
| EffBinkNode.json | 2,913 | `1d0180a2a772316f` | 1 |
| MagicUI.json | 27,856 | `d16a96ad90059c53` | 1 |
| ParticleVisNode.json | 7,733 | `fa53e1d7b54bce64` | 1 |
| RenderTargetNode.json | 5,233 | `fc529a7adaf3c6ad` | 2 |
| UI3DModelNode.json | 7,893 | `35782a775381a9d6` | 1 |
| UICursor.json | 8,229 | `d7916cc2a41dd4f1` | 1 |

`git diff --stat` 合计 `8 files changed, 24 insertions(+), 15 deletions(-)`；逐 diff 只含「条目末尾加 `declaration_only: true`」与补文件尾换行，无整文件重排。同一文件其它成员未动。

## 4. 三段门禁（原样输出）

### 4.1 check

```
FROZEN: CANON:C10:RoleCamera:m_nStackSize:a RoleCamera.m_nStackSize@+32 落入基类gbCamera子对象区[0,376) — 布局冲突

0 new errors + 22 frozen(advisory), 114 warnings — PASS
```

- ERROR 差分（相对落地前 pristine）：`added 0 / removed 0`；FROZEN 少 9 条（22=31−9）。
- 基线文件未改：`git status --porcelain data/status/annotation_check_baseline.json` 为空。
- warnings 111→114（+5/−2，净+3）全部来自把 `~CEffObj` 标为声明后暴露的既有债：`C8:no_complete_family:CEffObj`、`N20b[CEffObj] 类级载体全空(1条dtor全压制)`、`N22[dtor对偶闭环]`、`CXX_GATE:baseline_stale:same_addr:0x4BEF50`、`REF:gen 树陈旧(生成头早于最新注解)`。前三条是「债登记可见化」（skip 本来就不发射该体，符号早已双丢），不是新增丢体；后两条是时间戳/既有基线波动。

### 4.2 probe（8 个受影响单元）

```
RC=0  cmd=PROBE_ONLY=... pipeline/probe_compile.py s2 ...
shared census: before_generated_at='2026-11-30T10:39:44' after_generated_at='2026-11-30T10:39:44' | probe units=8
probe units=8 total_errors=1
pal3/src/Misc/CEffGroupNode.cpp                         ok   errors=0
pal3/src/Misc/CEffObj.cpp                               ok   errors=0
pal3/src/Misc/EffBinkNode.cpp                           ok   errors=0
pal3/src/Misc/ParticleVisNode.cpp                       ok   errors=0
pal3/src/Misc/RenderTargetNode.cpp                      ok   errors=0
pal3/src/Misc/UI3DModelNode.cpp                         fail errors=1
    pal3/src/Misc/UI3DModelNode.cpp(263) : error C2440: '=' : cannot convert from 'char' to 'char *'
pal3/src/UI/MagicUI.cpp                                 ok   errors=0
pal3/src/UI/UICursor.cpp                                ok   errors=0
```

UI3DModelNode 的 1 条 C2440 是落地前既存（`pal3/src` git diff 为空，本卡未改生成码）；8 单元其余 7 个全 ok。

### 4.3 match

```
RC=0
[L1 ratchet] previous 207 -> current 207
[L1 ratchet] semantic: previous 12 -> current 12 (L1+sem: 219 -> 219)
[L1 ratchet] population: previous matched=1273/1389 -> current matched=1273/1389
[L1 ratchet] coverage: previous carrier.paired=105 -> current 105
rebaseline: null
LOST (0) [A/B/C=待人工判定]:
```

三段均不劣化：check PASS、probe 7/8 ok（1 条既存）、match L1 207 持平、population 不缩、LOST 0、`rebaseline=None`。

## 5. 未达成与去向

- frozen 目标由 31→15 改判为 **31→22**（lead seq9）：差额 9 条=7 条 dtor 族（PalScriptBlendTimer/CEffectSystem/CPK/CScreenModeNode/CCBPanelSlot/UICaption/UICursor 0x541e40）+ 2 条单删除形，全部转 **#182**（dtor 定义源/形态逐类裁决），本卡不碰。
- V3（删 9 条 skip 条目）不批：check 等价但等于解禁函数体发射，风险在 probe/match（`check_annotations.py:877-880` 记过误删 skip 爆 C2556/2373）。

## 6. 边界与复现

- 只改上述 8 个 struct 文件 9 个条目；`skip_functions.json`、基线、`pal3/src` 均未改。
- 复现：`python3 pipeline/check_annotations.py | tail -1`；`python3 tools/gates/card_gate.py probe --only "<8 单元>"`；`python3 tools/gates/card_gate.py match`。
- 回滚：删掉 9 个 `declaration_only` 字段即回 31 frozen；本次改动前各文件内容见 `git diff` 反向应用。
