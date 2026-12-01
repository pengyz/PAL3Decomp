# UISceneMap 尺寸逐字段核实（#120，零落地）

> 任务：尺寸修正⑤前置。结论先行：**证据不足·暂不改**。当前注解 `binary_size=1012`；PDB(PAL3A) `size=1208`，差 196B 可逐项解释（20+160+8+8），但**没有 PAL3 侧独立的 sizeof 见证**，且两处内联间距互相矛盾（CG_UI 支持 1208、UISceneFrm 支持 1012）。本卡不落地，单列阻断待裁。

## 0 摘要

| 项 | 值 | 依据 |
|---|---|---|
| 当前注解 size | 1012 | `data/annotations/structs/UISceneMap.json`（HEAD，读取于 18:57:44） |
| PDB(PAL3A) size | 1208 | `data/pdb/pdb_v2_export.json`，11 个 data_members |
| 差值 | 196B | 20(缺失前缀)+160(m_addin)+8(UIStatic 152→160)+8(UIStaticEX 184→192) |
| 独立 sizeof 见证 | **无** | 无 `operator new(≈1208)` 与 UISceneMap ctor 相邻的指令；0x4B8 全部落在 UIListBox 链 |
| 内联间距 | 1208 vs 1012 vs 1108 | CG_UI / UISceneFrm / UIGameFrm 三处，均 annotation/unverified |
| 结论 | 证据不足·暂不改 | 类身份与内联间距两处需先裁 |

## 1 口径与现场漂移

- 读取顺序：18:55 前后读到 `size=1020`、成员 `0x44/0x19c/0x23c/0x2f4/0x3b4/0x3f8`；18:57:44 再读为 `size=1012`、成员 `0x44/0x19c/0x234/0x2ec/0x3ac/0x3f0`。文件 mtime 为 `2026-11-29 18:54:56`，`git status` 对该文件无 M（当前内容=HEAD 1012）。
- 结论：本报告以 **1012/HEAD** 为基线；1020 是读取期间观察到的并发快照，不参与结论。文档内所有数字均为 1012 基线复算。

## 2 当前注解 vs PDB：对照

当前注解（6 成员）：`m_probe@0x44(UIButton)`、`m_base@0x19c(UIStatic)`、`m_compass@0x234(UIStaticEX)`、`m_mapbk@0x2ec(UIStaticFlex)`、`m_icons@0x3ac(UITextureArray)`、`m_state@0x3f0(int)`，size=1012。

PDB(PAL3A，11 成员)：`m_bLeft@68`、`m_bPlayer@69`、`m_lastZ@72`、`m_lastLookAt@76(gbVec3D)`、`m_probe@88(UIButton)`、`m_base@432(UIStatic)`、`m_addin@592(UIStatic)`、`m_compass@752(UIStaticEX)`、`m_mapbk@944(UIStaticFlex)`、`m_icons@1136(UITextureArray)`、`m_state@1204(int)`，size=1208。

### 2.1 差值逐项闭合（1012 → 1208，+196）

| # | 项 | 字节 | 偏移（PDB） | 说明 |
|---|---|---|---|---|
| 1 | 缺失前缀 m_bLeft/m_bPlayer/m_lastZ/m_lastLookAt | 20 | 68..88 | 当前注解 m_probe 从 0x44 起；PDB 前缀到 88 后 m_probe 才从 88 起 |
| 2 | 缺失成员 m_addin(UIStatic) | 160 | 592 | PDB 在 m_base(432) 与 m_compass(752) 之间；当前注解 m_base(412) 后直接 m_compass(564) |
| 3 | UIStatic 尺寸欠报 152→160 | 8 | — | 当前注解 m_base→m_compass 间距 152（564−412），与 UIStatic 现行 160 不符 |
| 4 | UIStaticEX 尺寸欠报 184→192 | 8 | — | 当前注解 m_compass→m_mapbk 间距 184（748−564），PDB 为 192（944−752） |

算术：`1012 + 20 + 160 + 8 + 8 = 1208`（`1208-1012=196=0xC4`）。

### 2.2 逐成员判据状态

| 成员 | 目标偏移 | 判据 | 状态 |
|---|---|---|---|
| m_bLeft/m_bPlayer/m_lastZ/m_lastLookAt | 68/69/72/76 | 仅 PDB 与差值算式；PAL3 无类内指令 | 证据不足 |
| m_probe | 88 | 当前注解 0x44 与 PDB 88 冲突，无机器码定锚 | 证据不足 |
| m_base | 432 | 同上；UIStatic 尺寸 160 有 #116 结论 | 算术闭合，非机器码 |
| m_addin | 592 | 仅 PDB；PAL3 未见该字段的构造/访问 | 证据不足 |
| m_compass | 752 | 仅 PDB；间距差 8 与 UIStaticEX 欠报一致 | 算术闭合，非机器码 |
| m_mapbk | 944 | 同上 | 算术闭合，非机器码 |
| m_icons | 1136 | 同上 | 算术闭合，非机器码 |
| m_state | 1204 | 同上 | 算术闭合，非机器码 |

> 说明：上表「算术闭合」只是**注解内部间距 + PDB 尺寸**的自洽，不是 PAL3 二进制见证；按本仓证据纪律不得据此落地。

## 3 机器码见证与限制（本节是「为什么不能判 1208」的核心）

1. **0x4B8(=1208) 的 operator new 只与 UIListBox 链相邻**
   ```
   425051: push 4B8h ; Size
           call ??2@YAPAXI@Z
           mov  ecx, eax
           call sub_43DFC0      ; #117 已核 UIListBox 链 ctor
   ```
   同形态在 `425905`、`426872` 重复；全 .text 未见 `new(≈1208)` 后紧跟 UISceneMap ctor。

2. **identity 标为 UISceneMap ctor 的 0x44FFE0，其对象只有 232B**
   ```
   123165: loc_44F96D:
   123165: push 0E8h ; jumptable 0044F8F6 case 15
   123167: call ??2@YAPAXI@Z
   123173: mov  ecx, eax
   123175: call sub_44FFE0
   ```
   0x44FFE0 体（`123796-123849`）只做：call sub_43DCD0（基类/UIListBox ctor）、`lea ecx,[esi+4Ch]; call sub_4422E0`、写 `[esi],off_56B0B4`、写 `[esi+8]` 颜色；dtor 0x450090 只销毁 `+0x4C` 并写同一 vtable。**这与注解字段最远到 0x3F0/1208 直接矛盾** ⇒ 该 identity 归属可疑，不能当 UISceneMap 尺寸见证。

3. **identity 标为 UISceneMap::Init 的 0x450DC0 实际是构造形态，构造到 0x448**
   ```
   125403: sub_450DC0:
           lea ecx,[esi+50h]  ; call sub_444F60
           lea ecx,[esi+110h] ; call sub_43A160
           lea ecx,[esi+1B4h] ; call sub_443380
           lea ecx,[esi+250h] ; call sub_452FD0
           lea ecx,[esi+2B8h] ; call sub_4422E0
           lea ecx,[esi+350h] ; call sub_43F7F0
           mov [esi],offset off_56B14C
           mov [esi+48h],offset off_56B140
           mov dword ptr [esi+448h],0
           retn
   ```
   规模约 0x44C=1100（UIGameFrm 的 +0xF40 字节占位按 1108 留白）。但 `off_56B14C/off_56B140` **不被任何注解类 vtables 拥有**；该函数与 0x44FFE0 是两个不同的类，identity 都挂在 UISceneMap 名下，互相矛盾。

4. **两处内联间距互斥**
   - `CG_UI.m_SceneMap@0x4eb0 → m_Exit@0x5368` = `0x4B8=1208`；
   - `UISceneFrm.m_map@0x48 → m_face@0x43c` = `0x3F4=1012`；
   - 两处端点偏移均为 annotation/unverified；`original/PAL3.exe.asm` 中无 `4EB0h`/`5368h` 字面引用（grep rc=1），无法用机器码打破平局。

## 4 内联影响面

| 类 | 成员 | 偏移 | 下一成员 | 间距 | 若 UISceneMap 改成 1208 |
|---|---|---|---|---|---|
| CG_UI | m_SceneMap | 0x4eb0 | m_Exit@0x5368 | 1208 | 不变（间距已按1208） |
| UISceneFrm | m_map | 0x48 | m_face@0x43c | 1012 | m_face 需 +196 → 0x4c8(1280) |
| UIGameFrm | m_SceneMap | 0xf40 | m_pDialog@0x1394 | 1108 | 字节占位 unsigned char[1108]，非类型化；若其实是同一类，又给出第三候选 |

结论：`UISceneMap` 是否被按值内联——CG_UI/UISceneFrm 是类型化内联但偏移未证；UIGameFrm 是字节占位（无类型），三者不能同时成立。

## 5 结论与阻断

**判定：证据不足·暂不改。**

阻断项（交 lead 拍板，不自行合并方案）：
1. **类身份待裁**：`0x44FFE0/0x450090`（232B，vtable 0x56B0B4）与 `0x450DC0/0x450EB0`（~1100B，vtable 0x56B14C）哪一组才是 UISceneMap 的真 ctor/dtor。identity 与注解 vtable 互相矛盾。
2. **内联间距待裁**：CG_UI 支持 1208、UISceneFrm 支持 1012，二者都无机器码端点见证。

若裁为 CG_UI 语义（1208）：落地动作=UISceneMap size 1208 + 补前缀20 + m_addin160 + UIStatic/EX 各+8，且 **UISceneFrm.m_face 0x43c→0x4c8**；CG_UI 不动。
若裁为 232B 那组：现有大字段注解全部错位，属重写级改动，不在本批。

## 6 复现命令（均已原样执行）

```bash
# 1) 当前注解
python3 -c "import json;d=json.load(open('data/annotations/structs/UISceneMap.json'));print(d['binary_size']);print([(k,v['name'],v['type']) for k,v in d['known_members'].items()])"
# 输出：1012 / [('0x44','m_probe','UIButton'),('0x19c','m_base','UIStatic'),('0x234','m_compass','UIStaticEX'),('0x2ec','m_mapbk','UIStaticFlex'),('0x3ac','m_icons','UITextureArray'),('0x3f0','m_state','int')]

# 2) 差值
python3 -c "print(1208-1012, hex(1208-1012), 20+160+8+8)"
# 输出：196 0xc4 196

# 3) identity 三行
python3 -c "import json;rows=json.load(open('asm/pal3/function_identity.json'))['rows'];[print(r['va'],r['size'],r['ann_class'],r['ann_kind']) for r in rows if r['va'].lower() in ('0x0044ffe0','0x00450090','0x00450dc0')]"
# 输出：0x0044ffe0 142 UISceneMap ctor / 0x00450090 82 UISceneMap complete_dtor / 0x00450dc0 197 UISceneMap method

# 4) 232B 分配点
sed -n '123160,123177p' original/PAL3.exe.asm
# 输出含：push 0E8h ; call ??2@YAPAXI@Z ; call sub_44FFE0

# 5) 0x4eb0/0x5368 字面引用（应为0）
grep -in '4eb0h\|5368h' original/PAL3.exe.asm
# 输出：空；rc=1

# 6) 零落地
git status --porcelain -- data/annotations pal3/src
# 输出：仅 `?? data/annotations/archive/gbBinkVideo_retired_20261125.json`（非本卡）
```

## 7 与 #116~#119 的边界

- 未改 UIStatic(#116)、UIListBox(#117)、MUIDialog(#118)、CG_UI(#119)；本卡只新增两个产物。
- 发现冲突即本卡阻断 2（CG_UI/UISceneFrm 间距互斥），**不自行合并**，交 lead 裁决。
- C10 预估：本卡零落地，当前 0；若落地 1208，至少 UISceneFrm.m_face 一处 +196 移动，C10 条数须在落地轮回测，本卡不填 0 冒充。

## 8 checklist 回执

1. 对照与差值算式：§2（1012 vs 1208，196=20+160+8+8，逐组件带偏移）。
2. 逐字段判据：§2.2（6 成员全部「证据不足/算术闭合非机器码」；缺失探针=真 ctor 身份、1208 allocation site）。
3. 内联影响面：§4（CG_UI 1208 / UISceneFrm 1012 / UIGameFrm 1108）。
4. 零落地：§6 命令6（annotations/pal3/src 无 M；未跑管线）。
5. 与 #116~#119 边界：§7（无重叠；冲突单列阻断）。
