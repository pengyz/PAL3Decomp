# 全局语义化第 3 批：地址后缀名 81–120 名（2026-12-06）

## 0. 口径与命令

- 排序基准：`globals.json` 中名字匹配 `_[0-9A-Fa-f]{5,8}$` 的条目，按 `asm/pal3/decomp/*.json` 的 `decompiled_c` 出现次数降序；同分按名字升序。取第 81–120 名。
- 复跑：见 §5。
- 本批落 20 条（A10 + B10），C20 不落名。`globals.json` 改动 `+25/−26`（20 个 `name` 行，其余为相邻行缩进），无整文件重排。
- 后缀数：**1868 → 1848**（−20）。
- `check`：`2026-12-06 05:56:42`，`0 new errors + 17 frozen(advisory), 64 warnings — PASS`；`N28` 警告 384 条不属 globals（是 struct 成员 `_todo_`），本批未触碰。

## 1. 40 条分档表

| # | 现名 | 引用 | 档 | 处置/新名 |
|---|------|------|----|-----------|
| 81 | byte_17A994E | 5 | B | `g_bPartySetupDialogActive` |
| 82 | byte_17AC6DC | 5 | C | MessageBox 文本，字面量池 |
| 83 | byte_5D87F0 | 5 | B | `g_bUIWndVisibleState` |
| 84 | byte_5D8A3C | 5 | C | sprintf 源字符串 |
| 85 | byte_8AC5D8 | 5 | C | 路径/缓冲区基址（`[1552]` 被当 float 写） |
| 86 | byte_A00215 | 5 | C | 仅取址传参，无类型化访问 |
| 87 | byte_A00606 | 5 | C | 仅取址/比较，无类型化访问 |
| 88 | byte_C11748 | 5 | A | `g_bViewFadeActive` |
| 89 | dbl_1895070 | 5 | A | `g_dLastFrameTime` |
| 90 | dword_5DB9B8 | 5 | B | `g_szIniLineBuffer` |
| 91 | dword_C10D40 | 5 | A | `g_nRoleFollowDelayFrames` |
| 92 | dword_C11720 | 5 | B | `g_szFoundFileName` |
| 93 | dword_D8C17C | 5 | A | `g_fRoleRotationStepDivisor` |
| 94 | dword_D8C348 | 5 | A | `g_scriptInstanceArray` |
| 95 | dword_DC363C | 5 | C | UI 文本缓冲区 |
| 96 | dword_DCD13C | 5 | C | 文本缓冲区（lstrcat） |
| 97 | dword_DCDD3C | 5 | C | tooltip 文本缓冲区 |
| 98 | dword_DCF53C | 5 | C | UI 文本缓冲区 |
| 99 | dword_DD443C | 5 | C | UI 文本缓冲区 |
| 100 | flt_C10D44 | 5 | A | `g_fRoleMoveSubModeThreshold` |
| 101 | g_nActor_BFDBAC | 5 | A | `g_dSceneTransitionTimer` |
| 102 | g_nActor_DE5F9C | 5 | B | `g_nSwordTransitionMode` |
| 103 | g_nRenderTarget2_DE8DF8 | 5 | B | `g_fSceneRoleTransitionProgress` |
| 104 | g_pRenderEffect_1895050 | 5 | A | `g_pUINotRenderEffect` |
| 105 | g_pRenderEffect_189505C | 5 | A | `g_pUIParticleRenderEffect` |
| 106 | g_pRenderEffect_1895060 | 5 | A | `g_pUIAlphaRenderEffect` |
| 107 | asc_5E2A38 | 4 | C | 字符串常量 |
| 108 | asc_5E2A3C | 4 | C | 字符串常量 |
| 109 | byte_17A9925 | 4 | B | `g_bEditorMainDialogActive` |
| 110 | byte_17A9930 | 4 | B | `g_bEffectChainActive` |
| 111 | byte_17A9934 | 4 | B | `g_bCombatDialogActive` |
| 112 | byte_17A9937 | 4 | B | `g_bSettingsDialogActive` |
| 113 | byte_17ABD00 | 4 | C | sprintf 目标缓冲区 |
| 114 | byte_17ABE00 | 4 | C | sprintf 目标缓冲区 |
| 115 | byte_17ACB08 | 4 | C | sprintf 目标缓冲区 |
| 116 | byte_5D89B0 | 4 | C | 格式串/缓冲区 |
| 117 | byte_A00401 | 4 | C | 仅取址传参 |
| 118 | byte_A00427 | 4 | C | 仅取址/与 lParam 比较 |
| 119 | byte_A00700 | 4 | C | 仅取址传参 |
| 120 | byte_A00709 | 4 | C | 仅取址/与 lParam 比较 |

## 2. A 档的 ≥2 条访问指令原文

1. `0x00C11748 g_bViewFadeActive`
   - `0x004373C0  C6 05 48 17 C1 00 01  mov BYTE PTR ds:0xc11748,0x1`（`PalScript::Op_FadeIn`）
   - `0x00533084  C6 05 48 17 C1 00 00  mov BYTE PTR ds:0xc11748,0x0`（`PAL3::CheckViewCollision`）
2. `0x01895070 g_dLastFrameTime`
   - `0x00541CCF  DD 1D 70 50 89 01  fstp QWORD PTR ds:0x1895070`
   - `0x00541B74  DC 25 70 50 89 01  fsub QWORD PTR ds:0x1895070`
3. `0x00C10D40 g_nRoleFollowDelayFrames`
   - `0x00419B21  A3 40 0D C1 00  mov ds:0xc10d40,eax`
   - `0x00419B93  DB 05 40 0D C1 00  fild DWORD PTR ds:0xc10d40`
4. `0x00C10D44 g_fRoleMoveSubModeThreshold`
   - `0x0041677C  D9 1D 44 0D C1 00  fstp DWORD PTR ds:0xc10d44`
   - `0x00416870  D8 1D 44 0D C1 00  fcomp DWORD PTR ds:0xc10d44`
5. `0x00D8C17C g_fRoleRotationStepDivisor`
   - `0x0042C8F5  A3 7C C1 D8 00  mov ds:0xd8c17c,eax`
   - `0x0042EFED  D8 35 7C C1 D8 00  fdiv DWORD PTR ds:0xd8c17c`
6. `0x00D8C348 g_scriptInstanceArray`
   - `0x004328B0  B9 48 C3 D8 00  mov ecx,0xd8c348`
   - `0x0043426D  A1 48 C3 D8 00  mov eax,ds:0xd8c348`
7. `0x00BFDBAC g_dSceneTransitionTimer`
   - `0x00538061  89 15 AC DB BF 00  mov ds:0xbfdbac,edx`
   - `0x0040C3E2  D9 05 AC DB BF 00  fld DWORD PTR ds:0xbfdbac`
8. `0x01895050 g_pUINotRenderEffect`
   - `0x0053FF31  A3 50 50 89 01  mov ds:0x1895050,eax`
   - `0x00540004  8B 0D 50 50 89 01  mov ecx,DWORD PTR ds:0x1895050`
9. `0x0189505C g_pUIParticleRenderEffect`
   - `0x0053FF71  A3 5C 50 89 01  mov ds:0x189505c,eax`
   - `0x0053FFE0  8B 0D 5C 50 89 01  mov ecx,DWORD PTR ds:0x189505c`
10. `0x01895060 g_pUIAlphaRenderEffect`
   - `0x0053FF81  A3 60 50 89 01  mov ds:0x1895060,eax`
   - `0x00540028  8B 0D 60 50 89 01  mov ecx,DWORD PTR ds:0x1895060`

效果三类依据 `Parent_Data::NewEffect`（`0x0053FEC0`）按 shader 名创建：

- `1895050 ← aGfxscriptUiNot`
- `189505C ← aGfxscriptUiPar`
- `1895060 ← aGfxscriptUiAlp`

## 3. B 档依据（落名但不升级 A）

- 5 个 UI 状态字节：`17A994E` 由 `PartySetupDialogProc` 置 1、`UpdateAnimation` 读；`17A9925` 由 `DlgProcEditorMain` 置 1、`UpdateDisplay` 读；`17A9930` 由 `CreateEffectChain` 置 1、`ResetAllSlots` 读；`17A9934` 由 `CombatDialogProc` 置 1、`UpdateAnimation` 读；`17A9937` 由 `SettingsDialogProc` 置 1、`UpdateAnimation` 读。
- `5D87F0`：`CCBUICtrl::StepFrame` 复制到 UIWnd `+0x86`，`DlgProcEditorMain` 当 bool 读。
- `DE5F9C`：`SwordUI` ctor 清零、`Actor::DoSceneTransition` 写 `v79`、`SwordUI::RenderSword` 与 `v5[3]` 比较。
- `DE8DF8`：`RenderTarget2::SceneRoleCallback` 写初值并参与 `gbVec3D::Normalize((gbVec3D*)&...)`。
- `5DB9B8`：`CIniFile::ReadLine/WriteLine` 共用行缓冲区。
- `C11720`：`CCBUICtrl::LoadSceneByIndex` 用 `strcpy` 从 `FindFileData.cFileName` 写入。

## 4. C 档判据

C 档 20 条满足其一：①作为 `sprintf/MessageBox/lstrcat` 的字符串或缓冲区（`17AC6DC/5D8A3C/DC363C/DCD13C/DCDD3C/DCF53C/DD443C/17ABD00/17ABE00/17ACB08/5D89B0/asc_5E2A38/asc_5E2A3C`）；②仅取址传参或与 lParam 比较、无类型化读写（`A00215/A00606/A00401/A00427/A00700/A00709`）；③路径缓冲区兼 float 视图，语义不唯一（`8AC5D8`）。均不落名。

## 5. 复跑命令

```bash
python3 pipeline/cli.py check
python3 - <<'PY'
import json,re,glob,collections
g=json.load(open('data/annotations/globals.json')); ents=g.get('globals',g)
rows=[(v.get('name') or k,k) for k,v in ents.items()] if isinstance(ents,dict) else [(v.get('name'),v.get('address')) for v in ents]
pat=re.compile(r'_[0-9A-Fa-f]{5,8}$')
cnt=collections.Counter()
for f in glob.glob('asm/pal3/decomp/*.json'):
    s=json.load(open(f)).get('decompiled_c','')
    for n,_ in rows:
        if pat.search(n) and n in s: cnt[n]+=s.count(n)
top=sorted(cnt.items(), key=lambda x:(-x[1],x[0]))
print('suffix now', sum(bool(pat.search(n)) for n,_ in rows), 'nonzero', len(top))
for i,(n,c) in enumerate(top[80:120],81): print(i,n,c)
PY
```

## 6. 边界

- 只改 `data/annotations/globals.json` 的 `name`，未改 `type`/地址/source。
- 未触碰 pipeline/tests/structs；未跑 waive。
- 读数沿用当前 `probe_census`（`2026-12-06T05:34:30`，229/195/34，sum120）；名称改动不改变生成语义，未另行 codegen。
