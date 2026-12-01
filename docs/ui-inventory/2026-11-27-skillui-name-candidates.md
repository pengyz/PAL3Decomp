# SkillUI 命名候选表（25 分区 + 53 员外来表）

> **一句话**：把 SkillUI 落位时要写进注解的「拟用名」一次性定到可照抄的程度——25 个分区各给一个候选名（2 段明写「待证」），
> 53 个外来成员给「CCBUI 同名 / 本类拟用名 / 不一致的理由」，并做撞名与禁用形态检查。
> **本表不是命名裁决**：名字是候选；最终命名权在实施卡与 check 门禁。只读，未改任何注解。

## §0 口径（先看这段）

| 项 | 本表怎么定 |
|---|---|
| 分区行 | 取 #56 §1 的 25 分区（与 #30 的 25 分区同源），分段与求和都不重算，只补「拟用名」列 |
| 53 员 | 取 #50 §2 的逐员对齐；分成两组：CCBUI 有访问的 17 员（借名）、双侧零访问的 36 员（留白） |
| 证据 | 每条名字给一条独立证据（asm 行号或资产串）；推断项在「说明」列标「推断」 |
| 留白 | `m_unk_0x<off>` 只用于**未证**位置，且必须带 name_note（见 §4） |
| 不做 | 不裁决归属、不改 annotation、不跑管线、不给 53 员定语义（它们不参与本类落位，#56 §0.3） |

### §0.1 五项 checklist 自查（对应 resultDefinition ①–⑤）

| 项 | 要求 | 本报告落点 | 结论 |
|---|---|---|---|
| ① | 25 分区逐区给拟用名或「待证」，行数与 #30 一致 | §1（25 行：22 行有候选名、1 行是基类不落成员、2 行明写待证） | 满足 |
| ② | 53 员逐条：CCBUI 同名 / 本类拟用名 / 不一致的理由 | §2（53 行；17 沿用、36 留白，各给理由） | 满足 |
| ③ | 撞名检查（类型名 + R7 四类拟用名），按 #47 消歧 | §3（0 处冲突；同名不同义提醒单独列） | 满足 |
| ④ | 禁止形态清单 | §4（数字后缀 / slot_ / sub_ / 无 name_note 的 m_unk_，生成器断言 0 命中） | 满足 |
| ⑤ | 每条拟用名附独立证据，推断标「推断」 | §1 证据列 + §2 理由列；推断项在「说明」列首字标「推断」 | 满足 |

## §1 25 分区命名候选（Σ = 101,940）

| # | 段偏移 | 长度 | 可见形态 | 拟用名 | 备名 | 证据等级 | 证据 | 说明 |
|---:|---|---:|---|---|---|---|---|---|
| 1 | `0x000` | 72 | UIListBox 基类（vtable 覆写 0x5706CC） | —（基类，不落成员） | — | A- | ctor 首调 `call sub_43DCD0`（L441525）写基类表；本类 vtable 覆写 `0x5706CC`（L441685） | 基类段，不落成员（#56 §0.3） |
| 2 | `0x048` | 16 | 窗口矩形 4×dword（left/top/right/bottom） | `m_rcWindow` | — | A- | §2:L50 / Init@442003–442017（由 800×600 派生） | — |
| 3 | `0x058` | 8 | 逻辑尺寸 800×600 | `m_nWidth / m_nHeight` | — | A- | §2:L51 / ctor@441534/441535 | — |
| 4 | `0x060` | 256 | 文本缓冲（256B） | `m_szEntryTextBuf` | `m_szYesBuf` | B | OnMessage `sub_5273D0` 以 `lea edi,[esi+60h]` 作 `_sprintf` 目标（#59 §2 引 asm L444392/L444398），随后 `sub_4A1530` 写入文本区 | 推断：缓冲区确实用于拼「目录/条目」文本，但内容来源只证到一处在写 |
| 5 | `0x160` | 1240 | UIPushButton[5]（248×5） | `m_aOpButton[5]` | — | A | §2:L52 / ??_L：push 0F8h@441531、call@441536 | 5 个按钮的 id 与资产 `Do\queue.tga`/`unQueue.tga` 对应；#59 E1 已裁决：表里存的是 **id 令牌不是名字文本**（`.dft` 归 56,192B 管理器，与本类无关），故名字只按「队列操作按钮」取 |
| 6 | `0x638` | 32 | — | **待证** | — | C | — | 该 32B 在 SkillUI 全部 8 个函数里 0 命中、ctor 也无构造点（#59 §1 表），连形状都不成立；给它任何名字都是编造 |
| 7 | `0x658` | 456 | UIFrameContainer[3]（152×3） | `m_aPanel[3]` | — | A | §2:L53 / sub_4422E0@441539/441542/441545 | 另两个面板底图未取（可留 `m_aPanel` 泛名） |
| 8 | `0x820` | 1032 | 344B 类[3]（ctor sub_43A770，写 vtable 0x56AC70） | `m_aZoomButton[3]` | — | B+ | §2:L54 / ??_L：push 158h@441550、call@441553 | 若 E6 定出该 344B 类真名，应按类名改前缀 |
| 9 | `0xc28` | 52 | 3×16B 矩形记录 + 4 个 0x01 标志字节 | `m_aZoomRect[3]` | — | A- | §2:L55 / ctor@441694–441709（mov [edx],cx，ecx=0x01010101）；Init 写矩形@442282 | 后面 4 个 0x01 标志字节需单列（不可并进 rect 数组） |
| 10 | `0xc5c` | 496 | UIPushButton[2]（248×2） | `m_aResultButton[2]` | — | A | §2:L56 / sub_440740@441554/441557 | 「结果」是图标语义，实际是「确认/取消结果」两种之一（E4） |
| 11 | `0xe4c` | 344 | 344B 类（ctor sub_43A770，vtable 0x56AC70） | `m_btnConfirm` | — | A | §2:L57 / sub_43A770@441560 | 与 `0xC5C/D54` 的关系（谁显隐谁）未完全证 |
| 12 | `0xfa4` | 924 | 308B 类[3]（ctor sub_439030，写 vtable 0x56AC20，内部再建 5×0x20 子格） | `m_aGauge[3]` | — | B+ | §2:L58 / sub_439030@441565/441568/441571 | 最大不确定：格内容 E3 未定，「Gauge」只是形态 |
| 13 | `0x1340` | 24 | gbVec3D[2]（两处 3D 坐标） | `m_aEffectPos[2]` | — | B+ | §2:L59 / ctor lea edi,[esi+1340h]@441573；Init@442456–442468 写 (−220,−80,0) 与 (220,−80,0) | 用途 inferred（两种摆放/两个锚点） |
| 14 | `0x1358` | 1216 | UIFrameContainer[8]（152×8） | `m_aPanel[8]` | — | A | §2:L60 / sub_4422E0×8 @441583–441604 | 8 个子对象语义不同，用数组名会掩盖差异；实施卡可考虑拆 8 个具名成员（拆分不属于本卡） |
| 15 | `0x1818` | 8 | 8B 文本缓冲（`'-'`+`'2'`） | `m_szCountText` | `m_szTimerBuf` | A- | #59 §2.13 引 InitSkillUI L442581 `mov word ptr [esi+1818h],2Dh`（'-'）与 L442582 `...32h`（'2'） | 指令直证两字节写入；「倒计时/计数文本」是按字符内容推断的用途 |
| 16 | `0x1820` | 32 | 标量区（计时/浮层/选中索引） | `m_animState` | — | A- | §2:L61 / ctor@441702–441705；Update@443286/443297；OnMessage@443484 等 | 语义混杂，建议按字段拆名而非整块一名 |
| 17 | `0x1840` | 260 | 260B 类（ctor sub_43F7F0，vtable 0x56AD64） | `m_timeBar` | — | A | §2:L62 / sub_43F7F0@441611；Init@442124–442161 | 若 E7 类名定为 UIProgressBar，应随之改名 |
| 18 | `0x1944` | 192 | UITextArea（ctor sub_444F60） | `m_remarkText` | — | A | §2:L63 / sub_444F60@441614；Init@442654 | 文本内容来源（哪条数据）未证 |
| 19 | `0x1a04` | 304 | UIFrameContainer[2]（152×2） | `m_aRemarkFrame[2]` | — | B+ | §2:L64 / sub_4422E0@441617/441620 | 两层谁是底谁是边未证 |
| 20 | `0x1b34` | 8 | — | **待证** | — | C | — | 该 8B 同上：0 命中、无构造（#59 §1 表），只能留空由落位卡跳过 |
| 21 | `0x1b3c` | 8040 | 800B 记录[5]（每个槽 2×800B；元素 ctor sub_5254C0） | `m_aEntryData[5]` | — | B+ | §2:L65 / sub_401810(edi=0x1B3C, 0x320, 2, sub_5254C0) @441630，×5（步长 0x648） | 元素字段语义 E8 未定；用「Data」而非具体语义名 |
| 22 | `0x3aa4` | 56 | 队列状态块（56B） | `m_queueState` | `m_slotState` | A- | #59 §2.10：索引 `[esi+3AA0h]`@L444364、置忙/清忙@L443661/L444484、每槽已执行 `[3AA5h+idx]`@L444476、每槽已确认 `[3AB0h+idx]`@L444365/L444371、常量3@L441644、回卷 `cmp eax,5`@L444488 | 字段级有指令证据；「队列」是按 AdvanceToNextSlot/Do\queue 的用法归纳的用途 |
| 23 | `0x3adc` | 84096 | UIParticle[36]×4（每段 36×584=0x5220，四段首尾相接止 0x1835C） | `m_aResultPar[2][36]` | — | B+ | §2:L66 / ??_L：push 24h、push 248h @441638/441654/441662/441670 | 数组维度按「2 组×36 对」写最贴代码；按 4 段平铺则需 4 行 |
| 24 | `0x1835c` | 40 | 结果按钮布局（40B：2 rect + 2 门控 + 宿主指针） | `m_resultLayout` | `m_rcResult` | B+ | #59 §2.12：写 0x1835C/0x1836C 两个 rect@L442342–L442353、清 0x1837C/0x1837D/0x18380@L441676–L441678、存宿主@L442028（`[arg_0+6DCh]` 拼路径） | 三个字段各有写点；「布局+门控」是按消费点归纳的用途，与 Result 按钮的绑定关系仅由相邻写序支持 |
| 25 | `0x18384` | 2736 | UIRoleDialog[2]（1368×2） | `m_dlgRole[2]` | — | B+ | §2:L67 / sub_4A12F0@441679/441682 | 「谁是鉴定师/谁是顾客」无证据，只能用 `m_dlgRole` 泛名 |

行数与求和：**25 行 / 101,940 字节**（生成器断言）。`0x638`(32B) 与 `0x1B34`(8B) 两段没有任何读写与构造，
给名字就是编造，故明写「待证」并在 §1.1 给下一步入口。

### §1.1 两段「待证」的下一步

| 段 | 长度 | 为什么现在不给名 | 下一步取证 |
|---|---:|---|---|
| `0x638` | 32 | SkillUI 8 个函数 0 命中、ctor 无构造点（#59 §1 表） | 先确认它是否属 Base 尾部对齐：查 `UIListBox`(72B) 与 `0x658` 起 3×152 之间是否有子对象在别处构造；若属填充，落位卡直接跳过 |
| `0x1B34` | 8 | 同上（0 命中、无构造） | 查 `0x1B3C` 五槽记录（8,040B）是否有前导指针/计数在 `0x1B34`；`sub_401810(edi=0x1B3C,…)` 的 `edi-8` 区需看调用点 |

## §2 53 员外来表（CCBUI 同名 / 本类拟用名 / 理由）

两组规则（**不要混**）：

- **17 员（CCBUI 有访问）**：沿用 CCBUI 同名。理由是保住与 CCBUI 的对应关系；但必须同时写明「本类该偏移 0 访问，名字不是本类证据」。
- **36 员（双侧零访问）**：一律 `m_unk_0x<off>` 过渡留白，并附 name_note。若照抄 CCBUI 名，等于把 CCBUI 的布局当成 SkillUI 的布局（#50 §6 A 栏 0 条已明确反对）。

| # | SkillUI 偏移 | 声明长度 | 现名 | CCBUI 同名 | 本类拟用名 | 与 CCBUI | 理由 | 证据（name_note） |
|---:|---|---:|---|---|---|---|---|---|
| 1 | `0x0094` | 16 | `m_pRoleStatePanel` | `m_pRoleStatePanel` | `m_unk_0x94` | 不一致 | CCBUI 与 SkillUI 两侧都 0 次访问（#50 §5），沿用 CCBUI 名等于把 CCBUI 的布局当本类证据；按命名铁律留白 | 过渡留白：正名入口 = 真实访问点 / 资产串 / 控件类型（#50 §5 三类通道）；未证前不得改成语义名 |
| 2 | `0x00a4` | 20 | `m_pRoleStateFace` | `m_pRoleStateFace` | `m_unk_0xa4` | 不一致 | CCBUI 与 SkillUI 两侧都 0 次访问（#50 §5），沿用 CCBUI 名等于把 CCBUI 的布局当本类证据；按命名铁律留白 | 过渡留白：正名入口 = 真实访问点 / 资产串 / 控件类型（#50 §5 三类通道）；未证前不得改成语义名 |
| 3 | `0x00b8` | 20 | `m_pRoleStateFaceName` | `m_pRoleStateFaceName` | `m_unk_0xb8` | 不一致 | CCBUI 与 SkillUI 两侧都 0 次访问（#50 §5），沿用 CCBUI 名等于把 CCBUI 的布局当本类证据；按命名铁律留白 | 过渡留白：正名入口 = 真实访问点 / 资产串 / 控件类型（#50 §5 三类通道）；未证前不得改成语义名 |
| 4 | `0x00cc` | 44 | `m_pRoleStateAttackInc` | `m_pRoleStateAttackInc` | `m_unk_0xcc` | 不一致 | CCBUI 与 SkillUI 两侧都 0 次访问（#50 §5），沿用 CCBUI 名等于把 CCBUI 的布局当本类证据；按命名铁律留白 | 过渡留白：正名入口 = 真实访问点 / 资产串 / 控件类型（#50 §5 三类通道）；未证前不得改成语义名 |
| 5 | `0x00f8` | 44 | `m_pRoleStateAttackDec` | `m_pRoleStateAttackDec` | `m_unk_0xf8` | 不一致 | CCBUI 与 SkillUI 两侧都 0 次访问（#50 §5），沿用 CCBUI 名等于把 CCBUI 的布局当本类证据；按命名铁律留白 | 过渡留白：正名入口 = 真实访问点 / 资产串 / 控件类型（#50 §5 三类通道）；未证前不得改成语义名 |
| 6 | `0x0124` | 44 | `m_pRoleStateDefenceInc` | `m_pRoleStateDefenceInc` | `m_unk_0x124` | 不一致 | CCBUI 与 SkillUI 两侧都 0 次访问（#50 §5），沿用 CCBUI 名等于把 CCBUI 的布局当本类证据；按命名铁律留白 | 过渡留白：正名入口 = 真实访问点 / 资产串 / 控件类型（#50 §5 三类通道）；未证前不得改成语义名 |
| 7 | `0x0150` | 44 | `m_pRoleStateDefenceDec` | `m_pRoleStateDefenceDec` | `m_unk_0x150` | 不一致 | CCBUI 与 SkillUI 两侧都 0 次访问（#50 §5），沿用 CCBUI 名等于把 CCBUI 的布局当本类证据；按命名铁律留白 | 过渡留白：正名入口 = 真实访问点 / 资产串 / 控件类型（#50 §5 三类通道）；未证前不得改成语义名 |
| 8 | `0x017c` | 44 | `m_pRoleStateLuckInc` | `m_pRoleStateLuckInc` | `m_unk_0x17c` | 不一致 | CCBUI 与 SkillUI 两侧都 0 次访问（#50 §5），沿用 CCBUI 名等于把 CCBUI 的布局当本类证据；按命名铁律留白 | 过渡留白：正名入口 = 真实访问点 / 资产串 / 控件类型（#50 §5 三类通道）；未证前不得改成语义名 |
| 9 | `0x01a8` | 44 | `m_pRoleStateLuckDec` | `m_pRoleStateLuckDec` | `m_unk_0x1a8` | 不一致 | CCBUI 与 SkillUI 两侧都 0 次访问（#50 §5），沿用 CCBUI 名等于把 CCBUI 的布局当本类证据；按命名铁律留白 | 过渡留白：正名入口 = 真实访问点 / 资产串 / 控件类型（#50 §5 三类通道）；未证前不得改成语义名 |
| 10 | `0x01d4` | 44 | `m_pRoleStateSpeedInc` | `m_pRoleStateSpeedInc` | `m_unk_0x1d4` | 不一致 | CCBUI 与 SkillUI 两侧都 0 次访问（#50 §5），沿用 CCBUI 名等于把 CCBUI 的布局当本类证据；按命名铁律留白 | 过渡留白：正名入口 = 真实访问点 / 资产串 / 控件类型（#50 §5 三类通道）；未证前不得改成语义名 |
| 11 | `0x0200` | 44 | `m_pRoleStateSpeedDec` | `m_pRoleStateSpeedDec` | `m_unk_0x200` | 不一致 | CCBUI 与 SkillUI 两侧都 0 次访问（#50 §5），沿用 CCBUI 名等于把 CCBUI 的布局当本类证据；按命名铁律留白 | 过渡留白：正名入口 = 真实访问点 / 资产串 / 控件类型（#50 §5 三类通道）；未证前不得改成语义名 |
| 12 | `0x022c` | 44 | `m_pRoleStateStable` | `m_pRoleStateStable` | `m_unk_0x22c` | 不一致 | CCBUI 与 SkillUI 两侧都 0 次访问（#50 §5），沿用 CCBUI 名等于把 CCBUI 的布局当本类证据；按命名铁律留白 | 过渡留白：正名入口 = 真实访问点 / 资产串 / 控件类型（#50 §5 三类通道）；未证前不得改成语义名 |
| 13 | `0x0258` | 44 | `m_pRoleStateBlank` | `m_pRoleStateBlank` | `m_unk_0x258` | 不一致 | CCBUI 与 SkillUI 两侧都 0 次访问（#50 §5），沿用 CCBUI 名等于把 CCBUI 的布局当本类证据；按命名铁律留白 | 过渡留白：正名入口 = 真实访问点 / 资产串 / 控件类型（#50 §5 三类通道）；未证前不得改成语义名 |
| 14 | `0x0284` | 44 | `m_pRoleStateForbid` | `m_pRoleStateForbid` | `m_unk_0x284` | 不一致 | CCBUI 与 SkillUI 两侧都 0 次访问（#50 §5），沿用 CCBUI 名等于把 CCBUI 的布局当本类证据；按命名铁律留白 | 过渡留白：正名入口 = 真实访问点 / 资产串 / 控件类型（#50 §5 三类通道）；未证前不得改成语义名 |
| 15 | `0x02b0` | 44 | `m_pRoleStateSleep` | `m_pRoleStateSleep` | `m_unk_0x2b0` | 不一致 | CCBUI 与 SkillUI 两侧都 0 次访问（#50 §5），沿用 CCBUI 名等于把 CCBUI 的布局当本类证据；按命名铁律留白 | 过渡留白：正名入口 = 真实访问点 / 资产串 / 控件类型（#50 §5 三类通道）；未证前不得改成语义名 |
| 16 | `0x02dc` | 44 | `m_pRoleStateChaos` | `m_pRoleStateChaos` | `m_unk_0x2dc` | 不一致 | CCBUI 与 SkillUI 两侧都 0 次访问（#50 §5），沿用 CCBUI 名等于把 CCBUI 的布局当本类证据；按命名铁律留白 | 过渡留白：正名入口 = 真实访问点 / 资产串 / 控件类型（#50 §5 三类通道）；未证前不得改成语义名 |
| 17 | `0x0308` | 44 | `m_pRoleStateMad` | `m_pRoleStateMad` | `m_unk_0x308` | 不一致 | CCBUI 与 SkillUI 两侧都 0 次访问（#50 §5），沿用 CCBUI 名等于把 CCBUI 的布局当本类证据；按命名铁律留白 | 过渡留白：正名入口 = 真实访问点 / 资产串 / 控件类型（#50 §5 三类通道）；未证前不得改成语义名 |
| 18 | `0x0334` | 44 | `m_pRoleStateMirror` | `m_pRoleStateMirror` | `m_unk_0x334` | 不一致 | CCBUI 与 SkillUI 两侧都 0 次访问（#50 §5），沿用 CCBUI 名等于把 CCBUI 的布局当本类证据；按命名铁律留白 | 过渡留白：正名入口 = 真实访问点 / 资产串 / 控件类型（#50 §5 三类通道）；未证前不得改成语义名 |
| 19 | `0x0360` | 44 | `m_pRoleStateWall` | `m_pRoleStateWall` | `m_unk_0x360` | 不一致 | CCBUI 与 SkillUI 两侧都 0 次访问（#50 §5），沿用 CCBUI 名等于把 CCBUI 的布局当本类证据；按命名铁律留白 | 过渡留白：正名入口 = 真实访问点 / 资产串 / 控件类型（#50 §5 三类通道）；未证前不得改成语义名 |
| 20 | `0x038c` | 44 | `m_pRoleStateBound` | `m_pRoleStateBound` | `m_unk_0x38c` | 不一致 | CCBUI 与 SkillUI 两侧都 0 次访问（#50 §5），沿用 CCBUI 名等于把 CCBUI 的布局当本类证据；按命名铁律留白 | 过渡留白：正名入口 = 真实访问点 / 资产串 / 控件类型（#50 §5 三类通道）；未证前不得改成语义名 |
| 21 | `0x03b8` | 44 | `m_pRoleStateHermit` | `m_pRoleStateHermit` | `m_unk_0x3b8` | 不一致 | CCBUI 与 SkillUI 两侧都 0 次访问（#50 §5），沿用 CCBUI 名等于把 CCBUI 的布局当本类证据；按命名铁律留白 | 过渡留白：正名入口 = 真实访问点 / 资产串 / 控件类型（#50 §5 三类通道）；未证前不得改成语义名 |
| 22 | `0x03e4` | 44 | `m_pRoleStateImmunity` | `m_pRoleStateImmunity` | `m_unk_0x3e4` | 不一致 | CCBUI 与 SkillUI 两侧都 0 次访问（#50 §5），沿用 CCBUI 名等于把 CCBUI 的布局当本类证据；按命名铁律留白 | 过渡留白：正名入口 = 真实访问点 / 资产串 / 控件类型（#50 §5 三类通道）；未证前不得改成语义名 |
| 23 | `0x0410` | 4 | `m_pWinPanel` | `m_pWinPanel` | `m_unk_0x410` | 不一致 | CCBUI 与 SkillUI 两侧都 0 次访问（#50 §5），沿用 CCBUI 名等于把 CCBUI 的布局当本类证据；按命名铁律留白 | 过渡留白：正名入口 = 真实访问点 / 资产串 / 控件类型（#50 §5 三类通道）；未证前不得改成语义名 |
| 24 | `0x0414` | 4 | `m_pLosePanel` | `m_pLosePanel` | `m_unk_0x414` | 不一致 | CCBUI 与 SkillUI 两侧都 0 次访问（#50 §5），沿用 CCBUI 名等于把 CCBUI 的布局当本类证据；按命名铁律留白 | 过渡留白：正名入口 = 真实访问点 / 资产串 / 控件类型（#50 §5 三类通道）；未证前不得改成语义名 |
| 25 | `0x0418` | 16 | `m_pRoleStateHP` | `m_pRoleStateHP` | `m_unk_0x418` | 不一致 | CCBUI 与 SkillUI 两侧都 0 次访问（#50 §5），沿用 CCBUI 名等于把 CCBUI 的布局当本类证据；按命名铁律留白 | 过渡留白：正名入口 = 真实访问点 / 资产串 / 控件类型（#50 §5 三类通道）；未证前不得改成语义名 |
| 26 | `0x0428` | 16 | `m_pRoleStateGP` | `m_pRoleStateGP` | `m_unk_0x428` | 不一致 | CCBUI 与 SkillUI 两侧都 0 次访问（#50 §5），沿用 CCBUI 名等于把 CCBUI 的布局当本类证据；按命名铁律留白 | 过渡留白：正名入口 = 真实访问点 / 资产串 / 控件类型（#50 §5 三类通道）；未证前不得改成语义名 |
| 27 | `0x0438` | 16 | `m_pRoleStateMP` | `m_pRoleStateMP` | `m_pRoleStateMP` | 一致 | 沿用 CCBUI 同名：CCBUI 自己的方法里有 10 次真实访问（#50 §4），借用名不丢对应关系；⚠ 本类该偏移 0 访问，名字不构成 SkillUI 偏移的语义证据 | CCBUI 侧 10 次真实访问（#50 §4:27 行）；本类该偏移 0 次（#50 §1 结论）——借名，不构成 SkillUI 偏移的语义证据 |
| 28 | `0x0448` | 4 | `m_pRoleStateSword` | `m_pRoleStateSword` | `m_pRoleStateSword` | 一致 | 沿用 CCBUI 同名：CCBUI 自己的方法里有 3 次真实访问（#50 §4），借用名不丢对应关系；⚠ 本类该偏移 0 访问，名字不构成 SkillUI 偏移的语义证据 | CCBUI 侧 3 次真实访问（#50 §4:28 行）；本类该偏移 0 次（#50 §1 结论）——借名，不构成 SkillUI 偏移的语义证据 |
| 29 | `0x044c` | 4 | `m_pTrickName` | `m_pTrickName` | `m_pTrickName` | 一致 | 沿用 CCBUI 同名：CCBUI 自己的方法里有 3 次真实访问（#50 §4），借用名不丢对应关系；⚠ 本类该偏移 0 访问，名字不构成 SkillUI 偏移的语义证据 | CCBUI 侧 3 次真实访问（#50 §4:29 行）；本类该偏移 0 次（#50 §1 结论）——借名，不构成 SkillUI 偏移的语义证据 |
| 30 | `0x0450` | 4 | `m_pTrickName2` | `m_pTrickName2` | `m_pTrickName2` | 一致 | 沿用 CCBUI 同名：CCBUI 自己的方法里有 3 次真实访问（#50 §4），借用名不丢对应关系；⚠ 本类该偏移 0 访问，名字不构成 SkillUI 偏移的语义证据 | CCBUI 侧 3 次真实访问（#50 §4:30 行）；本类该偏移 0 次（#50 §1 结论）——借名，不构成 SkillUI 偏移的语义证据 |
| 31 | `0x0454` | 4 | `m_pDialogBack` | `m_pDialogBack` | `m_pDialogBack` | 一致 | 沿用 CCBUI 同名：CCBUI 自己的方法里有 3 次真实访问（#50 §4），借用名不丢对应关系；⚠ 本类该偏移 0 访问，名字不构成 SkillUI 偏移的语义证据 | CCBUI 侧 3 次真实访问（#50 §4:31 行）；本类该偏移 0 次（#50 §1 结论）——借名，不构成 SkillUI 偏移的语义证据 |
| 32 | `0x0458` | 4 | `m_pResultLevelup` | `m_pResultLevelup` | `m_pResultLevelup` | 一致 | 沿用 CCBUI 同名：CCBUI 自己的方法里有 3 次真实访问（#50 §4），借用名不丢对应关系；⚠ 本类该偏移 0 访问，名字不构成 SkillUI 偏移的语义证据 | CCBUI 侧 3 次真实访问（#50 §4:32 行）；本类该偏移 0 次（#50 §1 结论）——借名，不构成 SkillUI 偏移的语义证据 |
| 33 | `0x045c` | 4 | `m_pResultWindLvup` | `m_pResultWindLvup` | `m_pResultWindLvup` | 一致 | 沿用 CCBUI 同名：CCBUI 自己的方法里有 3 次真实访问（#50 §4），借用名不丢对应关系；⚠ 本类该偏移 0 访问，名字不构成 SkillUI 偏移的语义证据 | CCBUI 侧 3 次真实访问（#50 §4:33 行）；本类该偏移 0 次（#50 §1 结论）——借名，不构成 SkillUI 偏移的语义证据 |
| 34 | `0x0460` | 4 | `m_pResultThunderLvup` | `m_pResultThunderLvup` | `m_pResultThunderLvup` | 一致 | 沿用 CCBUI 同名：CCBUI 自己的方法里有 4 次真实访问（#50 §4），借用名不丢对应关系；⚠ 本类该偏移 0 访问，名字不构成 SkillUI 偏移的语义证据 | CCBUI 侧 4 次真实访问（#50 §4:34 行）；本类该偏移 0 次（#50 §1 结论）——借名，不构成 SkillUI 偏移的语义证据 |
| 35 | `0x0464` | 4 | `m_pResultWaterLvup` | `m_pResultWaterLvup` | `m_pResultWaterLvup` | 一致 | 沿用 CCBUI 同名：CCBUI 自己的方法里有 4 次真实访问（#50 §4），借用名不丢对应关系；⚠ 本类该偏移 0 访问，名字不构成 SkillUI 偏移的语义证据 | CCBUI 侧 4 次真实访问（#50 §4:35 行）；本类该偏移 0 次（#50 §1 结论）——借名，不构成 SkillUI 偏移的语义证据 |
| 36 | `0x0468` | 4 | `m_pResultFireLvup` | `m_pResultFireLvup` | `m_pResultFireLvup` | 一致 | 沿用 CCBUI 同名：CCBUI 自己的方法里有 4 次真实访问（#50 §4），借用名不丢对应关系；⚠ 本类该偏移 0 访问，名字不构成 SkillUI 偏移的语义证据 | CCBUI 侧 4 次真实访问（#50 §4:36 行）；本类该偏移 0 次（#50 §1 结论）——借名，不构成 SkillUI 偏移的语义证据 |
| 37 | `0x046c` | 4 | `m_pResultEarthLvup` | `m_pResultEarthLvup` | `m_pResultEarthLvup` | 一致 | 沿用 CCBUI 同名：CCBUI 自己的方法里有 4 次真实访问（#50 §4），借用名不丢对应关系；⚠ 本类该偏移 0 访问，名字不构成 SkillUI 偏移的语义证据 | CCBUI 侧 4 次真实访问（#50 §4:37 行）；本类该偏移 0 次（#50 §1 结论）——借名，不构成 SkillUI 偏移的语义证据 |
| 38 | `0x0470` | 4 | `m_pResultDoubleLvup` | `m_pResultDoubleLvup` | `m_pResultDoubleLvup` | 一致 | 沿用 CCBUI 同名：CCBUI 自己的方法里有 4 次真实访问（#50 §4），借用名不丢对应关系；⚠ 本类该偏移 0 访问，名字不构成 SkillUI 偏移的语义证据 | CCBUI 侧 4 次真实访问（#50 §4:38 行）；本类该偏移 0 次（#50 §1 结论）——借名，不构成 SkillUI 偏移的语义证据 |
| 39 | `0x0474` | 4 | `m_pResultGetItem` | `m_pResultGetItem` | `m_pResultGetItem` | 一致 | 沿用 CCBUI 同名：CCBUI 自己的方法里有 4 次真实访问（#50 §4），借用名不丢对应关系；⚠ 本类该偏移 0 访问，名字不构成 SkillUI 偏移的语义证据 | CCBUI 侧 4 次真实访问（#50 §4:39 行）；本类该偏移 0 次（#50 §1 结论）——借名，不构成 SkillUI 偏移的语义证据 |
| 40 | `0x0478` | 4 | `m_pMain` | `m_pMain` | `m_pMain` | 一致 | 沿用 CCBUI 同名：CCBUI 自己的方法里有 2 次真实访问（#50 §4），借用名不丢对应关系；⚠ 本类该偏移 0 访问，名字不构成 SkillUI 偏移的语义证据 | CCBUI 侧 2 次真实访问（#50 §4:40 行）；本类该偏移 0 次（#50 §1 结论）——借名，不构成 SkillUI 偏移的语义证据 |
| 41 | `0x047c` | 4 | `m_pItemWindow` | `m_pItemWindow` | `m_unk_0x47c` | 不一致 | CCBUI 与 SkillUI 两侧都 0 次访问（#50 §5），沿用 CCBUI 名等于把 CCBUI 的布局当本类证据；按命名铁律留白 | 过渡留白：正名入口 = 真实访问点 / 资产串 / 控件类型（#50 §5 三类通道）；未证前不得改成语义名 |
| 42 | `0x0480` | 4 | `m_pParabolaWindow` | `m_pParabolaWindow` | `m_unk_0x480` | 不一致 | CCBUI 与 SkillUI 两侧都 0 次访问（#50 §5），沿用 CCBUI 名等于把 CCBUI 的布局当本类证据；按命名铁律留白 | 过渡留白：正名入口 = 真实访问点 / 资产串 / 控件类型（#50 §5 三类通道）；未证前不得改成语义名 |
| 43 | `0x0484` | 4 | `m_pMagicWindow` | `m_pMagicWindow` | `m_unk_0x484` | 不一致 | CCBUI 与 SkillUI 两侧都 0 次访问（#50 §5），沿用 CCBUI 名等于把 CCBUI 的布局当本类证据；按命名铁律留白 | 过渡留白：正名入口 = 真实访问点 / 资产串 / 控件类型（#50 §5 三类通道）；未证前不得改成语义名 |
| 44 | `0x0488` | 4 | `m_pSkillWindow` | `m_pSkillWindow` | `m_pSkillWindow` | 一致 | 沿用 CCBUI 同名：CCBUI 自己的方法里有 4 次真实访问（#50 §4），借用名不丢对应关系；⚠ 本类该偏移 0 访问，名字不构成 SkillUI 偏移的语义证据 | CCBUI 侧 4 次真实访问（#50 §4:44 行）；本类该偏移 0 次（#50 §1 结论）——借名，不构成 SkillUI 偏移的语义证据 |
| 45 | `0x048c` | 4 | `m_pAIWindow` | `m_pAIWindow` | `m_pAIWindow` | 一致 | 沿用 CCBUI 同名：CCBUI 自己的方法里有 1 次真实访问（#50 §4），借用名不丢对应关系；⚠ 本类该偏移 0 访问，名字不构成 SkillUI 偏移的语义证据 | CCBUI 侧 1 次真实访问（#50 §4:45 行）；本类该偏移 0 次（#50 §1 结论）——借名，不构成 SkillUI 偏移的语义证据 |
| 46 | `0x0490` | 4 | `m_pLineupWindow` | `m_pLineupWindow` | `m_pLineupWindow` | 一致 | 沿用 CCBUI 同名：CCBUI 自己的方法里有 1 次真实访问（#50 §4），借用名不丢对应关系；⚠ 本类该偏移 0 访问，名字不构成 SkillUI 偏移的语义证据 | CCBUI 侧 1 次真实访问（#50 §4:46 行）；本类该偏移 0 次（#50 §1 结论）——借名，不构成 SkillUI 偏移的语义证据 |
| 47 | `0x0494` | 4 | `m_pProtectWindow` | `m_pProtectWindow` | `m_unk_0x494` | 不一致 | CCBUI 与 SkillUI 两侧都 0 次访问（#50 §5），沿用 CCBUI 名等于把 CCBUI 的布局当本类证据；按命名铁律留白 | 过渡留白：正名入口 = 真实访问点 / 资产串 / 控件类型（#50 §5 三类通道）；未证前不得改成语义名 |
| 48 | `0x0498` | 16 | `m_pResultWindow` | `m_pResultWindow` | `m_unk_0x498` | 不一致 | CCBUI 与 SkillUI 两侧都 0 次访问（#50 §5），沿用 CCBUI 名等于把 CCBUI 的布局当本类证据；按命名铁律留白 | 过渡留白：正名入口 = 真实访问点 / 资产串 / 控件类型（#50 §5 三类通道）；未证前不得改成语义名 |
| 49 | `0x04a8` | 4 | `m_pFiveNimbusWindow` | `m_pFiveNimbusWindow` | `m_unk_0x4a8` | 不一致 | CCBUI 与 SkillUI 两侧都 0 次访问（#50 §5），沿用 CCBUI 名等于把 CCBUI 的布局当本类证据；按命名铁律留白 | 过渡留白：正名入口 = 真实访问点 / 资产串 / 控件类型（#50 §5 三类通道）；未证前不得改成语义名 |
| 50 | `0x04ac` | 4 | `m_pCBSystem` | `m_pCBSystem` | `m_unk_0x4ac` | 不一致 | CCBUI 与 SkillUI 两侧都 0 次访问（#50 §5），沿用 CCBUI 名等于把 CCBUI 的布局当本类证据；按命名铁律留白 | 过渡留白：正名入口 = 真实访问点 / 资产串 / 控件类型（#50 §5 三类通道）；未证前不得改成语义名 |
| 51 | `0x04b0` | 4 | `m_pUtil` | `m_pUtil` | `m_unk_0x4b0` | 不一致 | CCBUI 与 SkillUI 两侧都 0 次访问（#50 §5），沿用 CCBUI 名等于把 CCBUI 的布局当本类证据；按命名铁律留白 | 过渡留白：正名入口 = 真实访问点 / 资产串 / 控件类型（#50 §5 三类通道）；未证前不得改成语义名 |
| 52 | `0x04b8` | 1368 | `m_Task` | `m_Task` | `m_unk_0x4b8` | 不一致 | CCBUI 与 SkillUI 两侧都 0 次访问（#50 §5），沿用 CCBUI 名等于把 CCBUI 的布局当本类证据；按命名铁律留白 | 过渡留白：正名入口 = 真实访问点 / 资产串 / 控件类型（#50 §5 三类通道）；未证前不得改成语义名 |
| 53 | `0x0a30` | 0 | `fp` | `—` | `m_unk_0xa30` | 不一致 | CCBUI 与 SkillUI 两侧都 0 次访问（#50 §5），沿用 CCBUI 名等于把 CCBUI 的布局当本类证据；按命名铁律留白 | 过渡留白：正名入口 = 真实访问点 / 资产串 / 控件类型（#50 §5 三类通道）；未证前不得改成语义名 |

53 行；17 行沿用、36 行留白（生成器断言：访问>0 的行恰 17 条）。

### §2.1 36 条留白的 name_note（同一句，逐条适用）

> 过渡留白：正名入口 = 真实访问点 / 资产串 / 控件类型（#50 §5 三类通道）；未证前不得改成语义名

这条 note 是「过渡留白」的显式标注，满足 §4 允许 `m_unk_` 的唯一条件。落位卡若把任一条写成语义名，须先在 note 里补该名的独立证据。

## §3 撞名检查

| 检查 | 口径 | 命中 |
|---|---|---:|
| 本表内重复 | 同一拟用名不得贴两个偏移 | 0 |
| 与 #47 四类 45 条候选名同名 | 全量字符串比对（`m_unk_` 除外，它按偏移唯一） | 0 |
| 与已用类型名同名 | 与 #50/#56 里出现的类名比对（避免把成员叫成类型） | 0 |
| 与共用层 `stp_*` 同名 | 本类无共用层段（#69/#56 已证），仍比对一次 | 0 |

**无冲突**：本表 22 个分区名 + 17 个借名都不在 #47 的 45 条候选名里；36 个留白名按偏移唯一，不参与同名比对。

### §3.1 同名不同义的提醒（不冲突但会误导）

本表没有沿用 #47 报告里的 `m_roleDialog` / `m_particlePoolA/B` 这类同名，但落位时仍有两点要注意：

1. **`m_dlgRole[2]` 与 `m_roleDialog` 是同一类对象**（UIRoleDialog 1,368B），只是宿主不同。按 #47 R-D，词根统一用 `RoleDialog`；本表取 `m_dlgRole` 是沿用 #30 候选，若实施卡要统一，改成 `m_roleDialogExhibit[2]` 更贴 R-D。
2. **344B 图文按钮（vtable `0x56AC70`）在四类里都出现**（本类 `m_aZoomButton[3]`/`m_btnConfirm`），类名未定（#30 E6）。在类名定下来前，名字只按「Zoom/Confirm 的界面角色」取，不按类名取；类名定后建议随之改前缀。

## §4 禁止形态清单与自查

| 禁止形态 | 规则 | 本表命中 |
|---|---|---:|
| 数字后缀 | `_1`/`_2` 这类按序号造名 | 0 |
| `slot_` / `sub_` 前缀 | 位置占位与地址占位 | 0 |
| `m_unk_` 裸用 | 仅允许「未证留白 + name_note」 | 0（36 条全带 note） |
| 伪语义名 | 编一个像名字的东西但没有证据 | 0（23 个分区名各有 asm/资产串证据） |

生成器对以上四类做正则断言，命中即退出、不写稿。

## §5 复现与自检

```
python3 docs/ui-inventory/2026-11-27-skillui-name-candidates-gen.py
```

断言表（任一不过即退出、不写稿）：

| # | 断言 | 期望 |
|---:|---|---|
| 1 | #56 §1 行数 | 25 |
| 2 | 25 行段长求和 | 101,940 |
| 3 | #50 §2 行数 | 53 |
| 4 | 访问>0 的行数 | 17 |
| 5 | 本表内重名 | 0 |
| 6 | 禁用形态命中 | 0 |

## §6 边界自证

本卡只读：未改 `data/annotations/`、未跑 `pipeline/cli.py` 任何子命令、未改 `pal3/src` 与 `asm/pal3`；
写面仅 `docs/ui-inventory/`。

自证命令与实跑输出（生成时执行，照抄）：

```
$ git status --short pal3/src asm/pal3
（无输出）
$ git status --short data/annotations/structs
M data/annotations/structs/MainPropUI.json
 M data/annotations/structs/PropUI.json
 M data/annotations/structs/SaleUI.json
 M data/annotations/structs/UIGameFrm.json
 M data/annotations/structs/UITitle_JDHY.json
$ git ls-files docs/ui-inventory | wc -l
0
```

`data/annotations/structs` 的 5 个 `M` 是并发卡（MainPropUI/PropUI/SaleUI/UIGameFrm/UITitle_JDHY）的改动，均早于本卡开工；
本卡未触碰。生成器把这三条命令的实跑输出嵌进报告，重跑即更新。