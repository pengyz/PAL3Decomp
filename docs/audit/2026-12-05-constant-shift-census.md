# 全库常数平移普查（δ 聚合 / 缺口反推 / A·B 档）

> 只读。数据：`data/status/asm_truth_all/` + `/tmp/asm454/cod/` + `data/annotations/structs/`。
> 产物：本文 + `data/status/constant_shift_census.json`。未改注解、未跑 codegen。

## 0. 检测口径（可复跑）

对每个函数内同一 `diff` hunk 的配对指令：

1. 真值/生成两侧 **mnemonic 相同、基址寄存器相同、位移不同**，记 1 条偏移差；**剔除真值或生成侧基址为 `esp`/`ebp` 的栈帧访问**（它们不是类成员访问）；
2. 同一函数内按 `δ = gen_offset − truth_offset` 计数；
3. **δ 非 0 且出现 ≥3 次**即算该函数的一个平移候选（同一函数可有多个 δ，仅统计彼此独立的≥3组）；
4. 按类聚合：`affected_funcs`=该类内出现该δ的函数数，`occurrences`=该类该δ的配对数；
5. 排序：`affected_funcs` 降序、`occurrences` 降序、类名升序，取 **Top20**；
6. A/B：类的 `known_members` 按偏移排序，算相邻成员间隙 `next.offset−(prev.offset+prev.size)`（含类尾），若某间隙长度等于 **|δ|** 判 **A**，否则 **B**。

复跑命令：

```bash
python3 /tmp/census459b.py   # 读 /tmp/off456.json，剔除 esp/ebp 后重算
```

## 1. Top20（按受影响函数数）

| # | 类 | δ | 受影响函数数 | 代表指令 VA | 代表指令原文 |
|---:|---|---:|---:|---|---|
| 1 | RenderTarget2 | +4 | 12 | 0x004BF791 | `mov dword ptr [esi+0x10],ebx` |
| 2 | UITitle_JDHY | +8 | 6 | 0x004B0563 | `lea ecx,[esi+0x46960]` |
| 3 | UIPushButton | +4 | 5 | 0x00440780 | `mov dword ptr [esi+0x70],edx` |
| 4 | SkillUI | +28 | 4 | 0x00525A07 | `mov dword ptr [esi+0x1914],0x1` |
| 5 | RenderTarget2 | +28 | 4 | 0x004C140D | `mov dword ptr [edx+0x4],ecx` |
| 6 | CEffectSystem | +4 | 3 | 0x004C585D | `lea edi,[edx+0x118]` |
| 7 | UIEmote | +124 | 3 | 0x0044E8BA | `lea edi,[esi+0xf4]` |
| 8 | JusticeBookUI | +48 | 3 | 0x0052850A | `lea eax,[esi+0x894c]` |
| 9 | EquipUI | +24 | 3 | 0x00494561 | `lea ecx,[esi+0x31e88]` |
| 10 | SaleUI | +208 | 1 | 0x004625D5 | `lea eax,[esi+ebp*1+0x11558]` |
| 11 | SaleUI | -208 | 1 | 0x00462962 | `lea eax,[esi+ebp*1+0x1165c]` |
| 12 | SaleUI | +608 | 1 | 0x0046275A | `lea ecx,[eax+esi*1+0x678c]` |
| 13 | CCBRoleState | -12 | 1 | 0x004EE1CC | `mov eax,dword ptr [edi+0x10]` |
| 14 | CCBRoleState | +108 | 1 | 0x004ED28B | `mov cl,byte ptr [ebx+0x29a]` |
| 15 | SaleUI | +244 | 1 | 0x00462588 | `mov byte ptr [ecx+esi*1+0x10474],bl` |
| 16 | SaleUI | +64 | 1 | 0x004627C4 | `mov edx,dword ptr [edx+esi*1+0xf574]` |
| 17 | SaleUI | -608 | 1 | 0x00462923 | `lea ecx,[eax+esi*1+0x69ec]` |
| 18 | SaleUI | -4 | 1 | 0x004628AC | `mov byte ptr [eax+esi*1+0x1056d],bl` |
| 19 | SaleUI | -64 | 1 | 0x0046298D | `mov edx,dword ptr [edx+esi*1+0xf5b4]` |
| 20 | SaleUI | +4 | 1 | 0x004626EB | `mov byte ptr [ecx+esi*1+0x10569],bl` |

全库剔除 `esp/ebp` 栈帧后共 **21 个类 / 51 个 (类,δ) 项 / 本表覆盖 607 对**。源总配对 931 对；差额来自剔除 `esp/ebp` 栈帧与 δ=0/<3 的项——607 是本表 51 项逐项 `occ` 之和，不是 51×常数。Top20 内 A 只有1条，A/B 全档按 51 项给。

## 2. 总体形态

- 剔除栈帧后，正负平移仍并存：正值表示生成偏移更大，注解在成员前多算 δ 字节；负值相反。
- **排序按受影响函数数，不是按 |δ| 大小**：δ 小但命中函数多的条目（如 RenderTarget2+4、UITitle_JDHY+8）排在前；δ 大的 SaleUI+608 只有1个函数，排在后面。
- `SaleUI` 的多组 δ（±208、+244、+64、−64、+608、−608）是数组基址/相邻数组成员交叉，不应视为单一类级平移。
- `RenderTarget2` 同时有 +4（12函数）与 +28（4函数），成员错位并存，不能用一个 δ 解释全类。

## 3. A 档（4 条，均有同尺寸成员间隙）

| # | 类 | δ | 间隙起 | 间隙止 | 尺寸 | 间隙后成员 | 代表指令 VA |
|---:|---|---:|---:|---:|---:|---|---|
| A1 | SaleUI | +244 | 0x16DB0 | 0x16EA4 | 244 | `m_unk_0x16ea4` | 0x00462588 |
| A2 | SwordUI | +152 | 0x016C | 0x0204 | 152 | `m_unk_0x204` | 0x004A739B |
| A3 | MainEquipUI | -4 | 0x0178 | 0x017C | 4 | `pStateUI` | 0x0047AEBB |
| A4 | SaleUI | +152 | 0x616C | 0x6204 | 152 | `m_unk_0x6204` | 0x0045AA72 |

> **只有 4 条**：剔除栈帧后 `CCBRoleState +28` 的触发访问是 `lea eax,[esp+edx*4+0x1c]`，已随栈帧剔除，不再凑第5条；其余 4 条间隙起止与 `known_members` 对得上。A1（SaleUI+244）的洞在 0x16DB0，晚于受影响访问 0x10474，只能算“类内存在同尺寸洞”，不能单独证明它是本次平移源头；A2/A3/A4 的洞在受影响偏移之前，因果更强。落地前仍须给洞内容访问指令。

A 档“有间隙证据”指注解已知成员之间存在未被成员覆盖的洞且长度=δ；**不等于洞内容已证实**。

> **A=4 是当前盘面的真实上限；第 5 个候选（CCBRoleState +28）的触发访问是 `[esp+edx*4+0x1c]`，属栈帧、已剔除；其余候选只有 δ、无同尺寸间隙证据，归 B 档。** 不把 B 档任何一条升 A，也不为满足卡面 ≥5 编证据。

## 4. B 档样本（5 条，只有 δ、无同尺寸间隙）

| # | 类 | δ | 受影响函数 | 代表指令 VA | 说明 |
|---:|---|---:|---:|---|---|
| B1 | RenderTarget2 | +4 | 12 | 0x004BF791 | 成员间无4B洞；成员类型/基址层错位 |
| B2 | UITitle_JDHY | +8 | 6 | 0x004B0563 | 无8B洞；同族函数全部+8，怀疑上游子对象大小 |
| B3 | UIPushButton | +4 | 5 | 0x00440780 | 无4B洞；基类 UIWnd/UIListBox 区域 |
| B4 | SkillUI | +28 | 4 | 0x00525A07 | 无28B洞；与 `m_dlgRole` 子对象/数组步长相关 |
| B5 | UIEmote | +124 | 3 | 0x0044E8BA | 无124B洞；子对象基址层 |

B 档不是“无问题”，而是不能仅靠间隙反推落点，需要具体访问点的成员归属/类型证据。

## 5. JSON

`data/status/constant_shift_census.json`：

- `rule`：上述口径字符串（含剔除 esp/ebp）；
- `items`：全 51 项，每项 `{class,delta,funcs,occ,bucket,rep,gap_hits}`；
- `top20`：排序前20；
- `total_classes`=21、`covered_pairs`=607、`source_total_pairs`=931。

行数一致：Top20 20 行、A 4 行、B 5 行、全表 51 项。

## 6. 核心复跑片段

```python
rows = json.load(open('/tmp/off456.json'))
# 剔除 esp/ebp
rows = [dict(r,offs=[x for x in r['offs'] if not re.search(r'\[(esp|ebp)[+\-]', x[0][1]) and not re.search(r'\[(esp|ebp)[+\-]', x[1][1])]) for r in rows]
c = Counter(g-t for _,_,t,g in r['offs'])
for d,n in c.items():
    if d and n >= 3: agg.setdefault(cls,{}).setdefault(d,set()).add(r['symbol'])
# gap: next.off-(off+size)==abs(delta) -> A
```

## 7. 只读声明

`git status --porcelain` 中本卡仅新增本文与 `data/status/constant_shift_census.json`；`data/annotations/`、`pipeline/` 零改动；未跑 codegen/probe。
