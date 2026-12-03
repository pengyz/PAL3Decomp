# B 类洞第 1 批：30 处填充三桶判定

生成时间 2026-12-03T06:16+08:00；HEAD 读数为 #337 完成后的树（229 cpp）。
目标：从前 8 批未覆盖的 B 类填充中取 30 处，判「真填充 / 类型错误 / 隐藏成员」并落地确证的类型修正。

## 0 读数与口径
- `python3 pipeline/probe_compile.py all`：`2026-12-03T06:15:12` = `total 229 / ok 182 / fail_own 47 / imported 0`，`sum(errors)=451`。
- `python3 pipeline/cli.py check`：`0 new errors + 19 frozen(advisory), 111 warnings — PASS`（apply/export 后实读）。
- 类型修正均 4B→4B；JSON `binary_size` 实测：ScreenEffect 24、tagUITask 72、UIProgressBar 244、RoleCamera 692、UIStaticEX 184，改类型前后均未变。

## 1 真填充（24 处，0 访问）
本批选中 **30 处 = §1 的 24 + §2 的 6**；§3 三行只作桶③例证，**不计入 30**（其中 UIGameFrm 两条属 #337 已落）。
判据：该类函数内 `[reg+偏移]` 0 命中（脚本按 `function_identity.json` 的 `ann_class` 归属函数区间统计），且下一成员按自身 `sizeof` 落位或为更大结构起点。命令见 §4。

| 类 | 偏移 | 字节 | 下一成员 | 下一成员类型 | 对齐落位 | 计入30 |
|---|---:|---:|---|---|---|---|
| `ARC_ArcBrief` | +0x49 | 3 | +0x4c | `money` / `int` | 否 | 计入 |
| `ARC_ArcHeader` | +0x5 | 3 | +0x8 | `reverse` / `unsigned int[16]` | 否 | 计入 |
| `ARC_ArcMsic` | +0x1 | 1 | +0xc | `m_isPurged` / `unsigned char[5][2]` | 是 | 计入 |
| `ARC_ComboAttack` | +0x25 | 1 | +0x34 | `pos` / `unsigned char[4]` | 是 | 计入 |
| `ARC_FightItem` | +0x2 | 1 | +0x4 | `name` / `char[32]` | 是 | 计入 |
| `ARC_FightSkill` | +0x2 | 1 | +0x4 | `type` / `BYTE` | 是 | 计入 |
| `ARC_PlayerAtt` | +0x42 | 2 | +0x354 | `hat` / `ARC_PlayerItem *` | 是 | 计入 |
| `ARC_PlayerMgrInfo` | +0x1 | 3 | +0x4 | `dwWeaponWU` / `int` | 否 | 计入 |
| `Actor` | +0x1 | 3 | +0x4 | `m_actarray_begin` / `Actor *` | 否 | 计入 |
| `ArcBrief` | +0x4 | 3 | +0x8 | `inteam` / `unsigned char[5]` | 否 | 计入 |
| `ArcHeader` | +0x5 | 3 | +0x8 | `reverse` / `unsigned int[16]` | 否 | 计入 |
| `ArcLocale` | +0x14 | 3 | +0x84 | `camera` / `RC_ARG` | 是 | 计入 |
| `ArcLocaleRole` | +0x1 | 3 | +0x4 | `pos` / `gbVec3D` | 否 | 计入 |
| `ArcMsic` | +0x2 | 2 | +0x28 | `m_dwCombatTimes` / `DWORD` | 是 | 计入 |
| `ArcSceneMonster` | +0x2 | 2 | +0x4 | `m_pMonsterData` / `void *` | 是 | 计入 |
| `ArraySlots` | +0x0 | 72 | +0x48 | `m_aSlotPtrs` / `int[3]` | 是 | 计入 |
| `ArtistPlugIn` | +0x20 | 3 | +0x204 | `pInfo` / `_PlugInfo *` | 是 | 计入 |
| `BOSSHURT` | +0x6 | 2 | +0x8 | `fTimeCounter` / `float` | 是 | 计入 |
| `C2DSpark` | +0x5819 | 3 | +0x581c | `m_pAdditiveBlend` / `gbRenderEffect *` | 否 | 计入 |
| `CCBCamControl` | +0x68 | 3 | +0x68fb0 | `m_pStage` / `CCBStage *` | 否 | 计入 |
| `CCBControl` | +0x14 | 4 | +0x18 | `m_DeltaTime` / `double` | 是 | 计入 |
| `CCBFiveNimbusWindow` | +0x9 | 2 | +0x48 | `pCtrlButton` / `UIButtonEX *[5]` | 是 | 计入 |
| `CCBMagicWindow` | +0x80 | 56 | +0xb8 | `m_nBtnX` / `int` | 否 | 计入 |
| `CCBPanelSlot` | +0x50 | 12 | +0x5c | `m_Widget` / `char[384]` | 否 | 计入 |

> 24 处均 0 访问；其中 `Actor +0x1`、`ArcLocaleRole +0x1` 等是 4B 指针对齐填充，`CCBCamControl +0x68` 是 0x68fb0 子对象前的 3B 对齐。真填充不改，仅登记。

## 2 类型错误（6 处已落地）
判据：PDB 该偏移为 `float`，二进制以 x87 浮点指令访存，而注解为 `int`（4B 同尺寸，改类型不改布局）。

| 类 | 偏移 | 原类型 | 新类型 | 二进制站点 | PDB |
|---|---|---:|---|---|---|
| ScreenEffect | 0xc | int | float（sizeof 4→4） | `0x403ae9: d8 46 0c fadd DWORD PTR [esi+0xc]` | float m_life |
| tagUITask | 0x1c | int | float（sizeof 4→4） | `0x413460: d8 4e 1c fmul DWORD PTR [esi+0x1c]` | float fExpectStartTime |
| UIProgressBar | 0x70 | int | float（sizeof 4→4） | `0x440595: d8 4e 70 fmul DWORD PTR [esi+0x70]` | float m_radius |
| UIProgressBar | 0x84 | int | float（sizeof 4→4） | `0x43fccc: d8 a1 84 00 00 00 fsub DWORD PTR [ecx+0x84]` | float m_step |
| RoleCamera | 0x1b0 | int | float（sizeof 4→4） | `0x50e230: d9 80 b0 01 00 00 fld DWORD PTR [eax+0x1b0]` | float m_dist |
| UIStaticEX | 0xa8 | int | float（sizeof 4→4） | `0x414cb4: d8 a6 a8 00 00 00 fsub DWORD PTR [esi+0xa8]` | float m_rotdir |

落地：只改 JSON `type`，补 `source`/`name_note`/`evidence_level=A`；前后 sizeof 均 4B。

## 3 隐藏成员（3 处，转 A 类输入）
判据：PDB 在填充区有具名字段且二进制有写站，而我方为 `_gap_`。

| 类 | 偏移 | 字节 | PDB 字段 | 站点 | 处置 | 计入30 |
|---|---:|---:|---|---|---|---|
| UIGameFrm | 0x4c | 64 | `unsigned int[16] m_bigMapElement` | `_disasm_cache.txt:941 0x401887: 89 48 4c` | #337 已补，证明该桶存在 | 不计入（桶③例证） |
| UIGameFrm | 0x8c | 16 | `unsigned char[16] m_newbigmap` | `:3520 0x40348e: 89 82 8c 00 00 00` | #337 已补 | 不计入（桶③例证） |
| GRPinput | 0x176 | 2 | `unsigned char[256] m_keyRaw`（PDB 0x176；我方数组在 0x178、留 2B 洞） | `:343899 0x5094bd: 88 9a 76 01 00 00 mov BYTE PTR [edx+0x176],bl` | 差 2B，另开卡核对 | 不计入（桶③例证） |

## 4 复跑命令与零命中证据
```bash
cd /home/peng/workspace/PAL3Decomp
# 按类归属统计 [reg+gapOff] 命中（三例输出 0 即真填充）
# 命中统计：读 function_identity.json 建 (va..va+size,ann_class) 区间，再对 _disasm_cache.txt 每条 [reg+0xNN] 归到类；完整内联脚本见 thread seq1
python3 tools/run_apply_export_idalib.py
python3 pipeline/cli.py check
python3 pipeline/cli.py codegen all --skip-probe
python3 pipeline/probe_compile.py all
python3 -c "import json;c=json.load(open('data/status/probe_census.json'));s=c['s2'];print(c['generated_at'],s['ok'],s['fail_own'],sum(len(u.get('errors',[])) for u in s['results']))"
```
输出：`Actor 0x1 0`、`ARC_ArcBrief 0x49 0`、`CCBControl 0x14 0`；census `2026-12-03T06:15:12 182 47 451`。
## 4.1 附录：24 行真填充逐行 0 命中

同一脚本对 §1 全部 24 行输出（类/偏移→命中数）：

```
`ARC_ArcBrief` +0x49 -> 0
`ARC_ArcHeader` +0x5 -> 0
`ARC_ArcMsic` +0x1 -> 0
`ARC_ComboAttack` +0x25 -> 0
`ARC_FightItem` +0x2 -> 0
`ARC_FightSkill` +0x2 -> 0
`ARC_PlayerAtt` +0x42 -> 0
`ARC_PlayerMgrInfo` +0x1 -> 0
`Actor` +0x1 -> 0
`ArcBrief` +0x4 -> 0
`ArcHeader` +0x5 -> 0
`ArcLocale` +0x14 -> 0
`ArcLocaleRole` +0x1 -> 0
`ArcMsic` +0x2 -> 0
`ArcSceneMonster` +0x2 -> 0
`ArraySlots` +0x0 -> 0
`ArtistPlugIn` +0x20 -> 0
`BOSSHURT` +0x6 -> 0
`C2DSpark` +0x5819 -> 0
`CCBCamControl` +0x68 -> 0
`CCBControl` +0x14 -> 0
`CCBFiveNimbusWindow` +0x9 -> 0
`CCBMagicWindow` +0x80 -> 0
`CCBPanelSlot` +0x50 -> 0
```

## 5 未决
- `GRPinput 0x176/0x178` 偏移差 2B 需核对（PDB PAL3A 与 PAL3 可能不同）。
- 另 21 处 float/int 错配已登记为下一批输入，本批只落 6 处。
- `CCBMagicWindow +0x80`（56B）、`CCBPanelSlot +0x50`（12B）属大洞，不能仅凭 0 访问判死，需数组边界证据。
