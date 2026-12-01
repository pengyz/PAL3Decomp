# L1 复失 19 条逐条归因（零落地）

## 0. 摘要

- 底稿：#151 `docs/audit/2026-12-01-naming-byte-impact.md:71-95` 的 19 LOST + 2 GAIN；身份表 `data/status/s4_baseline.json` 的 `l1_identity`（204）vs `data/status/s4_l1_identity_cur.json`（187）。
- 现场读数：`data/status/probe_census.json` s2 `generated_at=2026-11-30T01:50:13`（229 单元 / ok159 / fail_own70）；match 现场日志 `/tmp/c144_match2.log:196-217`。
- 19 条全部落桶，**无「其他」兜底**：① codegen headers 枚举 include 缺陷 **11**；② 单元自身编译错 **5**；③ 真退化 **3**；④ 读数口径 **0**（2 条 GAIN 归④，单列）。
- 零落地：只读现有产物；未跑 apply/export/codegen/probe/match、未改注解。

## 1. 逐条归因表

| # | VA | 符号 | size | 单元 | 当前 probe | 桶 | 判据（证据） |
|---|---|---|---|---|---|---|---|
| 1 | 0x4431B0 | CCBPanelSlot::`scalar deleting destructor'(uint) | 30 | Misc/CCBPanelSlot.cpp | ok/0 | ③ | 头 `CCBPanelSlot.h:41` 声明 `virtual ~CCBPanelSlot();`，`.cpp` 无定义，`pal3_registry.jsonl` 无 0x4431b0 符号 ⇒ **生成码漏发射 dtor 体** |
| 2 | 0x443CA0 | UISceneMap::ProcessSceneChange(float) | 54 | Misc/UISceneMap.cpp | fail/25 | ① | 单元错 C2676×17（UIStaticEX 无 operator[]）+ C2227×4 + C2653×4（类名不可见）⇒ 头枚举缺 include/成员 |
| 3 | 0x444AA0 | CCBResultWindow::`scalar deleting destructor'(uint) | 30 | Combat/CCBResultWindow.cpp | fail/8 | ① | 单元错全为 C2039 `m_unk_0x98` is not a member of UIStatic ×8 |
| 4 | 0x444AC0 | CCBResultWindow::~CCBResultWindow(void) | 11 | 同上 | fail/8 | ① | 同上（dtor 随单元不编译） |
| 5 | 0x444D20 | CCBResultWindow::SetDirty(void) | 8 | 同上 | fail/8 | ① | 同上 |
| 6 | 0x4461D0 | CCBUIPanel::`scalar deleting destructor'(uint) | 30 | Misc/CCBUIPanel.cpp | fail/15 | ② | 单元含自有错 C2440 `CCBPanelSlot`→`int`（L490/L2030）；①修好后仍 fail |
| 7 | 0x449980 | CCBUIPanel::SetUserData(int) | 13 | 同上 | fail/15 | ② | 同上 |
| 8 | 0x449B90 | CCBUIPanel::FocusCurrentRole(void) | 66 | 同上 | fail/15 | ② | 同上 |
| 9 | 0x44DB50 | UICoverFrm::SetCoverTexture(int) | 20 | Misc/UIScenePanel.cpp | ok/0 | ③ | 单元 ok，函数在 regressed detail 中 `0x0044db50` 字节 diff=2（partial） ⇒ 编译了但字节变 |
| 10 | 0x450070 | UISceneMap::`scalar deleting destructor'(uint) | 30 | Misc/UISceneMap.cpp | fail/25 | ① | 同 #2 |
| 11 | 0x452830 | UIAnimateCtrlEX::`scalar deleting destructor'(uint) | 30 | Misc/UIAnimateCtrlEX.cpp | fail/7 | ② | 单元含自有 C2664×3（`unsigned char *`→`char *`，L138/214/229）；①修好后仍 fail |
| 12 | 0x456220 | TaskBookUI::Reset(void) | 84 | Misc/TaskBookUI.cpp | ok/0 | ③ | 单元 ok，regressed detail `0x00456220` 字节 diff=13 ⇒ 编译了但字节变 |
| 13 | 0x4B0520 | UITitle_JDHY::`scalar deleting destructor'(uint) | 30 | Misc/UITitle_JDHY.cpp | fail/9 | ① | 单元错 C2039 `m_unk_0x98`×6 + C2653 `UIWnd` 类名不可见 |
| 14 | 0x4B2C70 | UITitle_JDHY::Render(void) | 173 | 同上 | fail/9 | ① | 同上 |
| 15 | 0x523E60 | UISceneMap::GetSceneInfo(void) | 12 | Misc/UISceneMap.cpp | fail/25 | ① | 同 #2 |
| 16 | 0x52FBA0 | UISceneMap::SetCurrentMapID(int) | 13 | 同上 | fail/25 | ① | 同 #2 |
| 17 | 0x530990 | UIAnimateCtrlEX::SetTextBottom(int) | 13 | Misc/UIAnimateCtrlEX.cpp | fail/7 | ② | 同 #11 |
| 18 | 0x535960 | UISceneMap::SetColorIfValid(int) | 14 | Misc/UISceneMap.cpp | fail/25 | ① | 同 #2 |
| 19 | 0x535E50 | UISceneMap::SetFieldIfValid(int) | 17 | Misc/UISceneMap.cpp | fail/25 | ① | 同 #2 |

计数：①×11 / ②×5 / ③×3 / ④×0 = 19。

**与 #144 回退的关系**：19 条所在单元**都不在** #144 Top5（UI3DModelNode / RoleStatePanel / UITitle_ArcSave）；#144 落地→回退只改那三条；本批损失与 #144 改动**无交集**。损失发生在同批 `codegen headers` 枚举变更 + 单元重新生成之后（census 229/ok159 与日志 ratchet 同批）。

## 2. GAIN 2 条（读数口径，单列）

| VA | 符号 | size | 单元 | 桶 | 判据 |
|---|---|---|---|---|---|
| 0x44BE00 | UIScenePanel::`scalar deleting destructor'(uint) | 30 | Misc/UIScenePanel.cpp | ④ | 单元 ok；本次 `[L1 ratchet] population: 1232/1348 → 1158/1271`、`coverage 101→94`，配对域变化后同一折叠体换到新 VA |
| 0x451D80 | UITitle_BBTY::`scalar deleting destructor'(uint) | 30 | Misc/UITitle_BBTY.cpp | ④ | 同上 |

`19 − 2 = 17` 是 204→187 的净差；本文与 #151 口径一致（#151 已更正「17 条 LOST」的旧写法）。

## 3. 四桶判定依据（不按「看起来像」）

- ① **codegen headers 枚举 include 缺陷**：单元 fail，且错误是「生成头里没有该成员/类/operator」——C2039 `m_unk_0x98`、C2676 `UIStaticEX` 无 `operator[]`、C2653 `SceneObj`/`UIWnd`/`CCBResultWindow` 不是类名。判据是错误码+缺失对象名，不是单元名。
- ② **单元自身编译错**：单元除①类错误外还有自己的类型/签名错误（C2440 `CCBPanelSlot`→`int`、C2664 `unsigned char*`→`char*`）；①修好后单元仍 fail，故函数仍无 obj。
- ③ **真退化**：单元 ok 但函数丢 L1。两种子形态：(a) registry 无符号且头已声明、cpp 无定义 ⇒ 发射缺失（#1）；(b) regressed detail 显示该 VA partial 且字节 diff>0 ⇒ 生成字节变了（#9/#12）。
- ④ **读数口径**：population/coverage 与上次不同（1158/1271 vs 1232/1348、94 vs 101），同一函数的 VA/单元归属在配对域变化后改变。本次 19 LOST 中 0 条；GAIN 2 条归此桶。

## 4. 按序修复后的可执行验证清单

四桶**会互相掩盖**：先修①，否则②所在单元仍 fail（错误数不动，看不出②是否修好）；③要等单元 ok 后才看得见字节 diff；④必须与 population 一起读。

1. **①**：`python3 -m pipeline.probe_compile s2 --units pal3/src/Misc/UISceneMap.cpp,pal3/src/Combat/CCBResultWindow.cpp,pal3/src/Misc/UITitle_JDHY.cpp --out /tmp/p155_1.json`
   目标：三单元 `fail→ok` 或错误数 `25/8/9→0`；只看 /tmp 输出，不覆盖共享 census。
2. **②**：`python3 -m pipeline.probe_compile s2 --units pal3/src/Misc/CCBUIPanel.cpp,pal3/src/Misc/UIAnimateCtrlEX.cpp --out /tmp/p155_2.json`
   目标：`15/7→0`；若①未修，二者仍失败——这是①掩盖②的证据，不是②修好。
3. **③**：`python3 pipeline/cli.py match`
   目标：L1 `187→206`（19 恢复 + 2 GAIN 保留）；只到 204 说明 GAIN 未保留（见 §2/§5）。
4. **收口**：`python3 pipeline/cli.py status`
   目标：`population matched 1232/1348`、`coverage 101`、`L1=206`、`semantic=12`；任何 `<204` 都不算清。

## 5. 对 #154 修复的独立断言表（不依赖拆骨自述）

| 单元 | 当前 | #154 修好后应见 | 说明 |
|---|---|---|---|
| UISceneMap.cpp | fail/25（C2676 17 + C2227 4 + C2653 4） | fail→ok 或 C2676/C2653→0 | UIStaticEX::operator[]、SceneObj/UIWnd 类名可见 |
| CCBResultWindow.cpp | fail/8（C2039 m_unk_0x98×8） | C2039 m_unk_0x98→0 | UIStatic 0x98 成员出现在生成头 |
| UITitle_JDHY.cpp | fail/9（C2039 6 + C2227 1 + C2653 1 + C2664 1） | m_unk_0x98→0、UIWnd 可见；C2664 可能残留 | 头修复只解①类 |
| CCBUIPanel.cpp | fail/15（C2440 2 + C2039 10 + C2228 2 + C2227 1） | m_unk_0x98 8 条→0；C2440×2 残留 | ①与②混，断言只对① |
| UIAnimateCtrlEX.cpp | fail/7（C2039 2 + C2227 1 + C2653 1 + C2664 3） | C2039/C2227/C2653→0；C2664×3 残留 | ①与②混，断言只对① |

反断言：若 #154 修好后上述单元错误数**完全不变**，说明 #154 的 include 枚举改动没有覆盖这些头（或改动只对新建单元生效），应退回 #154 而非把损失记到本卡。

## 6. 复现命令

```bash
python3 - <<'PY'
import json
cur={r[1] for r in json.load(open('data/status/s4_l1_identity_cur.json'))}
base={r[1] for r in json.load(open('data/status/s4_baseline.json'))['l1_identity']}
print('LOST',len(base-cur),'GAIN',len(cur-base))
PY
python3 - <<'PY'
import json
c=json.load(open('data/status/probe_census.json'))
print(c['generated_at'],c['s2']['fail_own'])
for n in ['UISceneMap','CCBResultWindow','CCBUIPanel','UITitle_JDHY','UIAnimateCtrlEX','TaskBookUI','UIScenePanel','CCBPanelSlot']:
    u=[r for r in c['s2']['results'] if n in r['unit']][0]
    print(n,u['status'],len(u['errors']))
PY
```

## 7. 零落地与 sha

- 只读交付：`git status --porcelain data/annotations/structs` 仅 #123 遗留 `M UIButton.json`；`pal3/src` 空；未跑 apply/export/codegen/probe/match、未 commit。
- 本文件行数与 JSON sha 在提交串给出。
