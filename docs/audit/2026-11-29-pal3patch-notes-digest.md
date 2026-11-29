# PAL3patch notes 全量吸收分析（107 文件索引·候选事实表·三态对账）

生成时间：2026-11-29（Asia/Shanghai）｜任务：#99（tsk_01M8K2Q354D6J5MTE2A4TP，承宇）
输入：`thirdparty/PAL3patch/notes/`（107 文件）｜输出：本文件 + `data/status/pal3patch_notes_index_20261129.json` + `data/status/pal3patch_notes_claims_20261129.json`
边界：不改 `data/annotations/`（零写入）、不跑 apply/export/codegen/match；PDB 属 PAL3A.exe，仅作跨版本参考，不作 PAL3 证据（用户纪律：不允许用 PDB 直接覆盖 annotation）。

## §0 口径
- 行数/字节：逐文件 `len(raw bytes)` 与 `splitlines()` 之和；目录级 `du -sb` 含目录项，单独列，不与内容字节和混用。
- 宽口径：地址行=行内含 `0x[0-9A-Fa-f]{3,}`；Class::method 行=行内含 `[A-Za-z_]\w*::`；并集=任一命中。
- 窄口径：地址行=行内含 `0x[0-9A-Fa-f]{6,}`；Class::method 行=行内含 `[A-Za-z_]\w*::\w+`；并集=任一命中。
- 六类归属：地址 / 偏移与宽度 / 函数归属 / 调用与数量 / 行为流程 / 已修bug说明。
- 验证法三值：具体 VA/XREF（有可执行地址与指令形态可查）/ 需 IDA（PAL3 侧有可定位 VA，写 VA 与要查的指令形态）/ 纯行为描述·不可验证（无地址锚点，或命题本身是叙述性行为）。

## §1 规模与主题
- 文件 **107** 个（pal3 98 个 / 218,878B；pal3a 9 个 / 14,434B）；内容字节合计 **233,312B**、行数 **3,840**；`du -cb` 逐文件合计 233,312B（与索引 bytes_total 一致）；`du -sb` 目录 245,600B（含目录项，单列）。

| 主题（canonical） | 文件数 |
|---|---:|
| 引擎缺陷/修复 | 19 |
| UI逻辑 | 17 |
| 插件框架 | 11 |
| 游戏逻辑 | 11 |
| 补丁工程 | 10 |
| 工具/构建 | 8 |
| 内存布局 | 7 |
| 文件格式 | 7 |
| 逆向方法 | 6 |
| 其他 | 5 |
| 资源/纹理 | 4 |
| 音频/视频 | 2 |

重点文件（按候选条数）：

| 文件 | 候选数 |
|---|---:|
| `pal3/notes20160829.txt` | 17 |
| `pal3/notes20170716.txt` | 11 |
| `pal3/notes20170123.txt` | 7 |
| `pal3/notes20170218.txt` | 7 |
| `pal3/notes20160710.txt` | 6 |
| `pal3/notes20160818.txt` | 6 |
| `pal3/notes20160906.txt` | 6 |
| `pal3/notes20170109.txt` | 6 |

## §2 吸收策略
- **可直接吸收（有 PAL3 函数地址锚点）**：6 条 notes 明确给出 PAL3 函数 VA 与命名/动作（§6.1），可进 #88 的增量候选，但必须先做 PAL3 侧指令/调用证据，不能凭 notes 文字直接写注解。
- **需先定位（有类名/函数名但无 PAL3 VA）**：候选表里 `需 IDA` 仅 3 条（有 PAL3 注解地址表可查）；其余 89 条无地址锚点，归「纯行为描述·不可验证」，只作背景，不产生注解动作。
- **仅背景/排除**：调用与数量、行为流程、已修 bug 说明只用于解释现象，不作为布局/归属证据；`known_issues.txt` 整篇排除（§5）。

## §3 候选事实表统计（134 条）

| 六类 | 条数 |
|---|---:|
| 地址 | 1 |
| 偏移与宽度 | 54 |
| 函数归属 | 55 |
| 调用与数量 | 19 |
| 行为流程 | 0 |
| 已修bug说明 | 5 |
| **合计** | **134** |

| 验证法 | 条数 |
|---|---:|
| 具体 VA/XREF | 42 |
| 需 IDA | 3 |
| 纯行为描述·不可验证 | 89 |

| 口径 | 地址行 | Class::method 行 | 并集 |
|---|---:|---:|---:|
| 宽 | 57 | 79 | 136 |
| 窄 | 37 | 74 | 111 |

说明：134 是草稿抽出的候选条目数（原分三类：成员语义 75 / 内存布局 55 / 游戏缺陷 4）；本次按六类重分（函数归属 55 / 偏移与宽度 54 / 调用与数量 19 / 已修bug说明 5 / 地址 1）。宽窄行数是**全 notes 行**的口径统计，不是 134 的子集。


### §3.1 候选样例（12 条，全表见 JSON）

| 文件:行 | 原文片段（截断） | 六类 | 验证法 |
|---|---|---|---|
| `pal3/known_issues.txt:50` | FIXED: 窗口化分辨率设为1900x1000时，战斗画面字体medium大小，会出现找不到对应大小的情况 | 已修bug说明 | 具体 VA/XREF |
| `pal3/notes20160710.txt:12` | f1f500d877baabd03e04d0c69dbc5633  修正版，应该只是改变了DLL的默认基址。由0改为了0 | 偏移与宽度 | 具体 VA/XREF |
| `pal3/notes20160809.txt:15` | 首先用IDirect3DVertexBuffer9::Lock锁定一块大小为168字节的顶点缓存 | 函数归属 | 纯行为描述·不可验证 |
| `pal3/notes20160818.txt:16` | 还有一点处理与PAL3A不同，就是RenderTarget::End中调用了GetSurfaceLevel但是没有Rel | 调用与数量 | 纯行为描述·不可验证 |
| `pal3a/notes20170704.txt:34` | 但是.rdata靠末尾的0x56F20C处有一个字符串“BugslayerUtil.dll”在那里 | 地址 | 具体 VA/XREF |
| `pal3/known_issues.txt:114` | DONE: 很有可能出现用到GBENGINE.DLL中的地址却忘记加gboffset的情况。可以通过将gbengine重 | 已修bug说明 | 具体 VA/XREF |
| `pal3/notes20160713.txt:75` | 0x1000（即SizeOfHeaders）: | 偏移与宽度 | 具体 VA/XREF |
| `pal3/notes20160815.txt:5` | init          0x004BDB7B    0x004BDBC0 | 偏移与宽度 | 具体 VA/XREF |
| `pal3/notes20160815.txt:6` | screenshot    0x00406DA2    0x00406E6B/????????（可能多个） | 偏移与宽度 | 具体 VA/XREF |
| `pal3/notes20160815.txt:7` | movieframe    0x0053C49D    0x0053C512/????????（可能多个） | 偏移与宽度 | 具体 VA/XREF |
| `pal3/notes20160829.txt:52` | 0x0056A6EC, | 偏移与宽度 | 具体 VA/XREF |
| `pal3/notes20160829.txt:53` | 0x0056B070, | 偏移与宽度 | 具体 VA/XREF |

## §4 三态对账

### §4.1 疑似冲突待裁（6 条）

| # | notes 原文（文件:行） | 现有注解值（PAL3） | 为什么待裁 |
|---:|---|---|---|
| 1 | `pal3/known_classes.txt:2`「【PAL3A独有而PAL3没有的类】CG_*」 | `CG_Scene` binary_size 474200、34 成员、0 方法 | 注解存在该类，与 notes 断言「PAL3 没有」相反；是注解误收 PAL3A 类，还是 notes 指狭义的某族，需 PAL3 侧 ctor/xref 证据 |
| 2 | 同上 | `CG_Edit` 120、18 成员、0 方法 | 同上 |
| 3 | 同上 | `CG_UI` 39240、63 成员、0 方法 | 同上 |
| 4 | 同上 | `CG_Entry` 204、11 成员、2 方法（0x0042c920 GetCGEntry、0x00430180 InitSceneScriptLoader） | 同上；且两个方法地址是 PAL3 地址，需要函数体/调用点证据判是否真的 PAL3 代码 |
| 5 | 同上 | `CG_Scene_ArrayErase` 4、1 成员、0 方法 | 同上 |
| 6 | `pal3/notes20160924.txt:3`「可以直接利用PAL3中现成的PrepareDir()函数，位置0x00538320」 | 0x00538320 = `Actor::EnsureDirectory` | 同一 VA 两个名字/语义：notes 叫 PrepareDir（建目录），注解叫 EnsureDirectory；需读该函数体与调用点判归属，不能凭名字定 |

### §4.2 为什么不在这轮裁决
- 6 条里 5 条是「类是否存在」的层级问题：notes 是人工笔记、没有写它们依据的二进制证据；注解是 IDB 产物但没有本轮的 PAL3 反汇编复核。裁决需要 IDA 侧证据：类构造函数的 vptr 写入、成员访问偏移、调用点（谁 new/引用该类）。
- 第 6 条需要函数体级证据：0x538320 的实际行为（是建目录、还是别的 Ensure* 语义）、调用者，以及 PAL3 里是否有同址的 PrepareDir 符号。
- PAL3A 的 PDB/XML 不能直接用于裁决 PAL3 同名类（跨二进制地址空间不同，用户已两次强调）。
- 因此本轮只登记「待裁」，给出双方现值与需要补的证据类型，不在 notes 侧单方面改注解。

## §5 排除清单
- `pal3/known_issues.txt`（171 行）：整篇为已修/未修游戏与补丁 bug 描述（GAME BUG / PATCH BUG 两段），对象是 PAL3patch 行为而非 PAL3 函数语义；无布局/偏移/归属事实。候选表中 3 条来自该文件的条目已标「已修bug说明」，保留在表内仅作排除示例，不进入吸收。
- 另 2 条已修 bug 说明来自 `pal3/notes20160818.txt:27`（gbGfxManager_D3D::SetRenderTarget 有 bug 重写）与 `pal3a/notes20170704.txt:34`（.rdata 字符串 BugslayerUtil.dll）——后者实为字符串位置，已按「地址」类保留，不并入已修 bug。

## §6 未吸收新增清单（按价值）

### §6.1 notes 给出 PAL3 函数 VA 的 6 条（可做增量证据）

| VA | notes 命名/动作 | 原文位置 | 建议验证 |
|---|---|---|---|
| 0x4029c0 | AddFile（CPK 加文件） | pal3/notes20170716.txt:226 | 查 0x4029c0 函数体的 lzo 解压/写文件调用与 xref；确认入参/返回值 |
| 0x403460 | append_data_to_cpkfile（写数据） | pal3/notes20170716.txt:227 | 查调用点是否来自 AddFile；确认写文件 API 序列 |
| 0x406da2 | screenshot | pal3/notes20160815.txt:6 | 查函数体是否抓屏/保存；对照 0x406e6b 的第二个入口 |
| 0x4bdb7b | init | pal3/notes20160815.txt:5 | 查初始化序列与调用时机（启动路径） |
| 0x538320 | PrepareDir（建目录） | pal3/notes20160924.txt:3 | 与 §4.1 第 6 条同一项：先解冲突再吸收 |
| 0x53c49d | movieframe | pal3/notes20160815.txt:7 | 查是否 Bink/动画帧播放；0x53c512 为另一入口 |

### §6.2 名字有、PAL3 地址待定位的高价值条目（只登记，不吸收）
- C3DSpark 族（notes 多次提到）：`C3DSpark::LoadRes` / `Init` / `Render` / `Release` 等（RVA 0x21ba24/0x21c06a/0x21c25c/0x21c2e6/0x21c3f5/0x21c43a/0x21c6c3，属 PAL3A，不能当 PAL3 VA）。
- CCBAIWindow 族：0x2d55b4/0x2d5b49/0x2d5dd4（PAL3A），需在 PAL3 侧按符号名/调用点另找。
- `CCBStage` 交互表（notes 里的字段偏移/行为描述），需 PAL3 CCBStage 构造函数与成员访问复核后才能进注解。

## §7 复现命令
```bash
# 1) 规模（107 文件 / 233312B / 3840 行）
find thirdparty/PAL3patch/notes -type f -print0 | du -cb --files0-from=- | tail -1
python3 -c "import json;d=json.load(open('data/status/pal3patch_notes_index_20261129.json'));print(len(d['entries']),d['meta']['bytes_total'],d['meta']['lines_total'])"; du -sb thirdparty/PAL3patch/notes
# 2) 候选（134 / 六类 / 三值）
python3 -c "import json;d=json.load(open('data/status/pal3patch_notes_claims_20261129.json'));print(d['meta']['claims'],d['meta']['categories'],d['meta']['verify_kinds'])";
# 3) 宽窄口径（全 notes 行）
grep -rcE "0x[0-9A-Fa-f]{3,}" thirdparty/PAL3patch/notes | awk -F: '{s+=$2} END{print "wide_addr",s}'
grep -rcE "0x[0-9A-Fa-f]{6,}" thirdparty/PAL3patch/notes | awk -F: '{s+=$2} END{print "narrow_addr",s}'
```

## §8 边界、自查与待办
- `data/annotations/` 零改动；`thirdparty/PAL3patch/notes/` 只读；本轮只新建 3 个本卡路径。
- 134 条中 89 条无地址锚点：不冒充「需 IDA」（需 IDA 必须是 PAL3 有 VA 可查、能写指令形态的 3 条）。
- §4.1 的 6 条冲突是「待裁」不是「已证」；需要 PAL3 反汇编证据（构造/vptr/调用点/函数体），PAL3A 的 PDB 不作证。
- 下一步（#88 可消费）：§6.1 的 6 条 VA 可做 xref/函数体复核；C3DSpark/CCBAIWindow 族须先在 PAL3 侧定位地址。
