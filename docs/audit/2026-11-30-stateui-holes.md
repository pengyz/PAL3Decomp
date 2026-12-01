# StateUI 洞逐洞定界与可建模性判定（2026-11-30）

Task: `tsk_01M8KA5NQPXNKHFPZVYVZP`
产物：`data/status/stateui_holes_20261130.json`（本报告同目录）
边界：只读。未改 `data/annotations/`、`original/`，未跑 apply/export/codegen/probe/match。

## 0. 摘要

- StateUI（`binary_size=171244`）当前 6 处洞，**合计 296B**：`0x11b0–0x11c0`(16)、`0x25b88–0x25c08`(128)、`0x25c38–0x25c48`(16)、`0x26398–0x263ac`(20)、`0x2699c–0x269f0`(84)、`0x27340–0x27360`(32)。
- **口径漂移（必须先说）**：卡面 `12,139B/6` 是 2026-11-27 #151 尺寸修正后的读数；2026-11-28 #161 整表替换后为 **296B/6**。来源：#151 报告 `data/status/r151_stateui_size_attribution_20261127.md:11`、`:90`（2,895B/5段→12,139B/6段，单段 `0x278d0–0x29cec`，`??_L 5×0x798`）；#161 报告 `data/status/r161_stateui_table_replace_20261128.md:13`（12,139B/6段→296B/6段，目标297B，census 4B 粒度把 `0x25c37` 起算成 `0x25c38` 少1B）。本报告按**当前 296B**交付，不凑 12,139。
- 六洞全部有 StateUI 方法级访问（不是编译器 padding）；三态：**可建模（类型确定）3**（H1/H3/H4）、**可建模（字段视图，类型待裁）3**（H2/H5/H6）、证据不足 0、padding 0。
- 先动建议：**H4 `int[5]`（20B）+ H1 `tagRECT`（16B）**，合计 36B/296B=**12.2%**，零类型裁决风险；H2/H5/H6 共 244B（82.4%）需先裁「数组少1/布局复用」模型。

## 1. 口径与数据源

| 项 | 值 |
|---|---|
| 类尺寸 | 171244（`data/annotations/structs/StateUI.json`） |
| 基类 | `UIListBox@0` |
| 成员 | 20（当前注解） |
| 洞普查 | `data/status/struct_holes_20261125.json`：`hole_bytes=296,total_holes=6,vptr_slot_exempt=true`；`_meta` 195类/870516B/892处 |
| 指令 | `data/status/_disasm_cache.txt`（全库 `[reg+disp32]` 扫描缓存，行号为该文件行号） |
| 伪代码 | `asm/pal3/decomp/StateUI_*.json`（Hex-Rays，已按当前注解渲染） |
| 访问归属 | 只统计 StateUI 方法（`StateUI.json.methods` 地址）内部的指令；同偏移其他类（LineupUI/MainPropUI/CCBAI 等）的访问已剔除，避免“偏移相同即同源”的误判 |

说明：Hex-Rays 里的 `m_unk_0x266a4[5]`、`m_unk_0x13788[128]` 这类下标，是**用我们已声明的数组类型渲染**出来的；机器码实际是固定 `disp32` 偏移（如 `[esi+0x269ec]`），不是真索引。判断数组只看机器码里有没有 `[base+index*size+disp]`。

## 2. 逐洞

### H1 `0x11b0–0x11c0`（16B，5.4%）

- 访问：`StateUI::RebuildNavPage(0x484810)` 43 次，偏移 `0x11b0/0x11b4/0x11b8/0x11bc`。
- 证据：
  - `_disasm_cache.txt:168584` `4848ea: lea edi,[esi+0x11b0]`
  - `_disasm_cache.txt:168587` `4848fc: mov DWORD PTR [esi+0x11b8],0x94`
  - `StateUI_RebuildNavPagevoid_00484810.json:80-97`：写 `38/546/148/596`，随后按 RECT 使用（`m_viewRect.left=38+35`、`top=546+5`、`right=148−36`、`bottom=596−5`），并 `UIWnd::SetRect(...,&m_unk_0x1118+1)`。
- 判定：**可建模（类型确定）= tagRECT**；`left/top/right/bottom` 分别 @0x11b0/0x11b4/0x11b8/0x11bc。证据强度：4 个 dword 写 + 使用侧四项全对上。

### H2 `0x25b88–0x25c08`（128B，43.2%）

- 访问：`RebuildNavPage` 32 次，偏移 `0x25b88..0x25bbc` 连续 dword。
- 证据：
  - `_disasm_cache.txt:168605` `484942: mov DWORD PTR [esi+0x25b8c],ecx`
  - `_disasm_cache.txt:168608` `48494d: mov DWORD PTR [esi+0x25b88],edx`
  - `StateUI_RebuildNavPagevoid_00484810.json:94-97/111-114/128-131/150-153/180-183`：以 `m_unk_0x13788[128]` 的 `m_viewRect`、`m_tempy/m_tempx`、`m_helix_rx/m_helix_ry`、`_H/_W`、`view_radiusX/Y` 等字段访问。
- 判定：**可建模（字段视图，类型待裁）**——字段偏移与 `UIParticle` 前 `0x80` 完全同构，但 `UIParticle` 全长 584B，`0x25c08` 起已是下一成员，不能把数组长度改成129（会与后续成员重叠）。需裁决是「UIParticle 数组少1」还是「独立同前缀小结构」。

### H3 `0x25c38–0x25c48`（16B，5.4%）

- 访问：`StateUI::CreatePreviewScene(0x483650)` 4 次，`0x25c38/3c/40/44`。
- 证据：
  - `_disasm_cache.txt:167352` `4838b8: lea eax,[esi+0x25c38]`
  - `_disasm_cache.txt:167359` `4838cf: mov DWORD PTR [esi+0x25c40],0x1e8`
  - `StateUI_CreatePreviewSceneRoleStatePanel_00483650.json:126-137`：写 `0/0/488/110` 后，把 `&m_unk_0x25c08[48]`（=0x25c38）作为 rect 传给 `&m_unk_0x25c48` 的虚函数。
- 判定：**可建模（类型确定）= tagRECT**（left=0,top=0,right=488,bottom=110）。

### H4 `0x26398–0x263ac`（20B，6.8%）

- 访问：`StateUI::UpdateVisibility(0x484660)` 6 次，`0x26398..0x263a8`。
- 证据：
  - `_disasm_cache.txt:168428` `48470a: mov DWORD PTR [esi+eax*4+0x26398],ebp`（**真数组索引**，eax=0..4）
  - `_disasm_cache.txt:168441` `48473f: mov DWORD PTR [ebx],edx`（ebx=0x26398）
  - `StateUI_UpdateVisibilityvoid_00484660.json:36-55`：`v7=(int*)&m_unk_0x25ce0[1720]`，循环写 `*v7=v12; ++v7`，共5次（`v5<5`）。
- 判定：**可建模（类型确定）= int[5]**；元素个数来源=洞长 20B=5×4B + 循环 5 次 + 索引写；语义=可见槽位顺序（`v12` 递增）。

### H5 `0x2699c–0x269f0`（84B，28.4%）

- 访问：`CreatePreviewScene` 22、`UpdateVisibility` 10、`GetSlotRect` 6、`OnMessage` 5、`FindChild` 4、`RefreshFromAtts` 1，合计48次；偏移覆盖 `0x2699c..0x269ec`。
- 证据：
  - `_disasm_cache.txt:168405` `4846a5: lea ecx,[esi+0x2699c]`
  - `_disasm_cache.txt:168390` `484673: mov DWORD PTR [esi+0x269ec],eax`
  - `StateUI_CreatePreviewSceneRoleStatePanel_00483650.json:139-166/325-335`、`StateUI_UpdateVisibilityvoid_00484660.json:17/29-59`：均以 `m_unk_0x266a4[5]`（容器字段 `.m_rect/.m_fontcolor/.m_childs/.UIFrameWnd+20`）访问。
- 判定：**可建模（字段视图，类型待裁）**——字段偏移与 UIFrameContainer 前缀一致（已知用到 +0x00 起的元素头、+0x04、+0x10、+0x2c、+0x50），但 84B 后即 `UIRoleDialog(0x269f0)`；完整第6元素需152B，放不下 ⇒ 不能把 `UIFrameContainer[5]` 扩成 [6]，需裁决「数组少1/内存复用/独立小结构」。

### H6 `0x27340–0x27360`（32B，10.8%）

- 访问：`RefreshStatsDisplay(0x485980)` 14 次（`0x27340..0x2735c`）、`Update(0x485230)` 1 次 `lea ebp,[esi+0x27348]`。
- 证据：
  - `_disasm_cache.txt:169862` `48598b: lea eax,[esi+0x27340]`
  - `_disasm_cache.txt:169934` `485a7c: mov BYTE PTR [esi+0x27340],0x1`
  - `_disasm_cache.txt:169690` `48573e: lea ebp,[esi+0x27348]`
  - `StateUI_RefreshStatsDisplayvoid_00485980.json:153-164`：`m_unk_0x27048[5].UIWnd` 按 `v7` 逐 byte 读，`v7<6`。
- 判定：**可建模（字段视图，类型待裁）**——形态=`6×byte 标志（0x27340–45）+ 2B 对齐 + 6×dword（0x27348–5c）`；与 H5 同型（`UIFrameContainer[5]` 越界前缀，+0x20 后即下一成员 0x27360）。dword 段用途（Object3D* 句柄？）尚缺写入点探针。

## 3. 三态汇总

| 洞 | 字节 | 占比 | 态 | 模型 | 置信 |
|---|---:|---:|---|---|---|
| H1 | 16 | 5.4% | 可建模（类型确定） | tagRECT | 高 |
| H2 | 128 | 43.2% | 可建模（字段视图） | UIParticle 前0x80 | 中 |
| H3 | 16 | 5.4% | 可建模（类型确定） | tagRECT | 高 |
| H4 | 20 | 6.8% | 可建模（类型确定） | int[5] | 高 |
| H5 | 84 | 28.4% | 可建模（字段视图） | UIFrameContainer 前缀84B | 中低 |
| H6 | 32 | 10.8% | 可建模（字段视图） | 6×BYTE+6×dword | 中 |
| 合计 | **296** | 100% | — | — | — |

## 4. 收益排序与先动建议

按字节占比：H2 43.2% > H5 28.4% > H6 10.8% > H4 6.8% > H1 5.4% = H3 5.4%。

**建议先动 2 处（低风险优先）：**
1. **H4（20B，6.8%）**：唯一明确数组，`[esi+eax*4+0x26398]` 索引写 + 5 次循环，元素个数直接可证；建成 `int[5]` 不需要类型裁决。
2. **H1（16B，5.4%）**：四 dword RECT，值与使用侧 left/top/right/bottom 全对上；独立成员，不与数组/重叠纠缠。

合计 **36B/296B = 12.2%**。H3 同型可并入同一批（再+16B→17.6%）。H2/H5/H6 合计244B（82.4%）在「数组少1/布局复用」裁决前不动，避免把错模型写进注解。

## 5. 与 SaveData/LoadData 的 `off_56F314` 关系

结论：**不同源**。三处读点都是 .rdata 全局表（0x56F314，元素为 0x5B0xxx 段字符串指针，与 0x56F328 同表、步长4），指令里没有 StateUI 实例基址参与；6洞是 `[esi+实例偏移]` 的实例内布局。

| 行号 | 指令 | 函数 |
|---|---|---|
| `_disasm_cache.txt:224493` | `4b2527: mov ecx,DWORD PTR [ebp+0x56f314]` | StateUI::SaveData(0x4B2470) |
| `_disasm_cache.txt:224619` | `4b26ae: mov edx,DWORD PTR [ebp*4+0x56f314]` | StateUI::SaveData(0x4B2470) |
| `_disasm_cache.txt:225041` | `4b2b7b: mov ecx,DWORD PTR [edi*4+0x56f314]` | UITitle_JDHY::LoadData(0x4B2920) |

佐证：`docs/audit/2026-11-28-undeclared-global-addressof.md:29-40`（0x56F314/0x56F328 递减字符串指针表，元素当 `UIPushButton::CreateFromTemplate` 模板指针）；`StateUI_SaveDatavoid_004B2470.json:65/68/95/98`。

## 6. 复现

```bash
# 1) 洞清单与合计
python3 - <<'PY'
import json
d=json.load(open('data/status/struct_holes_20261125.json'))
c=[x for x in d['classes'] if x['cls']=='StateUI'][0]
print(c['size'],c['members'],c['holes'],c['hole_bytes'],c['total_holes'])
print('sum=',sum(h[2] for h in c['holes']))
PY
# 期望：171244 20 [...16/128/16/20/84/32...] 296 6 / sum=296

# 2) 代表指令
grep -n '4848ea:\|484942:\|4838b8:\|48470a:\|4846a5:\|48598b:' data/status/_disasm_cache.txt
grep -n '4b2527:\|4b26ae:\|4b2b7b:' data/status/_disasm_cache.txt

# 3) 伪代码
sed -n '80,97p'  asm/pal3/decomp/StateUI_RebuildNavPagevoid_00484810.json   # H1（JSON 是单行 decompiled_c，用 python 读）
python3 -c "import json;print(json.load(open('asm/pal3/decomp/StateUI_RebuildNavPagevoid_00484810.json'))['decompiled_c'].splitlines()[79:97])"
```

## 7. 边界与未覆盖

- 12,139B 的 9,244B 差额（`0x278d0–0x29cec` 单段）是 #151 到 #161 之间的历史态，本报告只解释来源、不复算该段。
- H2/H5/H6 的「数组少1 vs 布局复用」需结构裁决（查 ctor `??_L` 计数/元素构造次数、后续成员是否以容器子对象起始）；本报告给字段视图与访问证据，不给最终类型。
- H4 的数组语义只到「槽位顺序」，命名（slot_order/visible_order）需结合 PositionAt/DispatchSlotMethod 使用点再定。
- PDB（PAL3A）仅参考：`data/pdb/pdb_v2_export.json` 的 StateUI 非前向记录有71成员、base UIFrameWnd，但偏移与 PAL3 不同版本且多数 offset=0，未用作证据。

## 8. QA checklist 回执

1. **JSON 齐全**：6洞都含 start/end/bytes/访问形态/证据 VA+原文/态+模型；合计 296/6，与 `struct_holes_20261125.json` 一致（§6 命令输出）。卡面 12,139 的来源和差额已写 §0/§7，不凑数。
2. **off_56F314 逐条对上**：3 条读点给了 `_disasm_cache` 行号+原文+函数，并说明与实例洞不同源（§5）。
3. **数组给索引形态**：H4 给出 `[esi+eax*4+0x26398]` 与元素个数来源（20B=5×4B、循环5次）；H2/H5/H6 明确是固定偏移字段视图、非数组（Hex-Rays 的下标是注解类型渲染）。
4. **先动2处排序**：H4+H1=36B/12.2%，理由为类型可证、无裁决风险；H2/H5/H6 的大头留待模型裁决（§4）。
5. **只读**：`git status --porcelain -- data/annotations pal3/src` 为空；未跑 apply/export/codegen/probe/match（产物仅本报告和 JSON）。
