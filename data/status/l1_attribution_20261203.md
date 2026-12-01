# L1 归因：11:14 实况 209 vs 基线 217（LOST 8）

口径：本报告按 lead 在 #227 thread seq1 的范围——**以 11:14 单跑 match 为准（209），8 条 LOST**；22:00 的 16 条名单已被这次读数取代，不重复分析。
数据来源（全部只读，未重跑）：
- match：`/tmp/c227/match_1114.log`（agent-11 11:14 单跑，无并发）
- 逐函数差异：`data/status/archive/s4_diff_detail_regressed_20261201T111442.json`
- 单元编译状态：`data/status/probe_census.json` `s2.results`（234 单元 / ok 158 / fail 76 / imported_only 0，11:07:50）
- 基线：`data/status/s4_baseline.json`（L1 217 / matched 1346 / symbols 1459 / partial 975 / rebaseline None）

## 1. 8 条 LOST 逐条归属

| # | 符号 | VA | size | 所属单元（probe_census） | 单元状态 | 首条编译错 | 判定 |
|---|---|---|---|---|---|---|---|
| 1 | `CCBStageEffect::Create(void)` | 0x00509050 | 5 | `pal3/src/Combat/CCBStageEffect.cpp` | fail | L108 C2065 `compiler_init_005090A0` | ① 编译退出比对 |
| 2 | `CCBStageEffect::Init(void)` | 0x00509070 | 5 | 同上 | fail | 同上 | ① |
| 3 | `CCBStageEffect::LoadLinker(void)` | 0x005090E0 | 5 | 同上 | fail | 同上 | ① |
| 4 | `CEffectSystem::Create(int)` | 0x004C5820 | 26 | `pal3/src/Effect/CEffectSystem.cpp` | **ok** | — | ③ 真退化（下方字节证据） |
| 5 | `SkillUI::\`scalar deleting destructor'(uint)` | 0x00525520 | 30 | `pal3/src/Misc/SkillUI.cpp` | fail | L91 C2065 `ArraySort` | ① |
| 6 | `SwordUI::\`scalar deleting destructor'(uint)` | 0x004A7670 | 30 | `pal3/src/Misc/SwordUI.cpp` | fail | L710 C2065 `UIPushButton_SetParam` | ① |
| 7 | `UIScenePanel::SetCoverTexture(int)` | 0x0044DB50 | 20 | `pal3/src/Misc/UIScenePanel.cpp` | fail | L761 C2440 `void*`→`unsigned long` | ① |
| 8 | `UIScenePanel::\`scalar deleting destructor'(uint)` | 0x0044BE00 | 30 | 同上 | fail | 同上 | ① |

**同源证据三项**：单元状态取 census；符号存在取 `s4_baseline.l1_identity`（8 条都在基线 L1 表里，size 与上表一致）；字节是否相等取 archive 的 `n_diff/first_diff`。

## 2. 第 4 条的字节证据（唯一真退化候选）

archive 记录：`n_diff=16, first_diff=3, diffs=[3,4,5,9,10,15,16,17,18,19,20,21], semantic_match=false`。
两侧字节（原函数 `0x4C5820` 前 26B vs 本次 obj `/tmp/pal3_probe/s4_00c7f0ad.obj` 的 `.text` 首个 0x20B 段）：

```
原：56 8b f1 c7 06 00 00 00 00 e8 22 00 00 00 8b 44 24 08 89 06 8b c6 5e c2 04 00
我：56 8b f1 56 c7 06 00 00 00 00 e8 00 00 00 8b 44 24 0c 83 c4 04 89 06 8b c6 5e c2 04 00
            ^^ 偏移 3：原 0xc7（mov dword ptr [esi],imm32），我方多了一条 0x56（push esi）
```
即：我方在 `this->m_bDestroyed = 0` 之前多压了一次 `esi`，后续 `[esp+8]`→`[esp+0xc]`、多出 `83 c4 04`（add esp,4）。**这是源码/反编译层多一条语句（或参数求值方式不同），不是注解换算问题**；obj 里符号存在（`?Create@CEffectSystem@@QAEHH@Z` sec5 offset0，26B），排除「未发射」。

## 3. population 1459→1378（−81）拆解

可严格对账的部分：

```
符号总数：1459 → 1378   = −81
其中 matched：1346 → 1278 = −68
     unmatched：113 → 100 = −13
−81 = −68 + −13                （恒等式，两侧都用 match 的 matched/symbols 算）
```

`−68` 的构成为两类，按证据可分：
- **少比对单元贡献（N1）**：本次 `fail_own=76` 单元整组退出比对。基线时的 fail 单元数没有独立存档（`probe_census.json` 仅保留本次；archive 的 `units{}` 只含被比对单元），因此**无法从盘上把 N1 精确算到个位**——这是本报告的缺口，不拿估算充数。
- **符号集本身变化（N2）**：`carrier.paired 107 → 103`（−4，dtor 伴生侧迁移）；另有「少 8 条 L1、1 条新增」属逐函数层面。

**N1 的可得边界**：8 条 LOST 中 7 条所在单元本次 fail ⇒ 这 7 条的消失**至少**是单元退出比对造成的（下界 7）。若要 N1 精确值，必须补一份「基线时每单元符号数」——建议重锚前用 `compare_pal3.py` 对基线树跑一次仅统计（不写 baseline）。

## 4. 结论与处置

- **7 条 = 编译退出比对（C1a）**：修复点是三个单元的 C2065/C2440（`CCBStageEffect.cpp:108 compiler_init_005090A0`、`SkillUI.cpp:91 ArraySort`、`SwordUI.cpp:710 UIPushButton_SetParam`、`UIScenePanel.cpp:761`）。修好后这些单元回比对，7 条会回到 L1（不需要重锚）。
- **1 条 = 真退化（C1c）**：`CEffectSystem::Create(int)`，多一次 `push esi`。落点在源码/反编译生成（`pal3/src/Effect/CEffectSystem.cpp` 的 Create 函数体），不是注解；建议单开卡修函数体，修完复跑该单元 `L1`。
- **不建议现在申请重锚**：217→209 的 8 条里 1 条已证实是真退化，重锚会把它永久记为基线。正确顺序是先修 3 单元 + 1 函数体，再看 209 能否回到 217。

## 5. 两条 dtor 的机理（第 5、6 条）

`SkillUI::??_G` 与 `SwordUI::??_G` 都在 **fail 单元**里（SkillUI.cpp:91、SwordUI.cpp:710 C2065），因此它们掉出 L1 的直接原因是**单元退出比对**，不是 `declaration_only` 迁移、也不是 free-function 去重：
- 两条 VA 的 obj 都不存在（单元未编译成功，`/tmp/pal3_probe/s4_00c...obj` 无对应文件），谈不上字节不等；
- 若 #212 的 `declaration_only` 迁移把它们从「有定义」改成「只声明」，那会表现为「符号未发射」而非「单元 fail」——本次 census 里两单元首错都是 C2065 标识符未声明，说明是头文件/声明缺失导致的编译失败，方向相反。

## 6. 复跑命令（只读）

```
python3 - <<'PY'
import json
b=json.load(open('data/status/s4_baseline.json'))['l1_identity']
c=json.load(open('data/status/s4_l1_identity_cur.json'))
lose=[(n,va,s) for n,va,s in b if va not in {x[1] for x in c}]
print(len(lose)); [print('%08X %3d %s'%(v,s,n)) for n,v,s in lose]
PY
python3 - <<'PY'
import json
s=json.load(open('data/status/probe_census.json'))['s2']
for x in s['results']:
    if x['unit'].endswith(('CCBStageEffect.cpp','SkillUI.cpp','SwordUI.cpp','UIScenePanel.cpp','CEffectSystem.cpp')):
        print(x['unit'], x['status'], x.get('errors',[])[:1])
PY
```

## 7. 缺口（如实）

- N1 的精确值需要基线时每单元符号数，盘上没有；本报告只给了下界 7 与恒等式拆分。
- 第 4 条只证明「多 push」，未定位到具体源码行（需在 `CEffectSystem.cpp` 的 Create 里对生成物逐行比对，属修复卡）。
