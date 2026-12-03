# #386 风格/类型规则第一批：成员偏移直写 → 成员表达式（advisory 调研 + B 口径收口）

> 2026-12-04 · 承宇 · 零代码改动（本卡结论：现有形态下「有证据可改写」为 0 处，见 §2/§3）

## 0 结论

**严格判据下全库 `candidates = 0`**：现有注解里没有一处「base 是类内非指针成员、目标偏移有同名成员、宽度一致」的成员偏移直写可改写；三形态分账 **178 / 122 / 0**（`*(T *)(this->member + N)` / `((char *)&this->member + N)` / `*(T *)((char *)this + N)`）。

- 卡面「2–3 个高频单元改成有证据的成员表达式」**在现有注解数据下不可达**（判据与证据见 §2/§3）。
- lead 在 thread seq2 裁 **B**（不按偏移猜成员、只落有双证据的子集）。按 B 实测：可落地子集也是 **0**；原以为可落地的 CCBSystem 4 处是**指针成员的数组算术**，不是成员偏移（§3），改写会改语义。
- 交付内容：三类形态的全库分账、98 处元素内部偏移清单、B 要求的「生成码引用不存在注解成员」清单（实测 **0** 条，见 §5 反证），以及下一步真活的规格输入。

## 1 三类形态分账（改前，命令见 §6）

| 形态 | 全库出现 | 涉及单元 | 可落成「注解成员」 |
|---|---|---|---|
| `*(T *)(this->member + N)` | 178 | CCBRoleState、CCBSystem、UIScenePanel 等 | 0（§2 严格判据） |
| `((char *)&this->member + N)` | 122 | UIRoleSelectDialog 39、PropUI 29、DealData 12、CCBRoleState 8、MagicUI 7 等 16 单元 | 0（目标偏移在注解里无成员，§4） |
| `*(T *)((char *)this + N)` | 0 | — | — |

## 2 严格判据与零命中

判据（三条同时满足才允许改写）：
1. `this->member` 是**类内非指针**成员（指针的 `+N` 是指针算术，不是类偏移，见 §3）；
2. `member_offset + N` 在**同一个类**的注解 `known_members` 里存在；
3. 目标成员的类型宽度与 `T` 一致。

> 门槛说明（lead 口径）：判据 1「base 必须是非指针成员」是硬门槛——指针成员的 `+N` 是**堆上对象的字段**（跨对象），不是本类字段；按本类注解改写必错，以后同类改写一律先过这一条。

全库逐单元扫描结果：`candidates=0`（脚本见 §6 命令 3）。即：不存在「按偏移猜就能落」的处；98 处高频属于「数组元素内部字段」（§4），不是成员偏移直写。

## 3 CCBSystem 4 处的反证（lead 口径里的「4 处可解析」不成立）

`grep -n` 原文：
- `CCBSystem.cpp:421 return *((_BYTE *)&this->m_pATSEffMgr + 40 * idx);`
- `CCBSystem.cpp:742 v15 = (CCBSystem **)(&this->m_pUtil + 16 * v11 + 32);`
- `CCBSystem.cpp:1581 v4 = *(_DWORD *)&this->m_bFiveNimbus + 1;`

注解事实：`m_pATSEffMgr` 是 `CEffMgr *`（+0x30）、`m_pUtil` 是 `CCBSystem *`（+0x0）。因此 `&m_pATSEffMgr + 40*idx` 是**指针成员的地址算术**（数组基址），不是「this 的偏移」；它对应的目标偏移（0x30+40*idx）在注解里没有成员，写成 `m_AbsDeltaTime`（0x58）在 idx=1 时数值巧合、语义错误。故 4 处按判据 1 直接排除。

## 4 CCBRoleState 98 处偏移清单（B 要求：作为「元素布局证据」卡输入）

| 常量 N | 出现 | `m_rect.left` 基址 | 目标偏移 `0x78+N` |
|---|---|---|---|
| 1140 | 33 | 0x78 | 0x4EC |
| 1132 | 31 | 0x78 | 0x4C4 |
| 1124 | 15 | 0x78 | 0x4BC |
| 1120 | 14 | 0x78 | 0x4B8 |
| 1116 | 13 | 0x78 | 0x4B4 |
| 1136 | 10 | 0x78 | 0x4C8 |
| 1128 | 10 | 0x78 | 0x4C0 |

目标偏移全部落在 `m_Role tagRoleState[11]`（0x228 起）的元素内部：`0x4EC-0x228=0x2C4`，而 `tagRoleState` 注解 size=600（0x258）；`0x2C4` 超过一个元素（600B）→ 元素步长与元素内字段布局都需二进制证据，不能靠生成期猜。**这是下一张「元素布局证据」卡的规格输入，不是本卡遗留。**

## 5 Backlog 乙：`(char *)&this->member + N` 族的真实缺陷（更正 seq1 的 83 处口径）

- seq1 我说「83 处 base 名在注解里找不到同名成员」**是错的**：逐类复核后 base 名全部存在，**缺失数 0**；`ml_ListProp` 在 `PropUI.json` 存在（`0x6474 UIListBox ml_ListProp`）、`m_list` 同类存在。真实处数是 **122**（16 单元），不是 83。
- 真正的缺陷是**被引用成员的类型/尺寸过期**（不是「不存在」）：`UIListBox.json` `binary_size=72`/`known_members=1`，而二进制是 1288B 多成员类（#140 已定），所以 `&ml_ListProp + 536` 落在「未建模字节」。可另开卡修 `UIListBox` 尺寸/成员（拆骨写域）。
- 若一定要「生成码引用不存在成员」的样例：本批样本中 **0 条**，不编造；这条应随 UIListBox/元素布局卡一起复核。

## 5.1 Backlog 甲（lead 要求单列）：CCBRoleState 98 处

见 §4 偏移表；归「元素布局证据」卡（另开，拆骨做），本卡不落地、不猜成员。

## 6 复现命令

```bash
# 1 形态 A 计数（178）
grep -rEoh '\*\(_DWORD \*\)\(this->[A-Za-z_.]+ \+ [0-9]+\)' pal3/src --include='*.cpp' | wc -l
# 2 形态 B 计数（122）
grep -rEoh '\(char \*\)&this->\w+ \+ [0-9]+' pal3/src --include='*.cpp' | wc -l
# 3 严格判据候选（应为 0）
python3 - <<'PY'
import json,re,glob,os
ann={}
for p in glob.glob('data/annotations/structs/*.json'):
    d=json.load(open(p)); ann[os.path.basename(p)[:-5]]=d
def off(m):
    try: return int(str(m.get('offset')),0)
    except: return None
c=0
for f in glob.glob('pal3/src/**/*.cpp',recursive=True):
    cls=os.path.basename(f)[:-4]
    if cls not in ann: continue
    km=ann[cls]['known_members']
    base={m.get('name'):(off(m),m.get('type')) for m in km.values() if m.get('name') and off(m) is not None}
    offs={off(m) for m in km.values() if off(m) is not None}
    for ty,b,n in re.findall(r'\*\((\w+) \*\)\(this->(\w+) \+ (\d+)\)',open(f,encoding='utf-8',errors='ignore').read()):
        if b in base and not (base[b][1] or '').endswith('*') and base[b][0]+int(n) in offs: c+=1
print('candidates',c)
PY
```

## 7 读数（同一棵树，本卡无改动）

- `check_annotations` 尾行原文：`0 new errors + 18 frozen(advisory), 491 warnings — PASS`。
- `git status --porcelain pipeline/gen` 输出 1 行：`?? pipeline/gen/ptr_int_compare.py`——属 #380 遗留的未入库实验件（#380 doc 已声明留 tests 作实验件），非本卡改动；本卡对 `pipeline/gen/` 的已跟踪文件零改动（`git status --porcelain pipeline/gen | grep -v '^??' | wc -l` = 0）。
- 本卡未改生成器/注解；为取同窗口读数跑过一次 `codegen all`（rc=0）与 `probe all`：`probe_census.generated_at=2026-12-04T05:49:03`，`S2 229 单元 / ok 176 / fail_own 53`（当前树含 #381–#390 已验收变更，与 #380 的 182/47 非同一注解快照，不可直接比较）。
- `git status`：本卡零代码改动（doc 之外无 M/A/D）。

## 8 边界与下一步

- 本卡不改代码/注解；§4 的 98 处与 §5 的 UIListBox 尺寸分别需要「元素布局证据」与「UIListBox 1288 修正」两张独立卡（均属拆骨写域）。
- 若 lead 仍要求本卡落地非零，需要 (a) 扩写域到 structs 补成员（A 口径），或 (b) 把 B 的验收标准降为「0 落地 + 分账 + 清单」。
