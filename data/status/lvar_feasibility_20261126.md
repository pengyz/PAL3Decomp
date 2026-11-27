# L-VAR 可行性试验：声明引脚能否同时满足 RoleStatePanel C2440@777 与 8 字节清零

- 任务：#2（tsk_01M8BWFAS4FT282VX3NPP2）
- 结论时间：2026-11-26
- 试验方式：`/tmp` 只读编译试验（复制源到 `/tmp/lvar_probe`，未修改仓库 `pal3/src`、`data/annotations`、`pipeline`）
- 编译器：MSVC 6.0 SP0（`tools/compilers/msvc6.0/Bin/CL.EXE`，wine）
- 编译参数（与生产一致）：`/nologo /TP /c /W3 /O2 /Ob2 /Oi /Ot /Oy /Gy /MT /DNDEBUG /DWIN32 /D_WINDOWS /D_MBCS /FAc`

## 1. 结论

**不能。现有 L-VAR 机制（只改局部声明行）无法同时满足「过 C2440@777」和「case1000 发两条 dword 清零」。**

原因在 C++ 隐式转换与指令宽度两层，二者不可兼得：

- 成员 `m_bRtVisible` 是 `_BYTE[8]`（`char[8]`，`RoleStatePanel.h:56`）。`m_bRtVisible = this->m_bRtVisible;` 要求把 `char[8]` 赋给指针局部：
  - 钉 `unsigned long *`（L-VAR 会产出的形态）→ 仍 C2440；
  - 钉 `unsigned char *` → 仍 C2440（C++ 不允许 `char*` 隐式转 `unsigned char*`）；
  - 钉 `char *` → 编译过，但 `*p = 0; p[1] = 0;` 变成两条 **byte** 写（1+1 字节），8 字节语义丢失；
  - 钉 `void *` → 赋值能过，但 778/779 不能解引用（C2100/C2036/C2120）。
- L-VAR 的实现只替换声明行（`pipeline/gen/stages/emit_cpp.py:797-807`），不改使用点、不能插入 cast，所以**没有一种「声明引脚」能同时拿到 dword 写宽度**。

最小可用替代是**赋值行 cast**（非 L-VAR）：`m_bRtVisible = (unsigned long *)this->m_bRtVisible;` —— 实测 0 errors，且 Line780（源码 776–779 合并块）仍生成两条 dword 清零。cast 本身不产生机器码，是字节中性的。

> 注意：本条只回答「能否编译 + 是否仍是两条 dword」。即使 cast 修好，**清零地址目前仍是错的**（见 §5 独立风险），所以「8 字节清零」在字节层面尚未真正保住。

## 2. 原始二进制事实（基准）

`data/status/_disasm_cache.txt:209585-209588`（OnMessage @0x4A6120，case1000 命中分支）：

```
4a617e: c6 86 74 01 00 00 01   mov  BYTE PTR [esi+0x174],0x1      ; m_unk_0x174 = 1
4a6185: 81 c6 78 5b 02 00      add  esi,0x25b78                   ; 取 m_bRtVisible 基址
4a618b: 33 c0                  xor  eax,eax
4a618d: 89 06                  mov  DWORD PTR [esi],eax           ; 第一笔 dword 清零
4a618f: 89 46 04               mov  DWORD PTR [esi+0x4],eax       ; 第二笔 dword 清零（+4）
```

目标：`0x4A618D/0x4A618F` 保持两笔 dword（合计 8 字节）清零。

## 3. 试验矩阵

源文件副本：`/tmp/lvar_probe/RoleStatePanel.cpp`，sha256 `800fa14e2255897209697f0c3b9d7330a3a0dc0c624961b50c91dcd4b92c0920`。
每个变体只动 `_DWORD *m_bRtVisible; // esi` 这一行（或 F 的成员行），其余与仓库源一致。

| 变体 | 777 赋值 | 778/779 使用 | 编译 | OnMessage case1000 关键指令（`; Line 780` 块） |
|---|---|---|---|---|
| baseline（现状，不钉） | `char[8]` → `unsigned long *` | — | **fail** C2440@777 | 无产物 |
| A `unsigned long *`（= L-VAR 真产出） | 仍 C2440 | — | **fail** C2440@777 | 无产物 |
| B `unsigned char *` | 仍 C2440 | — | **fail** C2440@777 | 无产物 |
| C `char *` | 过 | 过 | **ok**（0 errors） | `88 9e 20 5e 02 00` = `mov BYTE PTR [esi+0x25E20],bl`<br>`88 9e 21 5e 02 00` = `mov BYTE PTR [esi+0x25E21],bl`<br>→ **1+1 字节**，8 字节语义丢失 |
| D `void *` | 过 | 不可解引用 | **fail** C2100@778 + C2036/C2120@779 | 无产物 |
| E 赋值行 cast（非 L-VAR） | `(unsigned long *)this->m_bRtVisible` | 过 | **ok**（0 errors） | `89 9e 20 5e 02 00` = `mov DWORD PTR [esi+0x25E20],ebx`<br>`89 9e 24 5e 02 00` = `mov DWORD PTR [esi+0x25E24],ebx`<br>→ **4+4 字节**（形态达标） |
| F 成员改 `unsigned long[2]`（非 L-VAR） | 过 | 过 | **ok**（0 errors） | case1000 同为 4+4；但见下方连带破坏 |

A 行的「L-VAR 真产出」是实跑 `_apply_lvar_overrides` 得到的，不是手改近似：用测试替身把 `lvar_overrides('0x004a6120')` 置为 `{'m_bRtVisible': 'unsigned long *'}`，真实函数输出为 `    unsigned long * m_bRtVisible; // esi`，**赋值行原样不动**（`m_bRtVisible = this->m_bRtVisible;`）。这就是「只改声明行」的证据。

### F 的连带破坏（成员改 `unsigned long[2]`，不可取）

- InitUI 里原有 `*(_DWORD *)&this->m_bRtVisible[4] = 0;`（源码第 100 行）：成员变 dword 数组后 `[4]` 的步长变 4，实测落点 `89 9e 30 5e 02 00` = `mov DWORD PTR [esi+0x25E30],ebx`（+0x10），而原始应为 +0x4 → 第二笔清零写偏。
- 所有 `this->m_bRtVisible[i]`（`i=0..7`，源码 485/858-956 等）步长由 1 变 4：实测索引读 `8b 8c 86 20 5e 02 00` = `mov ecx,[esi+eax*4+0x25E20]`；原始同类站为 `8a 8c 06 78 5b 02 00` = `mov cl,[esi+eax*1+0x25B78]`（`data/status/_disasm_cache.txt:208855`）。
- 结论：一行「成员类型」改动会污染 6 处以上按字节索引的访问点，**拒绝**。

### 其他替代（供 #6 选用）

1. **赋值行 cast**（推荐）：`m_bRtVisible = (unsigned long *)this->m_bRtVisible;`
   - 字节风险：该 cast 不产生代码，line 780 两笔 dword 形态不变；case1003 的 8 笔 byte 清零实测仍在（E 变体 asm 中 `BYTE PTR [esi+1551xx], 0` 共 8 处）。
   - 这是使用点变换，不属 L-VAR；若落 codegen，需要新增「赋值行 cast」等价变换（或由 lvar 机制扩展，见 §6）。
2. **使用点 dword cast**：保留 `_BYTE *` 声明，把两行写成 `*(_DWORD *)m_bRtVisible = 0; *((_DWORD *)m_bRtVisible + 1) = 0;`
   - 字节风险：同样产两笔 dword；改 2 行使用点，声明行不用动。
3. **成员改 `unsigned long[2]`**：不可取（见上）。

## 4. 为什么 L-VAR 做不到（机制层）

`_apply_lvar_overrides`（`pipeline/gen/stages/emit_cpp.py:751-808`）对普通指针变量的处理是：

```python
pat = re.compile(r'(?m)^(\s*)([\w ]+\**)\s*' + re.escape(var) + r'\s*;([^\n]*)$')
...
code = pat.sub(lambda mm: mm.group(1) + newtype + ' ' + var + ';' + mm.group(3), code, count=1)
```

它只能把 `_DWORD *m_bRtVisible;` 换成 `unsigned long * m_bRtVisible;`，无法产出 `... = (unsigned long *)this->m_bRtVisible;` 这样的带初始化声明，也不会改 `*m_bRtVisible = 0;` 的使用点。因此：

- 想要编译过 → 声明只能钉 `char *`（byte 写）或 `void *`（不可解引用）；
- 想要 dword 写 → 声明必须钉 `unsigned long *`（或 `unsigned int *`），但赋值行没有 cast 就过不了 C2440。

两者在「只改声明行」的约束下互斥。

## 5. 独立字节风险：当前生成头的成员偏移与原始不符（不属 L-VAR，但影响「保住清零」）

试验中顺手实测到：**当前树的 RoleStatePanel 布局整体偏移**，与原始二进制不一致。若只修 C2440 而不处理这一点，清零会写到错误地址。

实测（`/tmp/lvar_probe/offset/off2.cpp`，`offsetof` 以常量编入 `.data`，`objdump -s -j .data` 读出）：

| 项 | 当前编译值 | 原始/注解值 | 差 |
|---|---|---|---|
| `offsetof(RoleStatePanel, m_bRtVisible)` | `0x25E20` | `0x25B78`（原 `add esi,0x25b78`） | **+0x2A8** |
| `offsetof(RoleStatePanel, m_nRtIndex)` | `0x25E28` | `0x25B80` | +0x2A8 |
| `offsetof(RoleStatePanel, m_unk_0x174)` | `0x1B8` | `0x174`（原 `mov BYTE PTR [esi+0x174]`） | **+0x44** |
| `offsetof(RoleStatePanel, m_par)` | `0x15A0` | `0x12F8` | +0x2A8 |
| `sizeof(UIFrameContainer)` | `0xDC`（220） | 注解 `binary_size=152` | +68 |
| `sizeof(RoleStatePanel)` | `0x2B724`（177956） | 注解 `176256` | +1700 |

编译产物佐证（E 变体 asm，OnMessage `; Line 780` 块）：

```
c6 86 b8 01 00 00 01   mov BYTE PTR [esi+0x1B8],1      ; 源码 m_unk_0x174=1；原始是 +0x174
89 9e 20 5e 02 00      mov DWORD PTR [esi+0x25E20],ebx ; 清零基址；原始是 +0x25B78
89 9e 24 5e 02 00      mov DWORD PTR [esi+0x25E24],ebx
```

### 根因线索（交 #1/#6 复核，本卡不修）

- `asm/pal3/ida_structs.json`：`RoleStatePanel.bases = []`（`UIFrameContainer.bases = []` 同），但 `data/annotations/structs/RoleStatePanel.json` 的 `bases = [{name: UIListBox, offset: 0}]`，且生成头已声明 `class RoleStatePanel : public UIListBox`。
- `pipeline/gen/stages/emit_headers.py:2747-2768` 的 `base_size` 是从 **导出数据** 的 `ann_struct.get('bases')` 推的（注释明确：`bases[]` 是唯一可靠来源）；导出里 `bases=[]` ⇒ `base_size=0` ⇒ 成员从 `+4` 起排，而编译器又从 `sizeof(UIListBox)=0x48` 之后开始排 ⇒ 整体 +0x44。
- 另有 UIFrameContainer 自身 `sizeof=220 vs 152`（同样由 `bases=[]` 导致），使 RoleStatePanel 中 9 个按值内嵌的 UIFrameContainer 再叠加 9×68=612=0x264，正好解释 `0x2A8 = 0x44 + 0x264` 的差。
- 也就是说：`export` 未把 R2/R3 新增的 `bases` 写进 `ida_structs.json`，是「头文件继承正确、成员偏移错位」的分叉点。建议 #1/#6 先核对 `apply→export` 的 bases 投影，再判断「dword 清零已保住」是否成立。

## 6. 复现命令

```bash
# 0) 准备（只读复制，不改仓库）
mkdir -p /tmp/lvar_probe && cp pal3/src/Misc/RoleStatePanel.cpp /tmp/lvar_probe/
# 1) 变体生成（A/B/C/D/E/F，见 /tmp/lvar_probe/gen.py）
python3 /tmp/lvar_probe/gen.py
# 2) 编译单个变体（生产优化参数），产物在 variants/<name>/out/
bash /tmp/lvar_probe/compile2.sh variants/E_cast E_cast
# 3) 看 OnMessage 的 Line780 块（源码 776-779）
n=$(grep -n "?OnMessage@RoleStatePanel@@UAEHHIH@Z PROC" variants/E_cast/out/E_cast.asm | cut -d: -f1)
awk -v s=$n 'NR>=s && NR<=s+60' variants/E_cast/out/E_cast.asm | grep -A8 "Line 780"
# 4) 跑真实 L-VAR（测试替身注入 lvar_overrides，不写仓库）
python3 - <<'PY'
import sys
sys.path[:0] = ['/home/peng/workspace/PAL3Decomp',
                '/home/peng/workspace/PAL3Decomp/pipeline/gen',
                '/home/peng/workspace/PAL3Decomp/pipeline/gen/stages']
import emit_cpp, annotation_view
annotation_view.lvar_overrides = lambda a, store=None: {'m_bRtVisible': 'unsigned long *'}
code = open('/home/peng/workspace/PAL3Decomp/pal3/src/Misc/RoleStatePanel.cpp').read()
i = code.index('int RoleStatePanel::OnMessage'); fn = code[i:]
j = fn.find('\n}\n'); fn = fn[:j+3]
print([l for l in emit_cpp._apply_lvar_overrides(fn, '0x004a6120').splitlines()
       if 'm_bRtVisible;' in l])
PY
# 5) 偏移实测（§5）
#    off2.cpp 内容见 /tmp/lvar_probe/offset/off2.cpp；编译后 objdump -s -j .data
```

关键产物路径（/tmp 为易失目录，复核时请重跑上面命令）：

- `/tmp/lvar_probe/RoleStatePanel.cpp`（源副本，sha256 见 §3）
- `/tmp/lvar_probe/variants/{A_ulongptr,B_ucharptr,C_charptr,D_voidptr,E_cast,F_member_dword2}/`
- `/tmp/lvar_probe/offset/off2.cpp`、`off2.obj`（offsetof/sizeof 探针）
- 原始指令：`data/status/_disasm_cache.txt:209585-209588`（case1000）、`:208855`（索引读）、`:209750`（`[esi+0x25b7c]`）

## 7. 仓库影响与限制

- **未修改** `data/annotations/`、`pal3/src/`、`pipeline/` 任何生产文件；未跑 `apply`/`export`/`codegen`；未改 `s4_baseline.json`。
- 本次唯一新增仓库文件：本报告 `data/status/lvar_feasibility_20261126.md`。
  `git status` 中的 `data/status/evidence_ledger.json`、`pipeline/_logs/*`、`data/status/archive/*`、`docs/knowledge/struct_hole_fill_campaign_20261126.md` 等为其他成员/先前任务的活动痕迹，不属于本卡。
- 限制：`/tmp` 产物不持久；报告中的 asm 片段来自本次实测，复核请按 §6 重跑。A/B/D 三组编译失败，无 asm 产物，证据为 cl 的 error 文本（见 §3）。
