# MainEquipUI 10,148B（40 处）洞的逐洞定界与可建模性判定

> 卡：team #115（tsk_01M8KA5XT8R27J59ADQVTK）｜owner/执行：对影
> 写域：本文件 + `data/status/mainequipui_holes_20261130.json`｜零改注解、未跑管线
> 口径：`MainEquipUI` 注解 `binary_size=209008`（0x33070）、`struct_holes_20261125.json` 40 洞/10,148B；洞 = 相邻 `known_members` 之间的未登记字节。

## 0. 结论（先给否证结论）

- **10,148B 不是「40 处对齐填充」**：≤32B 的 8B 小洞只有 **256B（2.5%）**；33–512B 桶 **304B（3.0%）**；**>512B 桶 9,588B（94.5%）**。
- 体积集中在 **6 个根因**：UIParticle 尺寸低估 **1,792B**、me_RoleState **1,640B**、UIListBox **1,216B**、UIStatic **368B**、MUIDialog **192B**、类尾未定 **4,940B**。
- 除类尾 **4,940B** 外，旧口径的 **5,208B** 中仅 **1,408B** 可由内联类型尺寸修正直接消掉（UIStatic 160 前提已于 2026-11-30 作废，见 §8）；**不建议**按 40 处平均补成员。
- 类尾 4,940B 里确有类内指令访问（`[esi+0x3305c..0x33068]`），但 PDB `MainEquipUI` 尺寸 205,068（0x321cc）比注解 209,008 小 **3,940B**，尾段语义未定，判「证据不足」，不在本卡硬下结论。

## 1. 40 洞总表与分桶

逐洞明细在 JSON（40 条逐行，无合并）。分桶：

| 桶 | 洞数 | 字节 | 占比 | 构成 |
|---|---:|---:|---:|---|
| ≤32B | 32 | 256 | 2.5% | 32 个 8B，均紧跟 `UIStatic` 成员 |
| 33–512B | 3 | 304 | 3.0% | 2×96B（MUIDialog 尾）+1×112B（UIStatic[14] 尾） |
| >512B | 5 | 9,588 | 94.5% | 2×896B（UIParticle）+1,640B（me_RoleState）+1,216B（UIListBox）+4,940B（类尾） |
| **合计** | **40** | **10,148** | 100% | — |

## 2. 逐类根因与证据等级

| 根因 | 洞数/字节 | 位置（prev→next） | 机制与证据 | 等级 |
|---|---:|---|---|---|
| UIStatic 152→160 | 33/368 | 32×8B + UIStatic[14] 尾 112B；如 `m_Frame@0x180→m_TimeMoney@0x220`、`m_ListGrid@0x30d50→m_title@0x31610` | **本行已作废（见 §8）**：旧口径按 PDB `UIStatic=160` 推每处 8B 尾；PAL3 实测 152，间距即 152，无尾差 | —（作废） |
| MUIDialog 1288→1384 | 2/192 | `m_DlgEx@0x1564→m_btnPar@0x1acc`、`m_Dlg@0x2f5b0→m_Ctrlbtn@0x2fb18` | 两洞均 96B = 1384−1288；PDB `MUIDialog=1384` | B |
| UIParticle 584→592 | 2/896 | `m_btnPar`/`m_btnPar2` 的 112 元素数组尾：`0x11a4c→0x11dcc`、`0x21d4c→0x220cc` | 112×8=896；PDB `UIParticle=592`；洞内有类内 lea/mov 访问（见 §3） | A（访问）+B（归因到元素尾） |
| me_RoleState 9372→9700 | 1/1,640 | `me_Role[5]@0x22148→m_WeaponName@0x2debc` | 5×328=1,640；PDB `me_RoleState=9700`；洞内 `lea ecx,[esi+0x2db10]` | A（访问） |
| UIListBox 72→1288 | 1/1,216 | `ml_Equiplist@0x316b0→last_index@0x31bb8` | 1,288−72=1,216；PDB `UIListBox=1288` | B（无本类直接洞内指令） |
| 类尾未定 | 1/4,940 | `mb_SortDefault@0x31bcc`（UIButton 344B）→ `binary_size@0x33070` | 尾洞内 `[esi+0x3305c/0x33060/0x33064/0x33068]` 被读写；PDB 类尺寸 0x321cc 只覆盖尾洞前 1,192B，后 3,748B 超出 PDB | A（访问）+C（语义） |

## 3. 类内访问指令原文（≥3 处）

行号为 `data/status/_disasm_cache.txt` 的 1-based 行号（地址: 字节 指令）：

1. **UIParticle 段内 H17（0x11a4c..0x11dcc）**
   - L168584 `0x4848ea: 8d be b0 11 00 00  lea edi,[esi+0x11b0]`
   - L168585 `0x4848f0: 89 9e b4 11 00 00  mov DWORD PTR [esi+0x11b4],ebx`
   - 另有 L161462 `0x47e704: 8d 8e c0 11 00 00  lea ecx,[esi+0x11c0]`。
   - 判读：洞内被当作对象/字段写入，**不是对齐填充**；偏移落在 112 元素数组的尾区，与「UIParticle 每元素少 8B」一致，但具体成员名未定 ⇒ **内联类尺寸低估**。
2. **me_RoleState 段内 H19（0x2d854..0x2debc）**
   - L192867 `0x498b19: 8d 8e 10 db 02 00  lea ecx,[esi+0x2db10]`
   - 判读：`0x2db10` 位于 me_Role[5] 之后的 1,640B 洞内，作为子对象基址使用 ⇒ **洞内有未登记对象**，与 me_RoleState 9372→9700 一致。
3. **类尾 H40（0x31d24..0x33070）**
   - L155353 `0x479b94: 89 86 60 30 03 00  mov DWORD PTR [esi+0x33060],eax`
   - L155354 `0x479b9a: 89 86 5c 30 03 00  mov DWORD PTR [esi+0x3305c],eax`
   - L155361 `0x479bb3: c7 86 64 30 03 00 0c  mov DWORD PTR [esi+0x33064],0x10c`
   - L155363 `0x479bbd: c7 86 68 30 03 00 48  mov DWORD PTR [esi+0x33068],0x148`
   - 判读：尾段至少 4 个 DWORD 被写入（其中两个写常量 0x10c/0x148）⇒ **不是填充**；但对象语义/边界未定（PDB 反而更小），整体判「证据不足」。
4. **UIStatic 类型级旁证**（非洞内指令，明确标注 B 级）：L161793 `0x47ecb0: 83 ec 44  sub esp,0x44` 起 `CreateUI` 用 `lea edi,[esi+0x268d4]` 等类内基址；8B 洞的归因靠「相邻 UIStatic 成员间距恒 160 vs 注解 152」与 PDB，未找到直接写洞内 8B 的指令，故 **不把这条冒充 A 级**。

## 4. 先动哪 3 处（按可消字节与风险排序）

1. **UIParticle 584→592（1,792B，2 处）**：一次改内联类型尺寸，112 个元素自动闭合两个 896B；PDB 592 与 8B/元素差自洽，风险最低。先查 `UIParticle` 最后一个成员（PDB 类尾）确认 8B 语义后再改。
2. **me_RoleState 9372→9700（1,640B，1 处）**：5 个元素一次闭合 1,640B；`lea [esi+0x2db10]` 已证明洞内有对象，PDB 9700 直接可对；风险次低。
3. **UIListBox 72→1,288（1,216B，1 处）**：单成员一次闭合 1,216B；本类无洞内直接指令，靠 PDB 与跨类 1288 间距，落地前须补 `UIListBox` 类尾/PAL3A 对照。

**次批（旧口径，UIStatic 项已由 §8 作废）**：UIStatic 152→160（368B，33 处）、MUIDialog 1288→1384（192B，2 处）。**类尾 4,940B 单列**：先补 IDB/IDA xref 与 PDB 尺寸矛盾分析，不在本卡落地。

## 5. UIParticle[128]/UIListBox 内联步长对本卡的影响

- `MainEquipUI` **没有** `UIParticle[128]` 成员；本类只有 `UIParticle[16][7]`（112 个元素，`m_btnPar`/`m_btnPar2`），其步长低估（584 vs 592）直接造成 2×896B 洞，**与本卡强相关**。
- `UIParticle[128]` 若指其他类的成员，那是别卡的内联步长问题，**与本卡结论无关**（本卡不改 UIParticle 类定义，只建议尺寸修正）；不能拿它当本卡洞的旁证。
- `UIListBox` 内联步长：`ml_Equiplist` 一个成员 72→1,288 的差就是 1,216B 洞；改尺寸会同时影响所有内联 `UIListBox` 的类（Set/OnMessage 调用点按 `this+0` 访问，改尺寸不改变字段偏移，但需复算相邻成员）。**强相关**。

## 6. 与 `binary_size`、PDB 的关系

- 注解 `binary_size=0x33070` 包含类尾 4,940B；PDB `MainEquipUI=0x321cc`（205,068），比注解小 3,940B。故「类尾洞」里约 1,192B 落在 PDB 尺寸内、约 3,748B 超出 PDB 尺寸——不能简单按 PDB 缩类，也不能简单补成员；这是本卡把它判「证据不足」的直接原因。
- 其余 39 处（旧口径 5,208B）原判为**内联类型尺寸低估**；经 §8 更正后只有 1,408B 有独立证据，另 3,800B 随 UIStatic 160 前提一并待复验。它们仍不属于 `MainEquipUI` 自身字段缺失，但落地前须先按 152 重证，不宜直接改子类型尺寸。

## 7. 复算与只读声明

复算命令（只读，读 registry + annotations，生成 JSON 后与本文对账）：

```bash
python3 - <<'PY'
import json, collections
reg=[c for c in json.load(open('data/status/struct_holes_20261125.json'))['classes'] if c['cls']=='MainEquipUI'][0]
hs=[(int(s,0),int(e,0),b) for s,e,b in reg['holes']]
print(len(hs), sum(b for _,_,b in hs))            # 40 10148
c=collections.Counter('<=32' if b<=32 else '33-512' if b<=512 else '>512' for _,_,b in hs)
print(c)                                           # <=32:32, 33-512:3, >512:5
print(sum(b for _,_,b in hs if b<=32), sum(b for _,_,b in hs if 32<b<=512), sum(b for _,_,b in hs if b>512))
PY
```

只读声明（checklist5）：

```text
$ git status --porcelain -- data/annotations pal3/src
?? data/annotations/archive/gbBinkVideo_retired_20261125.json
```

- 该 `??` 为 2026-11-25 他人留下的归档件（mtime 2026-11-25 18:35），**非本卡写入**；本卡未创建/修改 `data/annotations`、`pal3/src` 下任何文件。
- 未运行 `apply`/`export`/`codegen`/`probe`/`match`；唯一写入为卡面写域内两个新文件。

## 8. 尺寸前提更正（2026-11-30）：UIStatic 152→160 作废

> 承接 #115 rev3；本节是唯一的新增结论，§1/§3/§7 的分桶、访问指令与复跑命令均保持不变（§7 已给唯一复跑命令，本节不重复贴）。

### 8.1 二进制证据

- `MainEquipUI::InitMainEquipUI`（0x479890）用对象基址 `esi+0x28290`：
  - `0x4798e0: 8b 96 90 82 02 00  mov edx,[esi+0x28290]`
  - `0x4798ec: 8d ae 90 82 02 00  lea ebp,[esi+0x28290]`
- 152 布局：`0x22148 + 2*0x249C(me_RoleState 9372) + 0x1604(m_RoleAttEqual) + 3*0x98(UIStatic 152) + 0x44(pDebugTex) = 0x28290` ✓ 精确命中；
- 160 布局：`0x22150 + 2*0x258C(9612) + 0x16A4 + 3*0xA0 + 0x44 = 0x28530` ✗ 差 `0x2A0`。
- 来源：commit `1858fca14`（docs #80），验算命令 `python3 -c "print(hex(0x22148+2*0x249c+0x1604+3*0x98+0x44))"` → `0x28290`。

### 8.2 对 #115 结论的影响

- **作废**：§2/§4 里「UIStatic 152→160 = 368B（33 处）」这一桶全部作废，直接可消字节计 **0**。
- **同源前提待复验**：`UIParticle 584→592`（1,792B）的差值来自 UIParticle 内嵌 `UIStatic@0x1a4`（每元素 +8）；`me_RoleState 9372→9700`（1,640B）的 328B 差也建立在同一 PDB（PAL3A、UIStatic 160）前提上。二者在 PAL3=152 下不能作为「直接可消」依据，列「待按 152 重证」，本卡不下结论、不落地。
- **保留**：`UIListBox 72→1,288`（1,216B）与 `MUIDialog 1,288→1,384`（192B）有 PAL3 侧独立闭合，仍计直接可消。

### 8.3 更正后的六类根因表

| 根因 | 洞数/字节 | 更正后状态 | 直接可消 |
|---|---:|---|---:|
| UIParticle 584→592 | 2 / 1,792 | 待复验（差值随 UIStatic160 前提，UIParticle 含 UIStatic@0x1a4） | 0 |
| me_RoleState 9372→9700 | 1 / 1,640 | 待复验（同源 PDB 前提，需按 152 重证 328B） | 0 |
| UIListBox 72→1,288 | 1 / 1,216 | 保留（PAL3 跨类闭合） | 1,216 |
| UIStatic 152→160 | 33 / 368 | **作废** | 0 |
| MUIDialog 1,288→1,384 | 2 / 192 | 保留（PAL3 机器码下界≥1,368 + 相邻闭合） | 192 |
| 类尾未定 | 1 / 4,940 | 证据不足（§2/§6 不变） | 0 |
| **合计** | **40 / 10,148** | — | **1,408** |

- 直接可消 **1,408B = UIListBox 1,216 + MUIDialog 192**，占 10,148B 的 **13.9%**；旧口径 5,208B（51.3%）作废。
- 40 处分桶（≤32B=256B / 33–512B=304B / >512B=9,588B，和=10,148B）与类尾 4,940B「证据不足」**原样保留**，不因本节改变。

### 8.4 边界

- 本节只改文档口径，不改 `data/status/mainequipui_holes_20261130.json` 的逐洞数据与分桶；JSON 仍是 #115 rev3 的 40 条明细。
- 未改任何注解、未跑 apply/export/codegen/probe/match；`UIStatic=152`、`UIParticle=584` 为本卡提交时现场值。
