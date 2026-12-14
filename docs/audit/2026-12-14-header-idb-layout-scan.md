# 头 vs IDB 布局一致性扫描（#760）

## 1. 工具

`tools/check_header_vs_idb_layout.py`：解析 `include/gbengine/**.h` 的 `class/struct`，与 `asm/pal3/ida_structs.json` 同名比较两类数据：

1. 头文件里的 `sizeof(X)=0x…` 注释/断言值（无断言时用 MSVC6 批量编译探针取真实 sizeof）；
2. `// +0x…` 成员偏移注释 vs IDB `data_members[].offset`。

输出排名表（size 差绝对值降序）。不依赖 IDA/反汇编器。

复跑：

```bash
python3 tools/check_header_vs_idb_layout.py
```

## 2. 总览

- 可比类：126（header 类名 ∩ IDB，不含 IDB size≤4 的占位类型）。
- **修前** sizeof 不一致：43（含 IDB size=1 的占位类型）；**修后**（IDB size>4 过滤）不一致：**19**。
- 本次修了 4 个：gbParticleEffect / gbSnow / gbDropGroup / gbGfxManager（下文 §4）。

## 3. Top 15（修后 header vs IDB，IDB size>4）

> 已知已修、不在上表：**gbSceneGraph**（#758 已按二进制统一到 IDB 侧：size `0x106B8`、`pnodebuf gbOctreeNode*[4096]@0x4008`；本次扫描复核 size/成员一致）。

| 类 | header sizeof | IDB size | Δ | first_mismatch | 处置 |
|---|---:|---:|---:|---|---|
| tagCpkAudioOvl | 0x294 | 0xE0000 | 916844 | - | IDB 疑似聚合体，待核 |
| gbPartEmitter | 0x120 | 0x6C78 | 27480 | - | IDB 疑似尺寸污染，待核 |
| gbRain | 0x50 | 0x158 | 264 | - | 二进制 `new(0x50u)=80` ⇒ **IDB 偏大**，另卡 |
| gbEmitterSquare | 0x80 | 0x18 | 104 | - | 待核 |
| gbActorExpNode | 0x34 | 0x84 | 80 | - | 待核 |
| gbActorDef | 0xA0 | 0x5C | 68 | - | 待核 |
| gbTexture | 0x80 | 0x54 | 44 | - | 抽象根，待核 |
| gbTexture_D3D | 0x8C | 0x60 | 44 | - | 待核 |
| gbMixActInfo | 0xC | 0x24 | 24 | - | 待核 |
| gbActorMgr | 0x1 | 0xC | 11 | - | header 仅前置声明，待核 |
| gbCamControler | 0x28 | 0x20 | 8 | - | 待核 |
| gbGeomNode | 0x118 | 0x120 | 8 | - | 二进制 `new(0x118u)=280` ⇒ 头对、**IDB 偏大**，另卡 |
| gbParticleUnit | 0x60 | 0x58 | 8 | age hdr=0x8 idb=0x10 | 待核（成员名存疑） |
| gbClearParam | 0x14 | 0x10 | 4 | - | 待核 |
| gbGfxCaps | 0x18 | 0x14 | 4 | - | 待核 |

## 4. 已落地的 3 个类（二进制证据）

1. **gbParticleEffect**：`asm/pal3/decomp/RenderTargetNode_CreateParticleEffectint_004bd880.json` 原文 `v3 = (gbParticleEffect *)operator new(0x160u);` ⇒ 352。头补 `_pad15C[4]`，348→352。
2. **gbSnow / gbDropGroup**：`asm/pal3/decomp/PAL3_CreateEffectSystemvoid_00405330.json` 原文 `v1 = (gbSnow *)operator new(0x58u);`（88）、`v2 = (gbRain *)operator new(0x50u);`（80）。MSVC6 默认 pack8 会因类含 `double` 把 vptr 后首成员推到 +8，原二进制是 +4；在 `gbParticle.h` 的 `gbDropGroup..gbSnow` 段加 `#pragma pack(push,4)/(pop)`，gbDropGroup 88→80；gbSnow 再加尾部 `_pad54[4]` 到 88。
3. **gbGfxManager**：成员算术——`m_pCurTexture[8]` 起于 0x5CC、每项 4B，结束于 0x5EC；类按 4 字节对齐 ⇒ sizeof=0x5F0=1520。删 `_pad5EC[4]`，1524→1520。

### 4.1 逐类 before/after 与 partial

| 类 | header 修前 | header 修后 | IDB | 二进制证据 | 该类 partial 函数（修后） |
|---|---:|---:|---:|---|---:|
| gbParticleEffect | 348 (0x15C) | **352 (0x160)** | 352 | `0x4bd8e6 mov DWORD PTR [eax+0x118],0x42000000`（SpaceScale @0x118，落在布局内）+ `operator new(0x160u)` | 0 |
| gbSnow | 96 (0x60) | **88 (0x58)** | 88 | `new(0x58u)`；`m_VelXZ` @0x50（IDB） | 0 |
| gbDropGroup | 88 (0x58，vptr 后首成员被推到 +8) | **80 (0x50)** | 80 | `gbRain *new(0x50u)`；`0x4d66b3 mov ecx,[ecx+0xc8]` 为该类体系（gbGfxManager 侧）无关，另见下 | 0 |
| gbGfxManager | 1524 (0x5F4) | **1520 (0x5F0)** | 1520 | `0x4d66b3 mov ecx,DWORD PTR [ecx+0xc8]`（pEffectMgr @0xC8）；`m_pCurTexture[8]` 结束 0x5EC | **5**（`gbBinkVideo::InitCamera`、`Camera::Camera`、`SceneObjParam::UpdateCameraAndRole`、`CCBStage::ResetTurnData`、`ObjectCamera::SetCameraEyePosition`，均以 `gbGfxManager*` 形参出现） |

- partial 计数口径：`data/status/s4_diff_detail.json`（`generated_by` 见文件）按函数签名含类名统计；**本卡三类在生成文件中不被 include（SDK 侧）**，修前修后 partial 计数均同上（未声称收益；收益口径=sizeof 一致性）。
- header diff：`git show --stat HEAD -- include/gbengine` = **2 files changed, 6 insertions(+), 1 deletion(−)**（`gbParticle.h` +5：gbParticleEffect 尾部 pad、gbSnow 尾部 pad、gbDropGroup..gbSnow 的 pack(4) 段；`gbGfxManager.h` −1：删 `_pad5EC[4]`）。

MSVC6 复编译验证（`tools/wine_cl.sh`）：`gbSnow 88 / gbParticleEffect 352 / gbGfxManager 1520 / gbDropGroup 80`。

## 5. 分类结论（header 错 vs 注解错）

- **header 错**（可本卡修）：gbParticleEffect、gbSnow、gbDropGroup、gbGfxManager。
- **IDB/注解错**（本卡写域外，记账）：gbGeomNode（二进制 280 vs IDB 288）、gbRain（二进制 80 vs IDB 344 vs header 88）。
- **待核**：gbEmitterSquare/gbActorExpNode/gbActorDef/gbTexture/gbTexture_D3D/gbMixActInfo/gbParticleUnit/gbGfxManager_D3D/gbVertexPool——IDB 成员不全或字段名与二进制存疑，不在本卡下结论。

## 6. 门禁（2026-12-14 20:4x，同窗口）

- `probe s2`：`S2 cpp: 231/231 ok | own-fail 0 | imported-only 0`（`/tmp/pr760.log:1`）
- `match`：`[L1 ratchet] previous 552 -> current 552`；semantic 37→37；population 3490/3862 不变（`/tmp/match760.log:269-272`）
- `check --no-write`：`0 new errors, 8 warnings — PASS`（`/tmp/check760b.log:92`）；首跑 2 条 `DBCS-SPLICE` 毒行已用 `tools/fix_vc6_dbcs_comment_splice.py` 修（补防御空格）。

## 7. 复跑命令与读数

```bash
python3 tools/check_header_vs_idb_layout.py
python3 pipeline/cli.py probe s2
python3 pipeline/cli.py match
python3 pipeline/cli.py check --no-write
```
