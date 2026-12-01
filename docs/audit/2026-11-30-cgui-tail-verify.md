# CG_UI 尾部核实（#119）：m_pHP 值成员 + size 39,240→39,504（零落地）

> 产物 JSON：`data/status/cgui_tail_verify_20261130.json`（31 洞映射 + 成员表 + 264B 闭合）。
> PDB = PAL3A.exe，仅参考；本卡不改注解、不跑管线。

## §0 结论

| 项 | 结论 | 等级 |
|---|---|---|
| `m_pHP@0x218c` | 由 `UIStatic *` 改 **值成员 `UIStatic`**（160B 整段占用，原指针 4B） | **B**：PDB 类型 + 相邻闭合；PAL3 无 CG_UI 类内 A 级指令 |
| `m_PropData@0x55d4` | 改为 **`st_Manager m_PropData[1]`**（17,504B，PDB st_Manager 尺寸） | **B**：PDB 类型 + 闭合；PAL3 无字面访问 |
| `binary_size` | 39,240 → **39,504**（+264），算式见 §3 | B |
| 影响面 | 在库注解无按值内嵌 CG_UI 的类；仅 `CG_Entry::m_pUI` 为指针 ⇒ 预计 C10 新增 **0** 条（需管线验证） | 预判 |

**重要否证（checklist2）**：PAL3 的 `.text` 中 `0x218c` 只有 4 处，**全部属 UIScenePanel**，不是 CG_UI：

- `original/PAL3.exe.asm:123205` `push 379Ch`（=14,236=UIScenePanel size）→ `:123216 call sub_44BA60`（UIScenePanel ctor）→ `:123224 mov ecx,esi` / `call sub_44C120`；
- `sub_44C120` → `sub_44CD90`（`:102020 call 0x44d0b0`）→ `sub_44D0B0` 内四处 `0x218c`：`:119290 mov ecx,[edx+ebx+218Ch]`、`:119486 mov [esi+218Ch],eax`、`:119713 add esi,218Ch`、`:119977 mov edx,[esi+218Ch]`。

⇒ **CG_UI 自身没有任何类内指令引用 `0x218c`**。因此不能拿这四条指令当 `m_pHP` 的值语义证据（它们证明的是 UIScenePanel 的布局）。`m_pHP` 的「值 vs 指针」只能靠 PDB 类型 + 相邻成员闭合，等级 B。

## §1 需改成员表（归到本项部分）

| 洞 | 成员 | 当前声明 | 建议声明 | 目标偏移 | 机器码判据 | 等级 |
|---|---|---|---|---|---|---|
| H14 | `m_pHP` | `UIStatic *` | `UIStatic` | 0x218c | 无 CG_UI 类内指令（反例链见 §0/§2）；闭合 `0x218c+160=0x222c` | B |
| H31 | `m_PropData` | 缺成员（尺寸截断在内部） | `st_Manager m_PropData[1]` | 0x55d4 | 无（`grep 0x55d4/0x9a34` 均 0）；闭合 `0x55d4+0x4460=0x9a34` | B |

## §2 `m_pHP` 的值 vs 指针判据（否证式写法）

**否证式模板**：

- 若 `m_pHP` 是**指针**，对它的使用会生成二级解引用形态，例如：
  - `mov eax,[esi+218Ch]`（取出指针）后 `lea ecx,[eax+08h]` / `mov ecx,[eax]` / `call UIStatic::Init`；
  - 或 `mov ecx,[esi+218Ch]` 直接把值当 `this` 传入。
- 若 `m_pHP` 是**值成员**，会生成：
  - `lea ecx,[esi+218Ch]`（取成员地址传参）；
  - 或 `mov [esi+218Ch],eax` 直接写成员字段（`mov [esi+218Ch+4],...` 等连续字段）。

**实测**：PAL3 `.text` 无任何 `lea ecx,[esi+218Ch]`；`0x218c` 的 4 处命中全部在 UIScenePanel（见 §0），与 CG_UI 无关。故**无法给出 CG_UI 的 A 级值语义指令**。

**替代证据（B 级）**：

- PDB `CG_UI.m_pHP@0x218c` 类型为 `UIStatic`（非 `UIStatic *`），PDB `UIStatic` size=160；
- 相邻闭合：`0x218c + 160 = 0x222c = m_pBossHP`；若按 4B 指针，`0x2190..0x222c` 的 156B 无法解释；
- 后续链每段间距都等于 PDB 类型尺寸：`m_pBossHP UIProgressBar(244)@0x222c → m_pRoleHP@0x2320`、`m_pRoleHP → m_pRoleFace@0x2414`、`m_pRoleFace UIStatic(160) → m_pBossFace@0x24b4`——整链均为值成员，指针解读不成立。

## §3 264B 尾差闭合

| 段 | 算式 | 结果 |
|---|---|---|
| 当前尺寸 | — | 39,240（0x9948） |
| 当前 `m_PropData` 已覆盖 | `0x9948 − 0x55d4` | 17,268B（**截断在 st_Manager 内部**，差 236B） |
| 补足 st_Manager | `0x55d4 + 0x4460` | 0x9a34（=PDB `bUseKeyLocked`） |
| `bUseKeyLocked` uchar | +1 = 0x9a35，对齐 3B | 0x9a38 |
| `m_nPropNum` unsigned int[20] | +20 | 0x9a4c |
| `m_dwCurPropID` unsigned long | +4 | **0x9a50 = 39,504** |

合计：**236（补足 st_Manager）+ 28（尾字段）= 264** ✓。

## §4 与 #112 的 31 洞逐洞映射（不跳洞）

| 洞 | 字节 | 归属 |
|---|---|---|
| H01–H13、H15–H21、H30 | 各 8（H13 为 40） | #116 UIStatic 152→160 的每对象 8B 尾区 |
| **H14** | **156** | **本卡：m_pHP 值成员** |
| H22–H28 | 各 96 | #118 MUIDialog 1288→1384 |
| H29 | 196 | UISceneMap 1012→1208（后续卡） |
| **H31** | **17,268** | **本卡：m_PropData 尾区** |

合计 31 洞 / 18,492B（与 `data/status/cg_ui_holes_20261130.json` 一致）。

## §5 落地影响面预判

- 在库注解中按值内嵌 `CG_UI` 的类：**0**；指针持有：`CG_Entry::m_pUI@0x8`（`CG_UI *`）。
- 因此 `sizeof(CG_UI)` 变化不会推动任何内联类偏移，**预计 C10 新增 0 条**。
- 未搜到 `operator new` 的 0x9948/0x9a50 立即数；若代码用 `sizeof(CG_UI)` 编译期常量分配，需在改后跑 probe 验证。
- 与 #116/#117/#118/UISceneMap 零重叠：本卡只写本文与 JSON。

## §6 判据不足·暂不改清单

| 项 | 缺什么 | 当前等级 |
|---|---|---|
| `m_pHP` 值语义 | CG_UI 类内 A 级指令（PAL3 无 0x218c 引用） | B |
| `m_PropData` 值语义 | CG_UI 类内 A 级指令（0x55d4/0x9a34 零命中） | B |
| `st_Manager` 成员布局 | PAL3 侧类身份/构造点（本卡未展开） | 参考 |

> 字面命中口径：宽 grep `55d4|9a34` 有 7 条，分别是 `loc_455D45`×2、`loc_49A34E`×2、浮点常量 `3F49A34Dh`×2、字符串 `QCYM_J2.tga@0x5955D4`×1；**精确操作数**（`[reg+55D4h]`/`[reg+9A34h]`）为 0。正文引用「无访问」时一律指精确操作数口径。

**落地建议**：两项都可按 B 级先行（闭合无矛盾），但按本仓证据纪律「落地需 A」⇒ 建议在真正改注解前补一条 PAL3 侧 A 级（如 ctor 里对 `0x218c`/`0x55d4` 的 `lea` 或字段写），否则保持现值、等证据。

## §7 复现命令

```bash
# 1) 31 洞与归属
python3 - <<'PY'
import json
d=json.load(open('data/status/cg_ui_holes_20261130.json'))
print(len(d['holes']),sum(h['bytes'] for h in d['holes']))
PY
# 2) 0x218c 在 PAL3 的全部命中（应只 4 条，且都在 sub_44D0B0/UIScenePanel 链）
grep -in '218c' original/PAL3.exe.asm
# 3) UIScenePanel 分配与调用链
sed -n '123205p;123216p;123224p' original/PAL3.exe.asm
# 4) 0x55d4/0x9a34 作为**操作数**在 PAL3 的命中（应为 0）
#    注意：宽 grep `55d4|9a34` 有 7 条字面命中（loc_455D45/loc_49A34E/浮点 3F49A34Dh/字符串 QCYM_J2.tga@0x5955D4 等），
#    都是符号名/局部标签/常量/字符串，不是成员访问；必须用精确操作数形态。
grep -inE '\[[a-z]+\+55D4h\]|\[[a-z]+\+9A34h\]' original/PAL3.exe.asm
echo "rc=$? (1 = 0 命中)"
# 5) 264 算式
python3 -c "print(0x9a50-0x9948, (0x9a50-0x55d4))"
```

## §8 checklist 回执

1. 全类表+机器码判据：§1/§4；31 洞逐洞归属，无跳洞；H14/H31 的 A 级指令缺失已写明（反例链 §0）。
2. `m_pHP` 值 vs 指针：§2 给出否证式形态与实际缺失；**不拿 decomp 类型充数**，如实降 B。
3. 264B 逐字段闭合：§3，236+28=264 ✓。
4. 零重叠：本卡仅两份写域文件；#116/#117/#118/UISceneMap 未触碰。
5. 零落地：未改注解、未跑 apply/export/codegen/probe/match；`git status --porcelain` 交集见提交记录。

## §9 边界

- PDB 来自 PAL3A.exe，与 PAL3 不同版本；本卡只用它作类型/成员表参考，不据此直接改注解。
- PAL3 无 CG_UI 类内指令这一「否定结论」是基于 `.text` 全量字面扫描（`original/PAL3.exe.asm` 471,544 行）与调用链核对；若存在以其它基址/寄存器间接计算的访问，本卡的 grep 形态不覆盖，已在 §6 标为缺 A 级。
