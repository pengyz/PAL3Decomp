# 命名批次落地规程：批次边界 / 门禁 / 回滚 / 冲突检测（#140）

- 日期：2026-12-01
- 作者：承宇（mem_architect）
- 任务：#140 `tsk_01M8M50S4NDV3BC04ZFAG9`
- 口径：只读。本卡不写任何 annotation，不跑 apply / export / codegen / probe / match。
- 产物：
  - [`data/status/naming_batch_protocol_20261201.json`](../../data/status/naming_batch_protocol_20261201.json)（机器可读：批次边界、步骤、门禁、回滚、冲突、先例）
  - 本文（照做的说明与依据）

## 0. 摘要（先读这 6 行）

1. **批次边界**：首批（试点）≤5 条、常规 ≤10 条；每批只允许 1–2 个注解文件（优先同一类）。数量来自可回滚粒度和复核成本，不是拍脑袋：probe 以「单元/类文件」为粒度报错，批内任一条坏掉整类 fail；回滚最小单位是注解文件；#138 的取证包复核成本是 **2 步/条**（[`docs/audit/2026-12-01-naming-top20-packets.md:17`](2026-12-01-naming-top20-packets.md)），10 条约 20 步、30–45 分钟可复核完。
2. **单条最小步骤**：改 `name`（+`source`/`evidence_level`）→ `check` → `apply→export` → 类级 scoped probe → 全量 probe → `match` → 单批单 commit（§2）。
3. **门禁全部引用仓内既有判据**：`check_annotations.py:2549-2563`（0 new errors，frozen 仅 advisory）；`pipeline/cli.py:942-951`（probe 回归对账 exit 1 语义）；`pipeline/cli.py:788-800`（L1 棘轮打印）与 `:719-722`（rebaseline 必须给理由）；当前基线 `data/status/s4_baseline.json` 的 `match_L1=204`、`symbols=1348`、`matched=1232`（本卡读取时点 2026-12-01）。
4. **回滚**：任何一条门禁失败即整批回滚到「批前文件 sha」；注解回滚 ≠ IDB 回滚（CLAUDE.md 明文），回滚后必须重跑 `apply→export`，再用 `check` + scoped probe + 全量 probe + `match` 证明回到批前读数（§4）。
5. **冲突检测**：写前文件锁（目标文件 `git status` 必须空、记录 sha）；同偏移被两卡改、成员重名、同名双地址、ICF 折叠载体四类各有既有报错规则（C8/C9/C10），逐条引行号（§5）。
6. 本规程只解决「有证据之后怎么安全落地」；证据从哪来用 #135 的语料工具与 #137/#138 的候选包，不在本卡范围。

## 1. 批次边界（每批多少条、为什么）

| 项 | 规则 | 依据 |
|---|---|---|
| 首批（试点） | **≤5 条**，同一类 | 首次落地先验证「证据 → 改名 → apply/export → probe」链路本身；5 条的失败面可在一次 scoped probe 内定位 |
| 常规批 | **≤10 条**，**≤2 个注解文件** | probe 以类/单元为粒度：一个成员改坏，整类 `fail`（`pipeline/probe_compile.py` 的 census 单元键就是 `.cpp`，见 `:157-178` 的 `PROBE_ONLY` 收窄）；整批回滚单位是注解文件，文件越多回滚越大 |
| 禁止 | 跨「证据等级」混批（A 级与 B 级同批）、跨尺寸/偏移改动混批 | 证据等级决定复核强度；尺寸/偏移改动会触发 C10 与跨类位移（#121 教训，§6），与「只改名」不是同一风险面 |
| 上限的算术 | 10 条 × 2 步/条 = 20 步复核；#138 实测 20 包约 40 步、1–1.5 小时 ⇒ 10 条约 20 步、0.5 小时量级 | [`docs/audit/2026-12-01-naming-top20-packets.md:17`](2026-12-01-naming-top20-packets.md) |

**为什么不是「越多越好」**：`match` 的 L1 是可比符号集内计数，population 一变两次 L1 就不可直接比较（`pipeline/cli.py:793-797` 会打印 warning）；批越大，一次提交里「哪条导致 L1 变化」越难二分。**为什么不是「一次一条」**：apply→export 单次约 6 分钟（CLAUDE.md 记录的唯一可用通路 `tools/run_apply_export_idalib.py`），逐条落地会把时间全花在重跑管线上；10 条以内摊薄成本且仍可整批回滚。

## 2. 单条落地的最小步骤序列

对批内第 i 条（类 `Cls`、偏移 `off`、新名 `new_name`）：

| # | 动作 | 命令/落点 | 通过判据 |
|---|---|---|---|
| 0 | 开工前锁 | `git status --porcelain data/annotations/structs/<Cls>.json` 为空；`sha256sum` 记入批台账 | 非空 ⇒ 停批，先查是谁的改动（§5.A） |
| 1 | 改注解 | `data/annotations/structs/<Cls>.json` 的 `known_members[off]`：`name=new_name`，补 `source`（证据指针）与 `evidence_level`；**offset/type 不动** | JSON 可解析；`check` 无新增错误 |
| 2 | 静态校验 | `python3 pipeline/check_annotations.py` | 末行 `0 new errors + N frozen(advisory), M warnings — PASS`，`N` 不增（当前 34，见 §3） |
| 3 | 回写 IDB + 重导语料 | `python3 tools/run_apply_export_idalib.py`（唯一可用通路，约 6 分钟） | RC=0、`FATAL=0`；`asm/pal3/ida_structs.json` mtime 晚于本次注解改动（CLAUDE.md 强制） |
| 4 | 类级 scoped probe | `PROBE_ONLY=<Cls>.cpp python3 pipeline/probe_compile.py s2 --out /tmp/probe_<Cls>.json` | 该单元 `ok`，且错误集合与批前该单元基线逐条相同（无新增 `(file,line,code,msg)`） |
| 5 | 全量 probe | `python3 pipeline/cli.py probe all` | exit 0；census `ok` 不低于 `data/status/baselines/latest.json`；无 new_failures/new_errors |
| 6 | 字节裁判 | `python3 pipeline/cli.py match` | `[L1 ratchet] previous 204 -> current ≥204`；**不得** `--rebaseline`；population 变化时按 warning 处理（§3） |
| 7 | 提交 | 一批一 commit；message 引卡号 + 每条 `name_note` 的证据 VA/指令 | commit 只含本批注解文件与必要产物；`git status` 无其他 M |

> 第 4 步的 `PROBE_ONLY` 语义在 `pipeline/probe_compile.py:157-178`：环境变量逗号分隔单元名，census 只收窄到这些 `.cpp`；输出写 `--out` 指定路径，不覆盖全量 census。
>
> 第 3 步若走 `pipeline/cli.py apply`，apply 内置 check 门禁（`pipeline/cli.py:352-364`）：check 失败直接拒绝 apply；本规程仍要求先单独跑 check，以便把静态错误与回写错误分开归因。

## 3. 门禁（判据与阈值来源，不自造）

| 门 | 判据 | 来源 | 当前读数 |
|---|---|---|---|
| check | `0 new errors + N frozen(advisory), M warnings — PASS`，exit 0；有 `_new_errors` 则 exit 1 | `pipeline/check_annotations.py:2549-2563`（`frozen` 只是 advisory，`_new_errors` 才 exit 1） | 本卡 2026-12-01 实跑：`0 new errors + 34 frozen(advisory), 110 warnings — PASS`，RC=0 |
| probe（类级） | scoped 单元 `ok`，错误多重集与批前相同 | `pipeline/probe_compile.py:157-178`（`PROBE_ONLY` 收窄在产出端） | 每批第 4 步现取 |
| probe（全量） | 无 new_failures/new_errors；有则 exit 1 且**不刷新**基线 | `pipeline/cli.py:942-951`（回归对账；`regression_detector.py` 的 `has_regression = new_failures>0 or new_errors>0` 语义已核验） | 每批第 5 步现取 |
| match / L1 | L1 不得低于基线；低于时仅当 `L1+semantic` 不降可维持（寄存器迁移豁免），否则必须显式 rebaseline 且给理由 | `pipeline/cli.py:788-800`（打印 previous→current、semantic、population、coverage）；`:805-830`（rebaseline/覆盖率规则）；`:719-722`（无理由拒绝 rebaseline） | `data/status/s4_baseline.json`：`match_L1=204`、`symbols=1348`、`matched=1232`（本卡读取时点） |
| population | population（matched/symbols）变化时两次 L1 不可直接比较，必须按 warning 显式处理 | `pipeline/cli.py:793-797` | 每批第 6 步读 `[L1 ratchet] population:` 行 |
| 布局（仅当本批动了 type/offset/size） | C10 三类：落入基类子对象区 / 末端越界 / 与非 union 成员重叠 | `pipeline/check_annotations.py:1898/1907/1918` | 只改名的批次不看；动了布局必须看 |
| 回写新鲜度 | `asm/pal3/ida_structs.json` 必须晚于最近注解改动 | CLAUDE.md「验证前强制全链检查」 | 第 3 步后用 `ls -l --time-style=full-iso` 核对 |

## 4. 回滚规程

### 4.1 什么时候回滚（止损线）

**立刻停批并回滚**（单条失败即整批回退，不「带着一条红的继续」）：

1. `check` 出现 **任何** new error（不是只数 C10；`check_annotations.py:2557-2559` 的 `_new_errors` 一律 exit 1）；
2. 类级 scoped probe 新增任一错误，或该单元从 ok 变 fail；
3. 全量 probe 出现 new_failures/new_errors，或 `ok` 低于 latest 基线；
4. `match` L1 低于批前且 `L1+semantic` 也下降（真退步）；
5. 发现同文件/同偏移被另一张卡并发修改（§5.A/B）。

**允许继续**（不触发整批回滚）：`check` 的 frozen 行数不变（advisory）；scoped probe 的既有错误集合原样保留（只是没变好）；`match` 的 population 变化但 L1 未降（需在批次记录里写明「population 变化，L1 不可逐字节比较」）。

### 4.2 回滚到哪个状态

- 回到**批前文件 sha**（§2 第 0 步记录），而不是「上一个 commit」——因为批内可能已 commit 多次；用 `git checkout -- <本批注解文件>`（只回滚本批文件，不碰他卡改动）。
- **注解回滚 ≠ IDB 回滚**（CLAUDE.md「标注回退 ≠ IDB 回退」）：`git checkout` 不会撤销已落库的 IDB 类型/名字，必须重跑 `apply→export` 把注解重新写回 IDB。

### 4.3 回滚后如何证明干净

```bash
git status --porcelain data/annotations/structs        # 期望：空（本批文件）
sha256sum data/annotations/structs/<Cls>.json          # 期望：等于批前 sha
python3 tools/run_apply_export_idalib.py               # 期望：RC=0、FATAL=0
python3 pipeline/check_annotations.py                  # 期望：0 new errors + 34 frozen(advisory) — PASS
PROBE_ONLY=<Cls>.cpp python3 pipeline/probe_compile.py s2 --out /tmp/probe_<Cls>_after_rollback.json
python3 pipeline/cli.py probe all                      # 期望：ok 回到批前
python3 pipeline/cli.py match                          # 期望：[L1 ratchet] previous 204 -> current 204，未 rebaseline
```

先例模板：[`docs/audit/2026-11-30-uistatic-160-migration.md:135-146`](2026-11-30-uistatic-160-migration.md) 的「回滚证明」段就是这套命令的前身（`git status` 空 + probe 229/ok165 + match 204→206 未 rebaseline）。

**禁止**：用 `match --rebaseline` 代替回滚。`pipeline/cli.py:719-722` 要求理由，且棘轮回写会让「事后查基线」看不到退化（CLAUDE.md 明确写「不能事后查基线文件判断退化」）。

## 5. 冲突检测

| 类 | 检测（写前/写后） | 既有规则/证据 | 处置 |
|---|---|---|---|
| A 同一注解文件被并发改 | 写前 `git status --porcelain <file>` 必须空；批台账记 sha | #123 一行改动（`data/annotations/structs/UIButton.json`：`m_bBigFont` BYTE→char，`git diff` 显示 2 行）在 #126 期间仍是未提交 M，被多张卡记为「他卡遗留」；#126 doc 已把它写成历史漂移 | 停批，问 lead 谁的改动；不覆盖、不 merge |
| B 同一偏移被两张卡同时定名 | 卡 `writeScopes` 必须点名到具体 `structs/<Cls>.json`；claim 时重叠会被拒；再叠加 sha 锁 | team 工具说明：并行卡 writeScopes 不得重叠、claim 会拒（`team` 工具描述）；本会话内并发的命名卡（#124/#132）均只写各自文件 | 后到者挂 `blockedBy` 或拆批 |
| C 同类成员重名 | `check` 直接报 `duplicate member` | `pipeline/check_annotations.py:583-588`（`names_seen` 记录同成员名两偏移即 error） | 改名或改证据；不许用「重载」解释成员 |
| D 同类方法同名双地址 | `check` C8：同名同签双址 = 真冲突；同名异签=合法重载 | `pipeline/check_annotations.py:1534-1564`（同名双地址严格检查；dtor 产物成员不参与计数） | 回退该条，补 vtable/调用点证据后再定名 |
| E ICF 折叠载体（不同语义同地址） | `check` C9：折叠载体名 ≠ 链律名 | `pipeline/check_annotations.py:1691`（C9 `:name`）；本卡实跑输出里的 `FROZEN: CANON:C9:RoleSystem/UIEmote ... 折叠载体名≠链律名` 就是现成样本 | 不以单侧链律名硬定；按 CLAUDE.md「编译器产物命名规约」先判是否同一语义/产物对 |
| F 改尺寸/偏移导致跨类位移 | C10 三条（子对象区/越界/重叠） | `pipeline/check_annotations.py:1898/1907/1918` | 不进本规程（本规程只改名）；另开尺寸卡，按 #121 的 scoped probe 先证 |
| G 可比总体变化导致 L1 假退/假进 | 读 `[L1 ratchet] population:` 行 | `pipeline/cli.py:793-797` | 在批次记录写「population 变化」；必要时按 `--rebaseline` 理由推进（需 lead 裁） |

补充：**写前还要做一次「同偏移是否已在他类被复用」的语义判断**——同偏移在不同类各自合法，但若两条卡把同一物理存储解释成不同语义（位面复用），需要按 CLAUDE.md 的 overlap 三判据另记；本规程不把「跨类同偏移」当冲突，只把「同文件/同成员目标」当冲突。

## 6. 与既有先例逐条对齐（避免重复踩坑）

| 先例 | 事实 | 本规程如何避免重复 |
|---|---|---|
| **#71**（[`docs/audit/2026-11-28-rename-batch1.md:8`](2026-11-28-rename-batch1.md)） | 一轮改 **14 条**（UITitle_JDHY 10、SaleUI 4），check `0 new errors + 34 frozen`，probe 229/ok163，match L1 196→202、population `1161/1278→1215/1328`（总体变大）、未 rebaseline | 14 条能过，是因为全部 A/B 级且同批同链；本规程仍限 10 条，并要求在批次记录里写 population 变化（#71 也写了「两次 L1 不能直接逐字节比较」，见同 doc `:105`）——避免把 L1 196→202 误读成纯改进 |
| **#105**（[`docs/audit/2026-11-29-saleui-naming.md:5`](2026-11-29-saleui-naming.md)） | 57 个占位只改 **3 条**（全 B 级），54 条保持原名（「证据不足·保持原名」），A 级 0；同树 probe 39==39 | 批次边界允许「本批 0 条改名」：证据不足就整批不落地，不为了凑批次硬改名（本规程 §1 的「禁止混批」另一面） |
| **#121/#116**（[`docs/audit/2026-11-30-uistatic-160-migration.md:4-5`](2026-11-30-uistatic-160-migration.md)） | 152→160 落地后 MainEquipUI 2→10 错、ok165→161、L1 206→195，按「变多即回滚」整批回滚；§6 给回滚证明命令 | 本规程把「变多即回滚」固化为 §4.1 的止损线 1–4，且回滚后必须重跑 apply→export（#121 的回滚证明正是这么做的） |
| **#121**（[`docs/audit/2026-11-30-uistatic-tail8-type.md:76`](2026-11-30-uistatic-tail8-type.md)） | 尾 8B 类型裁决后用 **scoped probe `MainEquipUI.cpp` fail 8 错** 阻断；并证明「不是语料陈旧」（重导 21 函数后 8 条逐条相同） | 本规程 §2 第 4 步强制类级 scoped probe，且要求「错误多重集与批前相同」；§4.3 回滚后同样跑 scoped probe，避免只看全量 ok 掩盖单类退化 |
| **#123**（`data/annotations/structs/UIButton.json` 当前 M） | 一行 `BYTE→char`（`source` 写 `B:call_site_char_ptr_contract(MainEquipUI.cpp:3029 ...)`），改动面极小但在他卡活动期间一直留 M | 本规程 §5.A：**任何**注解改动（含一行）写前必须文件锁 + sha；不因其小就免检 |
| **#135/#137/#138** | 候选工具把 617 员分成 187/46/103，Top20 每包 2 步复核；候选名全 null（不造名） | 本规程不重复生成候选；落地批次只从「已复核包」取条，且单批 ≤10 与 #138 的单包复核成本对齐 |

## 7. 复现本卡读数（只读）

```bash
python3 pipeline/check_annotations.py | tail -1
# 0 new errors + 34 frozen(advisory), 110 warnings — PASS

python3 - <<'PY'
import json
s=json.load(open('data/status/s4_baseline.json'))['stats']
print(s['match_L1'], s['match_L1_semantic'], s['symbols'], s['matched'])
PY
# 204 12 1348 1232

grep -n 'L1 ratchet\|population' pipeline/cli.py | head
grep -n 'duplicate member\|C9:\|CANON:C10' pipeline/check_annotations.py | head
```

## 8. 边界与没覆盖

- 本卡只写两个产物文件；`git status --porcelain data/annotations/structs` 仅有 `M data/annotations/structs/UIButton.json`（#123 一行改动遗留，§5.A 已点名），非本卡写入；未跑 apply/export/codegen/probe/match，未 commit。
- 未覆盖：①「证据复核」本身的流程（属 #135/#137/#138）；②尺寸/偏移改动的落地（属尺寸卡，本规程只给冲突判据）；③rollback 的自动化脚本（当前是手跑 §4.3 序列，可另开卡做 `tools/naming/land_batch.py`）；④多批并行时的 commit 顺序与 rebase 冲突（建议顺序落地，不并行）。
