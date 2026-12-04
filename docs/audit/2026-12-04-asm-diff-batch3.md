# V5 asm-diff 第三批：4 个 ok 单元的 diff 归因

## 0. 复跑命令

```bash
# 生成侧（现场 CL /FAcs，产物 /tmp/asm414）
CL=/home/peng/workspace/PAL3Decomp/tools/vc6/Bin/CL.EXE
# （完整命令见 §5）
python3 /tmp/asm_v5_414.py --cod /tmp/asm414/CCBAI.cod data/status/asm_truth/CCBAI.json
```

## 1. 四单元四数与指令总数

| 单元 | same | reloc_only | diff | missing | truth 函数 | truth 指令 | 生成指令 |
|---|---:|---:|---:|---:|---:|---:|---:|
| CCBFiveNimbusWindow | 0 | 6 | 12 | 0 | 18 | 587 | 619 |
| CCBAI | 0 | 2 | 43 | 0 | 45 | 4961 | 4930 |
| CCBUIPanel | 0 | 4 | 18 | 0 | 23 | 4289 | 3835 |
| UIWnd | 2 | 3 | 11 | 0 | 16 | 401 | 394 |

> CCBUIPanel truth 文件 4331 条含 42 条 excluded（尾调用），与生成对比的函数指令为 4289。V5 工具与 COD/truth JSON 均在 `data/status/asm_diff_batch3/`。

## 2. 全部 diff 逐条表（地址 | 反汇编 | C++ 源行 | 归因）

| # | 单元 | 函数 | 地址 | truth 首差指令 | 生成同位置 | C++ 源行 | 归因 |
|---:|---|---|---|---|---|---|---|
| 1 | CCBFiveNimbusWindow | `?CreateScriptAndCamera@CCBFiveNimbusWindow@@QAEPAHHH@Z` | `0x00439740` | `push @ADDR` | `push -1` | pal3/src/Misc/CCBFiveNimbusWindow.cpp:24 `int *CCBFiveNimbusWindow::CreateScriptAndCamera(int id, int parent)` | lvar/SEH |
| 2 | CCBFiveNimbusWindow | `?SetFloatParam@CCBFiveNimbusWindow@@QAEHM@Z` | `0x0043A070` | `mov eax,dword ptr [esp+4]` | `mov eax,dword ptr [esp+@ADDR]` | pal3/src/Misc/CCBFiveNimbusWindow.cpp:49 `int result; // eax` | 生成器(表达式序) |
| 3 | CCBFiveNimbusWindow | `?CalcHitAngle@CCBFiveNimbusWindow@@QAEHH@Z` | `0x0043FD20` | `mov eax,dword ptr [esp+4]` | `mov edx,dword ptr [esp+@ADDR]` | pal3/src/Misc/CCBFiveNimbusWindow.cpp:63 `int result; // eax` | 生成器(指令选择) |
| 4 | CCBFiveNimbusWindow | `?UpdateDisplay@CCBFiveNimbusWindow@@QAEHXZ` | `0x00443AF0` | `push ecx` | `mov dl,byte ptr [ecx+140]` | pal3/src/Misc/CCBFiveNimbusWindow.cpp:91 `int result; // eax` | 生成器(栈帧) |
| 5 | CCBFiveNimbusWindow | `?IsHitLeft@CCBFiveNimbusWindow@@QAE_NM@Z` | `0x00443BA0` | `fld dword ptr [esp+4]` | `sub esp,8` | pal3/src/Misc/CCBFiveNimbusWindow.cpp:141 `bool CCBFiveNimbusWindow::IsHitLeft(float fVal)` | 生成器(表达式序) |
| 6 | CCBFiveNimbusWindow | `?IsAboveThreshold@CCBFiveNimbusWindow@@QAE_NM@Z` | `0x00443BF0` | `fld dword ptr [esp+4]` | `fild dword ptr [ecx+76]` | pal3/src/Misc/CCBFiveNimbusWindow.cpp:152 `return (double)(int)this->pCtrlButton[1] > fVal * *(float *)&this->m_state[4] * *(float *)` | 生成器(表达式序) |
| 7 | CCBFiveNimbusWindow | `?IsHitRight@CCBFiveNimbusWindow@@QAE_NM@Z` | `0x00443C20` | `fld dword ptr [esp+4]` | `sub esp,8` | pal3/src/Misc/CCBFiveNimbusWindow.cpp:157 `bool CCBFiveNimbusWindow::IsHitRight(float fVal)` | 生成器(表达式序) |
| 8 | CCBFiveNimbusWindow | `?IsHitBottom@CCBFiveNimbusWindow@@QAE_NM@Z` | `0x00443C70` | `fld dword ptr [esp+4]` | `fild dword ptr [ecx+80]` | pal3/src/Misc/CCBFiveNimbusWindow.cpp:165 `return (double)(int)this->pCtrlButton[2] > fVal * *(float *)&this->m_state[4] * *(float *)` | 生成器(表达式序) |
| 9 | CCBFiveNimbusWindow | `??1CCBFiveNimbusWindow@@UAE@XZ` | `0x00519B60` | `push @ADDR` | `push -1` | pal3/src/Misc/CCBFiveNimbusWindow.cpp:170 `CCBFiveNimbusWindow::~CCBFiveNimbusWindow()` | lvar/SEH |
| 10 | CCBFiveNimbusWindow | `?HideAll@CCBFiveNimbusWindow@@UAEXXZ` | `0x00519F50` | `push ebx` | `push ecx` | pal3/src/Misc/CCBFiveNimbusWindow.cpp:176 `void CCBFiveNimbusWindow::HideAll()` | 生成器(指令选择) |
| 11 | CCBFiveNimbusWindow | `?OnMessage@CCBFiveNimbusWindow@@UAEHHIH@Z` | `0x00519FE1` | `mov ebx,dword ptr [esp+16]` | `mov ebx,dword ptr [esp+@ADDR]` | pal3/src/Misc/CCBFiveNimbusWindow.cpp:233 `int CCBFiveNimbusWindow::OnMessage(int a2, unsigned int nVal, int nVal2)` | 生成器(指令选择) |
| 12 | CCBFiveNimbusWindow | `?UpdateAnimation@CCBFiveNimbusWindow@@QAEDH@Z` | `0x0052E2F9` | `mov al,byte ptr [esi+152]` | `mov al,byte ptr [esi+152]` | pal3/src/Misc/CCBFiveNimbusWindow.cpp:279 `char CCBFiveNimbusWindow::UpdateAnimation(int nVal)` | 生成器(指令选择) |
| 13 | CCBAI | `?GetTargetRole@CCBAI@@QAEPAXPAX@Z` | `0x0040CFE0` | `mov eax,dword ptr [esp+8]` | `mov eax,dword ptr [esp+@ADDR]` | pal3/src/Combat/CCBAI.cpp:25 `_DWORD *v2; // edx` | 生成器(指令选择) |
| 14 | CCBAI | `??0CCBAI@@QAE@XZ` | `0x004D6FF0` | `mov eax,@ADDR` | `mov eax,ecx` | pal3/src/Combat/CCBAI.cpp:38 `CCBAI::CCBAI()` | 生成器(指令选择) |
| 15 | CCBAI | `?Reset@CCBAI@@QAEXXZ` | `0x004D7040` | `mov eax,@ADDR` | `mov eax,573` | pal3/src/Combat/CCBAI.cpp:56 `dword_17A89D8 = 573;` | 生成器(指令选择) |
| 16 | CCBAI | `?Init@CCBAI@@QAE_NXZ` | `0x004D70C0` | `push esi` | `push ebx` | pal3/src/Combat/CCBAI.cpp:73 `bool CCBAI::Init()` | 生成器(指令选择) |
| 17 | CCBAI | `?Update@CCBAI@@QAEHXZ` | `0x004D7100` | `push esi` | `push ecx` | pal3/src/Combat/CCBAI.cpp:84 `BOOL CCBAI::Update()` | 生成器(指令选择) |
| 18 | CCBAI | `?Render@CCBAI@@QAEXH@Z` | `0x004D7120` | `push ebx` | `push esi` | pal3/src/Combat/CCBAI.cpp:94 `void CCBAI::Render(int nVal)` | 生成器(指令选择) |
| 19 | CCBAI | `?HandleEnemyWell@CCBAI@@QAE_NH@Z` | `0x004D7820` | `push ebp` | `sub esp,16` | pal3/src/Combat/CCBAI.cpp:316 `bool CCBAI::HandleEnemyWell(int nRoleIndex)` | 生成器(栈帧) |
| 20 | CCBAI | `?HandleEnemyWeak@CCBAI@@QAE_NH@Z` | `0x004D7EF0` | `push ebp` | `sub esp,16` | pal3/src/Combat/CCBAI.cpp:533 `bool CCBAI::HandleEnemyWeak(int nRoleIndex)` | 生成器(栈帧) |
| 21 | CCBAI | `?ChooseRandomAction@CCBAI@@QAEXH@Z` | `0x004D8583` | `push esi` | `push esi` | pal3/src/Combat/CCBAI.cpp:740 `void CCBAI::ChooseRandomAction(int nSelfIdx)` | 生成器(指令选择) |
| 22 | CCBAI | `?HandleEnemyChaos@CCBAI@@QAE_NH@Z` | `0x004D86D3` | `push edi` | `push edi` | pal3/src/Combat/CCBAI.cpp:782 `bool CCBAI::HandleEnemyChaos(int nRoleIndex)` | 生成器(指令选择) |
| 23 | CCBAI | `?HandleFriendAction@CCBAI@@QAE_NH@Z` | `0x004D8760` | `push ebp` | `sub esp,12` | pal3/src/Combat/CCBAI.cpp:811 `bool CCBAI::HandleFriendAction(int nRoleIndex)` | 生成器(栈帧) |
| 24 | CCBAI | `?HandleFriendNegative@CCBAI@@QAE_NH@Z` | `0x004D8AF3` | `push ebp` | `push ebp` | pal3/src/Combat/CCBAI.cpp:929 `bool CCBAI::HandleFriendNegative(int nRoleIndex)` | 生成器(指令选择) |
| 25 | CCBAI | `?HandleFriendAffirmative@CCBAI@@QAE_NHD@Z` | `0x004D8F20` | `push ebp` | `sub esp,64` | pal3/src/Combat/CCBAI.cpp:1087 `bool CCBAI::HandleFriendAffirmative(int nRoleIndex, char pData)` | 生成器(栈帧) |
| 26 | CCBAI | `?HandlePlayerNormalAttack@CCBAI@@QAE_NHH@Z` | `0x004D9132` | `mov esi,dword ptr [esp+16]` | `mov esi,dword ptr [esp+@ADDR]` | pal3/src/Combat/CCBAI.cpp:1205 `bool CCBAI::HandlePlayerNormalAttack(int nRoleIndex, int bPlayerCmd)` | 生成器(指令选择) |
| 27 | CCBAI | `?RepeatPlayerLastOperation@CCBAI@@QAEPAXXZ` | `0x004D9360` | `mov eax,@ADDR` | `mov eax,offset flat:@ADDR` | pal3/src/Combat/CCBAI.cpp:1322 `void *result; // eax` | 生成器(指令选择) |
| 28 | CCBAI | `?FillAllDemandSatisfy@CCBAI@@QAEXXZ` | `0x004D93D0` | `sub esp,8` | `sub esp,16` | pal3/src/Combat/CCBAI.cpp:1370 `void CCBAI::FillAllDemandSatisfy()` | 生成器(栈帧) |
| 29 | CCBAI | `?DemandThreadTracer@CCBAI@@QAEXXZ` | `0x004D94F0` | `sub esp,8` | `push ebx` | pal3/src/Combat/CCBAI.cpp:1451 `void CCBAI::DemandThreadTracer()` | 生成器(栈帧) |
| 30 | CCBAI | `?DemandChecker@CCBAI@@QAEXIHH@Z` | `0x004D9740` | `push ebp` | `sub esp,44` | pal3/src/Combat/CCBAI.cpp:1524 `void CCBAI::DemandChecker(unsigned int dwVal, int nVal, int nVal2)` | 生成器(栈帧) |
| 31 | CCBAI | `?CastNormalAttack@CCBAI@@QAE_NHHH@Z` | `0x004D9926` | `push ebx` | `push ebx` | pal3/src/Combat/CCBAI.cpp:1589 `bool CCBAI::CastNormalAttack(int nRoleIndex, int nDestRole, int pDemand)` | 生成器(栈帧) |
| 32 | CCBAI | `?CastRecoverMagic@CCBAI@@QAE_NHH@Z` | `0x004D9A75` | `push ebp` | `push ebx` | pal3/src/Combat/CCBAI.cpp:1635 `bool CCBAI::CastRecoverMagic(int nRoleIndex, int nDestRole)` | 生成器(栈帧) |
| 33 | CCBAI | `?CastRecoverBigMagic@CCBAI@@QAE_NHHH@Z` | `0x004D9BA5` | `push ebp` | `push ebx` | pal3/src/Combat/CCBAI.cpp:1687 `bool CCBAI::CastRecoverBigMagic(int nRoleIndex, int pDemand, int nVal)` | 生成器(栈帧) |
| 34 | CCBAI | `?CastAttackMagic@CCBAI@@QAE_NHH@Z` | `0x004D9D04` | `push ebp` | `mov ebx,dword ptr [esp+@ADDR]` | pal3/src/Combat/CCBAI.cpp:1736 `bool CCBAI::CastAttackMagic(int nRoleIndex, int nDestRole)` | 生成器(栈帧) |
| 35 | CCBAI | `?CastAttackBigMagic@CCBAI@@QAE_NHH@Z` | `0x004D9E25` | `push ebp` | `push ebx` | pal3/src/Combat/CCBAI.cpp:1777 `bool CCBAI::CastAttackBigMagic(int nRoleIndex, int pDemand)` | 生成器(栈帧) |
| 36 | CCBAI | `?CastSpecifyMagic@CCBAI@@QAE_NHHH@Z` | `0x004D9F56` | `push ebx` | `push ebx` | pal3/src/Combat/CCBAI.cpp:1820 `bool CCBAI::CastSpecifyMagic(int nRoleIndex, int nDestRole, int dwID)` | 生成器(栈帧) |
| 37 | CCBAI | `?CastBFAMagic@CCBAI@@QAE_NHH@Z` | `0x004DA0A5` | `push ebp` | `push ebx` | pal3/src/Combat/CCBAI.cpp:1866 `bool CCBAI::CastBFAMagic(int nRoleIndex, int nDestRole)` | 生成器(栈帧) |
| 38 | CCBAI | `?CastBFAAttackMagic@CCBAI@@QAE_NHHH@Z` | `0x004DA1D5` | `push ebp` | `push ebx` | pal3/src/Combat/CCBAI.cpp:1918 `bool CCBAI::CastBFAAttackMagic(int nRoleIndex, int pDemand, int nVal)` | 生成器(栈帧) |
| 39 | CCBAI | `?CastRandEnemyMagic@CCBAI@@QAE_NHH@Z` | `0x004DA355` | `push ebp` | `push ebx` | pal3/src/Combat/CCBAI.cpp:1966 `bool CCBAI::CastRandEnemyMagic(int nRoleIndex, int nDestRole)` | 生成器(栈帧) |
| 40 | CCBAI | `?CastRecoverSkill@CCBAI@@QAE_NHHH@Z` | `0x004DA4F6` | `push ebx` | `push ebx` | pal3/src/Combat/CCBAI.cpp:2029 `bool CCBAI::CastRecoverSkill(int nRoleIndex, int nDestRole, int pDemand)` | 生成器(栈帧) |
| 41 | CCBAI | `?CastRecoverBigSkill@CCBAI@@QAE_NHH@Z` | `0x004DA645` | `push ebp` | `push ebx` | pal3/src/Combat/CCBAI.cpp:2075 `bool CCBAI::CastRecoverBigSkill(int nRoleIndex, int pDemand)` | 生成器(栈帧) |
| 42 | CCBAI | `?CastAttackSkill@CCBAI@@QAE_NHHH@Z` | `0x004DA775` | `push ebp` | `push ebx` | pal3/src/Combat/CCBAI.cpp:2127 `bool CCBAI::CastAttackSkill(int nRoleIndex, int nDestRole, int pDemand)` | 生成器(栈帧) |
| 43 | CCBAI | `?CastAttackBigSkill@CCBAI@@QAE_NHH@Z` | `0x004DA905` | `push ebp` | `push ebx` | pal3/src/Combat/CCBAI.cpp:2176 `bool CCBAI::CastAttackBigSkill(int nRoleIndex, int pDemand)` | 生成器(栈帧) |
| 44 | CCBAI | `?CastRecoverItem@CCBAI@@QAE_NHHH@Z` | `0x004DAA45` | `push ebp` | `push ebx` | pal3/src/Combat/CCBAI.cpp:2230 `bool CCBAI::CastRecoverItem(int nRoleIndex, int nDestRole, int pDemand)` | 生成器(栈帧) |
| 45 | CCBAI | `?CastRecoverBigItem@CCBAI@@QAE_NHHH@Z` | `0x004DAB75` | `push ebp` | `push ebx` | pal3/src/Combat/CCBAI.cpp:2276 `bool CCBAI::CastRecoverBigItem(int nRoleIndex, int pDemand, int nVal)` | 生成器(栈帧) |
| 46 | CCBAI | `?CastAttackItem@CCBAI@@QAE_NHHH@Z` | `0x004DACA5` | `push ebp` | `push ebx` | pal3/src/Combat/CCBAI.cpp:2322 `bool CCBAI::CastAttackItem(int nRoleIndex, int nDestRole, int pDemand)` | 生成器(栈帧) |
| 47 | CCBAI | `?CastAttackBigItem@CCBAI@@QAE_NHHH@Z` | `0x004DADD6` | `push ebx` | `push ebx` | pal3/src/Combat/CCBAI.cpp:2368 `bool CCBAI::CastAttackBigItem(int nRoleIndex, int pDemand, int nVal)` | 生成器(栈帧) |
| 48 | CCBAI | `?CastBossPhysicalAttack@CCBAI@@QAE_NHHH@Z` | `0x004DAF06` | `push ebx` | `push ebx` | pal3/src/Combat/CCBAI.cpp:2412 `bool CCBAI::CastBossPhysicalAttack(int nRoleIndex, int pDemand, int nVal)` | 生成器(栈帧) |
| 49 | CCBAI | `?CastReviveMagic@CCBAI@@QAE_NHHH@Z` | `0x004DB036` | `push ebx` | `push ebx` | pal3/src/Combat/CCBAI.cpp:2456 `bool CCBAI::CastReviveMagic(int nRoleIndex, int nDestRole, int pDemand)` | 生成器(栈帧) |
| 50 | CCBAI | `?CastReviveSkill@CCBAI@@QAE_NH@Z` | `0x004DB163` | `push ebp` | `push ebx` | pal3/src/Combat/CCBAI.cpp:2500 `bool CCBAI::CastReviveSkill(int nRoleIndex)` | 生成器(栈帧) |
| 51 | CCBAI | `?CastCureSpecStateSkill@CCBAI@@QAE_NXZ` | `0x004DB280` | `mov eax,@ADDR` | `mov dword ptr @ADDR,1094713344` | pal3/src/Combat/CCBAI.cpp:2539 `bool result; // al` | 生成器(指令选择) |
| 52 | CCBAI | `?HasVeryPunyFiveMagicRole@CCBAI@@QAEXXZ` | `0x004DB2A0` | `fld dword ptr @ADDR` | `mov dword ptr @ADDR,1103101952` | pal3/src/Combat/CCBAI.cpp:2560 `flt_17A8E68 = 12.0 + 12.0;` | 生成器(表达式序) |
| 53 | CCBAI | `?AddValueFunction@CCBAI@@QAE_NXZ` | `0x004DB2C0` | `mov eax,@ADDR` | `mov dword ptr @ADDR,1122893824` | pal3/src/Combat/CCBAI.cpp:2577 `bool result; // al` | 生成器(指令选择) |
| 54 | CCBAI | `?DestroyValueAutomation@CCBAI@@QAE_NXZ` | `0x004DB310` | `mov eax,@ADDR` | `mov eax,519` | pal3/src/Combat/CCBAI.cpp:2601 `bool result; // al` | 生成器(指令选择) |
| 55 | CCBAI | `?SpecAI@CCBAI@@QAE_NXZ` | `0x004DB360` | `mov eax,@ADDR` | `mov dword ptr @ADDR,128` | pal3/src/Combat/CCBAI.cpp:2623 `bool result; // al` | 生成器(指令选择) |
| 56 | CCBUIPanel | `??0CCBUIPanel@@QAE@XZ` | `0x004460D0` | `push @ADDR` | `push -1` | pal3/src/Misc/CCBUIPanel.cpp:38 `CCBUIPanel::CCBUIPanel()` | lvar/SEH |
| 57 | CCBUIPanel | `??1CCBUIPanel@@UAE@XZ` | `0x00453E70` | `push @ADDR` | `push -1` | pal3/src/Misc/CCBUIPanel.cpp:52 `CCBUIPanel::~CCBUIPanel()` | lvar/SEH |
| 58 | CCBUIPanel | `?InitPanel@CCBUIPanel@@QAEXXZ` | `0x004462C0` | `sub esp,20` | `sub esp,8` | pal3/src/Misc/CCBUIPanel.cpp:57 `void CCBUIPanel::InitPanel()` | 生成器(栈帧) |
| 59 | CCBUIPanel | `?CenterSlot@CCBUIPanel@@QAEHI@Z` | `0x00449AB0` | `mov eax,dword ptr [esp+4]` | `mov eax,dword ptr [esp+@ADDR]` | pal3/src/Misc/CCBUIPanel.cpp:1979 `int result; // eax` | 生成器(栈帧) |
| 60 | CCBUIPanel | `?Render@CCBUIPanel@@UAEXXZ` | `0x00449C24` | `push esi` | `push esi` | pal3/src/Misc/CCBUIPanel.cpp:2038 `void CCBUIPanel::Render()` | 生成器(指令选择) |
| 61 | CCBUIPanel | `?UpdateSlotClipping@CCBUIPanel@@QAEHXZ` | `0x00449C53` | `push esi` | `push esi` | pal3/src/Misc/CCBUIPanel.cpp:2056 `int CCBUIPanel::UpdateSlotClipping()` | 生成器(指令选择) |
| 62 | CCBUIPanel | `?UpdateSlotPositions@CCBUIPanel@@QAEDH@Z` | `0x00449CF0` | `push ebx` | `sub esp,8` | pal3/src/Misc/CCBUIPanel.cpp:2101 `char CCBUIPanel::UpdateSlotPositions(int nVal)` | 生成器(栈帧) |
| 63 | CCBUIPanel | `?EnsureSize@CCBUIPanel@@QAEXHH@Z` | `0x00449E61` | `mov ebx,dword ptr [esp+12]` | `mov ebx,dword ptr [esp+@ADDR]` | pal3/src/Misc/CCBUIPanel.cpp:2156 `void CCBUIPanel::EnsureSize(int nVal, int nVal2)` | 生成器(指令选择) |
| 64 | CCBUIPanel | `?SetAllSlotsVisible@CCBUIPanel@@QAEHE@Z` | `0x0044A180` | `push ebx` | `push esi` | pal3/src/Misc/CCBUIPanel.cpp:2193 `int CCBUIPanel::SetAllSlotsVisible(unsigned char bVisible)` | 生成器(指令选择) |
| 65 | CCBUIPanel | `?Update@CCBUIPanel@@UAEHHH@Z` | `0x0044A1B4` | `push edi` | `push edi` | pal3/src/Misc/CCBUIPanel.cpp:2212 `BOOL CCBUIPanel::Update(int fDelta, int a3)` | 生成器(指令选择) |
| 66 | CCBUIPanel | `?ActivateSlot@CCBUIPanel@@QAEXI@Z` | `0x0044A4F0` | `push esi` | `mov eax,dword ptr [esp+@ADDR]` | pal3/src/Misc/CCBUIPanel.cpp:2266 `PalScriptMgr *v3; // ecx` | 生成器(指令选择) |
| 67 | CCBUIPanel | `?OnMessage@CCBUIPanel@@UAEHHIH@Z` | `0x0044A540` | `sub esp,512` | `mov eax,dword ptr [esp+@ADDR]` | pal3/src/Misc/CCBUIPanel.cpp:2282 `int v4; // edi` | 生成器(栈帧) |
| 68 | CCBUIPanel | `?Init@CCBUIPanel@@QAEXXZ` | `0x00453D10` | `push @ADDR` | `push esi` | pal3/src/Misc/CCBUIPanel.cpp:2352 `void CCBUIPanel::Init()` | 生成器(指令选择) |
| 69 | CCBUIPanel | `?UpdateButtonVisibility@CCBUIPanel@@QAEHXZ` | `0x004544F0` | `mov al,@ADDR` | `push esi` | pal3/src/Misc/CCBUIPanel.cpp:2375 `int CCBUIPanel::UpdateButtonVisibility()` | 生成器(指令选择) |
| 70 | CCBUIPanel | `?RenderIfUnlocked@CCBUIPanel@@QAEHXZ` | `0x00454550` | `mov al,byte ptr [ecx+5308]` | `push ecx` | pal3/src/Misc/CCBUIPanel.cpp:2383 `int CCBUIPanel::RenderIfUnlocked()` | 生成器(指令选择) |
| 71 | CCBUIPanel | `?ProcessInputIfUnlocked@CCBUIPanel@@QAEHHH@Z` | `0x00454568` | `je @ADDR` | `jne short $l82190` | pal3/src/Misc/CCBUIPanel.cpp:2396 `return LOBYTE(this->m_aSlots[10].m_fDimH) || this->UIWnd::Update(nVal, nVal2);` | 生成器(指令选择) |
| 72 | CCBUIPanel | `?InitSlots@CCBUIPanel@@QAEHXZ` | `0x0048A170` | `push ebp` | `push esi` | pal3/src/Misc/CCBUIPanel.cpp:2400 `int CCBUIPanel::InitSlots()` | 生成器(栈帧) |
| 73 | CCBUIPanel | `?InitScrollState@CCBUIPanel@@QAEHXZ` | `0x004A3EC0` | `push ebp` | `push esi` | pal3/src/Misc/CCBUIPanel.cpp:2441 `int CCBUIPanel::InitScrollState()` | 生成器(栈帧) |
| 74 | UIWnd | `??1UIWnd@@UAE@XZ` | `0x00445B40` | `push @ADDR` | `push -1` | pal3/src/UI/UIWnd.cpp:15 `UIWnd::~UIWnd()` | lvar/SEH |
| 75 | UIWnd | `?Create@UIWnd@@UAEHHPAUtagRECT@@PAV1@@Z` | `0x00445B90` | `mov eax,dword ptr [esp+4]` | `mov eax,dword ptr [esp+@ADDR]` | pal3/src/UI/UIWnd.cpp:24 `int result; // eax` | 生成器(指令选择) |
| 76 | UIWnd | `?HideAll@UIWnd@@UAEXXZ` | `0x00445C14` | `push edi` | `push edi` | pal3/src/UI/UIWnd.cpp:49 `void UIWnd::HideAll()` | 生成器(指令选择) |
| 77 | UIWnd | `?Update@UIWnd@@UAEHHH@Z` | `0x00445C60` | `push ebx` | `mov eax,dword ptr [ecx+56]` | pal3/src/UI/UIWnd.cpp:68 `int v5; // edi` | 生成器(指令选择) |
| 78 | UIWnd | `?Render@UIWnd@@UAEXXZ` | `0x00445CD4` | `mov edi,ecx` | `mov edi,ecx` | pal3/src/UI/UIWnd.cpp:92 `void UIWnd::Render()` | 生成器(指令选择) |
| 79 | UIWnd | `?MoveToAbsolute@UIWnd@@QAEHXZ` | `0x00445D20` | `mov eax,dword ptr [esp+8]` | `push ecx` | pal3/src/UI/UIWnd.cpp:115 `int UIWnd::MoveToAbsolute()` | 生成器(指令选择) |
| 80 | UIWnd | `?HitTest@UIWnd@@QAEHHH@Z` | `0x00445D41` | `mov ebx,dword ptr [esp+8]` | `mov ebx,dword ptr [esp+@ADDR]` | pal3/src/UI/UIWnd.cpp:124 `int UIWnd::HitTest(int a2, int a3)` | 生成器(指令选择) |
| 81 | UIWnd | `?ShowClipped@UIWnd@@UAEXH@Z` | `0x00445E75` | `je @ADDR` | `je short $l76909` | pal3/src/UI/UIWnd.cpp:170 `int v2; // edx` | 生成器(指令选择) |
| 82 | UIWnd | `?SetRect@UIWnd@@QAEHPAX@Z` | `0x00445FA0` | `mov edx,dword ptr [esp+4]` | `mov edx,dword ptr [esp+@ADDR]` | pal3/src/UI/UIWnd.cpp:210 `int result; // eax` | 生成器(指令选择) |
| 83 | UIWnd | `?CleanupScript@UIWnd@@QAEXXZ` | `0x00457340` | `push @ADDR` | `push ecx` | pal3/src/UI/UIWnd.cpp:239 `void UIWnd::CleanupScript()` | 生成器(指令选择) |
| 84 | UIWnd | `?BringWindowToTop@UIWnd@@QAEXXZ` | `0x004D5950` | `mov edx,dword ptr [esp+4]` | `push ecx` | pal3/src/UI/UIWnd.cpp:249 `void UIWnd::BringWindowToTop()` | 生成器(指令选择) |

共 84 条 DIFF 行，与四数合计 12+43+18+11=84 一致。

## 3. 可执行注解修复条目（≥3，下一卡落地）

### 3.1 CCBAI 0x2c 指针成员缺失/0x10 归属冲突

- 类/成员/偏移/类型：`CCBAI` / `m_pRoleState` 现 @0x10；truth 在 `CastReviveSkill` 调用 `CCBRoleState::InitUI` 前读 `0x004DB221 8B 49 2C mov ecx,dword ptr [ecx+0x2c]`，生成侧为 `mov ecx,dword ptr [esi+16]`（`8B 4E 10`）。

- 理由：真值用 this+0x2c 传 `CCBRoleState*`，注解 0x10 是另一字段；0x2c 当前无声明。
- 预期效果：把 0x2c 声明为 `CCBRoleState* m_pRoleStateAux`（或改 m_pRoleState 偏移后）生成侧恢复 `[esi+0x2c]` 读，`CastReviveSkill` 首差消失。
- before/after：truth `mov ecx,[ecx+0x2c]` / cg `mov ecx,[esi+0x10]` → 期望 `mov ecx,[esi+0x2c]`。

### 3.2 CCBAI 0x0 `m_bNewRole` 类型错误（char[11] vs dword 读）

- 类/成员/偏移/类型：`CCBAI` / `m_bNewRole` @0x0 / 现 `unsigned char[11]`；truth `HandlePlayerNormalAttack` 读 `[ecx+4]/[ecx+8]/[ecx+0xa]` 为 dword（各 1 次），生成侧缺这三读。

- 理由：0..0xa 不是字节标志区，至少 0x4/0x8/0xa 为 32 位字段；按字节数组会丢掉成员级访问。
- 预期效果：拆为 `unsigned char m_bNewRole; char _pad[3]; int m_nAttackKind; int m_nAttackParam; short m_nAttackFlag;`（按读宽），生成侧恢复 3 处 `[ecx+…]` dword 读。
- before/after：truth `mov eax,[ecx+4]` / cg（无）→ 期望 `mov eax,[ecx+4]`。

### 3.3 CCBPanelSlot 0x58/0x5c 与 `m_Widget` 布局冲突

- 类/成员/偏移/类型：`CCBPanelSlot` / `m_Widget` @0x5c / 现 `char[384]`；truth `CCBUIPanel::CenterSlot` 写 `0x00449AFB 89 79 58 mov [ecx+0x58],edi`、`0x00449B0C 89 79 5C mov [ecx+0x5c],edi` 并按 int 读回 `0x00449B0F 8B 41 58`。

- 理由：0x58/0x5c 被当两个 int 使用，而注解把 0x5c 起当 widget 字节数组，首 8 字节被覆盖；0x58 当前无成员。
- 预期效果：在 0x58 增加 `int m_nSlotPosX`，0x5c 增加 `int m_nSlotPosY`（widget 起点顺延或确认 0x60），生成侧恢复两处 int 存/读，CenterSlot 的偏移差消失。
- before/after：truth `mov [ecx+0x58],edi; mov [ecx+0x5c],edi` / cg 无 → 期望同 truth。

## 4. 归因边界
- `lvar/SEH`：`push @ADDR` vs `push -1`、`[esp+@ADDR]` 占位，属 V5 归一化差异，不是真源码差。
- `生成器(栈帧/表达式序)`：`sub esp` 大小、`fld/fstp` 顺序、指令重排。
- `注解/类型`：仅当两侧同一基址出现不同偏移/宽度，才归到注解；本批 3 条见 §3。

## 5. 复跑命令原文
```bash
# 编译四单元（/tmp/inc414 前置 include 去掉 __m64 typedef）
cd /home/peng/workspace/PAL3Decomp
CL=tools/vc6/Bin/CL.EXE
# 例：UIWnd
"$CL" /nologo /c /O2 /FAcs /Fo/tmp/asm414/UIWnd.obj /I/tmp/inc414 /Itools/vc6/Include /Iinclude /Ipal3/src pal3/src/UI/UIWnd.cpp
# V5 对比
python3 /tmp/asm_v5_414.py --cod /tmp/asm414/UIWnd.cod data/status/asm_truth/UIWnd.json
python3 tools/verify_asm_truth.py data/status/asm_truth/CCBFiveNimbusWindow.json data/status/asm_truth/CCBAI.json data/status/asm_truth/CCBUIPanel.json data/status/asm_truth/UIWnd.json
```

## 6. 只读声明

```
$ git status --porcelain
 M data/status/adjudication_queue.json
 M pipeline/_logs/loop_apply.log
 M pipeline/_logs/loop_codegen.log
 M pipeline/_logs/loop_export.log
 M pipeline/_logs/loop_probe.log
 M pipeline/gen/stages/emit_cpp.py
 M pipeline/gen/stages/stage5_fixup.py
 M thirdparty/ghidra-mcp
 M thirdparty/pal3-redivivus
?? data/status/asm_diff_batch3/
?? data/status/asm_truth/CCBAI.json
?? data/status/asm_truth/CCBFiveNimbusWindow.json
?? data/status/asm_truth/CCBUIPanel.json
?? data/status/asm_truth/UIWnd.json
?? data/status/hexrays_boundary/
?? docs/audit/2026-12-04-asm-diff-batch2.md
?? docs/audit/2026-12-04-asm-diff-batch3.md
?? docs/audit/2026-12-04-c2440-batch4.md
?? docs/audit/2026-12-04-free-functions-batch2.md
?? docs/audit/2026-12-04-hexrays-boundary-evidence.md
?? tests/test_free_functions_batch2.py
```
（本卡新增仅 `docs/audit/2026-12-04-asm-diff-batch3.md` 与 `data/status/asm_diff_batch3/`；列出的 M 项均为开工前既有/并发改动，本卡未触碰。）
