# R8-T8 落位第三方核对：UITitle_ArcSave（88fe2440d）

## §0 结论

**PASS-WITH-NOTES**。尺寸 4,004B、bases `UIListBox@0`、删 `m_YesNo` 三项主判定成立；但 16B 两段中 `0xF98–0xFA0` 并非「真无证据」——它在 `InitEquipScreen`/`Render` 里有写读（`sub_47C1C0`/`sub_47C260`，`ecx=esi`），且 `0xF94` 是 4B 指针而非 `uchar[4]`。这两处是成员级必修项，不影响尺寸/布局，故不退回。

| 项 | 结果 |
|---|---|
| 尺寸 4,004 | PASS（`push 0FA4h` 全库 1 次；13 员首尾相接 +3B pad） |
| bases `UIListBox@0` / `base_size 72` | PASS（ctor 首调 `sub_43DCD0` 写 `off_56AD20`；`UIListBox.binary_size=72`） |
| 删 `m_YesNo` 改 10 int 头字段 | PASS（1→13 员；0x48/0x4C/0x50/0x54 与 0x58–0x6C 均有 asm 写点） |
| 16B 处置（0x70–0x78、0xF98–0xFA0） | **PASS-WITH-NOTES**：0x70–0x78 可作为 C 留白；`0xF98` 8B 是活字段、`0xF94` 类型错 |
| census 2,644→0 | PASS（本类逐笔）;全库 +669,208 不得归因本提交 |
| checker | 未入表（未知类 rc1）；`--all` rc1 由 PropUI/UIScenePanel 既有偏差 |
| match | L1 201→201，population 已变；3 个 LOST 非本类；未 rebaseline |

### 开工现场

```
$ git show --stat 88fe2440d
commit 88fe2440d6c51efcfa4dc762ea78bbec77e07907
...
 data/annotations/structs/UITitle_ArcSave.json | 96 +++++++++++++++++++++--
 data/status/bases_adjudications.json          | 11 ++-
 data/status/struct_holes_20261125.json        | 66 +++++++-----------
 3 files changed, 125 insertions(+), 48 deletions(-)

$ git status --short | wc -l
18
```
时点：2026-11-28 20:01:37 +0800。

## §1 尺寸三证（独立重算，不复用 #191 生成器）

1) 分配唯一：
```
$ grep -c "push    0FA4h" original/PAL3.exe.asm
1
asm:123322  push    0FA4h            ; jumptable 0044F8F6 case 3
asm:123330  call    sub_47BBF0
```
2) ctor 构造段（`sub_47BBF0`，asm:182777–182839）：
```
182795 call sub_43DCD0            ; 72B UIListBox
182796 lea ecx,[esi+80h]  / 182798 call sub_4422E0   ; 152
182799 lea ecx,[esi+118h] / 182801 call sub_4422E0   ; 152
182802–182809 ??_L(0x98,3,sub_4422E0,sub_442390)     ; 3×152=456 @1B0
182812/182815/182818 sub_43A770 ×3（+0x378/+0x4D0/+0x628）; 3×344=1032
182819 lea ecx,[esi+780h] / 182821 call sub_44B850   ; 2068
```
72+152+152+456+1032+2068=**3,932**；余 72B = `0x48–0x70` 头字段40B + `0x70–0x78` 8B + `0x78/0x7C` 8B + `0xF94`4B + `0xF98`8B + `0xFA0`1B + 尾pad3B。

3) 写界与成员闭合（生成器 `docs/audit/2026-11-28-r8-t8-landing-audit-gen.py`）：
```
MEMBERS 13 END 0xfa1 SIZE 4004 PAD 3
ALLOC push 0FA4h = 1
CTOR_CALL_SPANS [72, 152, 152, 456, 1032, 2068] SUM 3932 (alloc 4004, remaining fields/pad 72)
TAIL_EVIDENCE 4/4 ok (F94/F98/F9C live via sub_47C1C0/sub_47C260)
PASS
```
写界最高 `asm:182832 mov byte ptr [esi+0FA0h],1`；`0xFA1–0xFA4` 3B pad，与 `??2` 分配 4,004 一致。

## §2 bases / base_size / 删 `m_YesNo`

- ctor 首调 `asm:182795 call sub_43DCD0`；该函数：
```
96579 sub_43DCD0 proc near
96582 call sub_445AA0                 ; UIWnd ctor
96584 mov dword ptr [esi], offset off_56AD20   ; UIListBox 表
96585 mov dword ptr [esi+44h], 0
```
随后 ctor 末 `asm:182823 mov [esi],offset off_56B850` 写本类表。`UIListBox.binary_size=72`；本类 `base_size=72` 一致。全类无 `sub_43BB70`（UIFrameWnd ctor）调用 ⇒ 原 `UIFrameWnd@0` 错。
- `UITitle_ArcSave.json`：`bases=[UIListBox@0]`、`base_size=72`；`bases_adjudications.json` 有对应条目（ctor/dtor evidence 引 182795/182823、vtable 槽5）。
- `m_YesNo@0x48 MUIDialog` 已删：成员数 1→13（前后 JSON 实测）。头字段至少 4 条 asm：
```
183000 mov [esi+48h],eax
183001 mov [esi+4Ch],eax
183002 mov dword ptr [esi+50h],320h
183003 mov dword ptr [esi+54h],258h
```
ctor 另写 `58/5C/60/64/68/6C/7C`（182824–182830）。⇒ `0x48–0x70` 为 10 个 int、`0x78/0x7C` 各 1 int，`0x70–0x78` 为 8B 空档；原 `MUIDialog` 1,288B 覆盖整段是伪成员。

## §3 16B 两段复核（关键）

### 3.1 `0x70–0x78`（8B）——可以留白

对 8 个本类方法及两个 helper 做函数域扫描（`sub_47BBF0` ctor、`sub_47BD00` scalar dtor、`sub_47BD20` dtor、`sub_47BDF0` HideAll、`sub_47BE20` InitEquipScreen、`sub_47C1C0` helper、`sub_47C260` helper、`sub_47C370` Render、`sub_47C3A0` Update、`sub_47C430` OnMessage）：`+70h]`/`+74h]` 命中 **0**。全文件其他命中在 `sub_47C590`/`sub_47C9B0`/`sub_47CAD0`，其调用者不是本类。⇒ C 级 `m_unk_0x70 uchar[8]` + name_note 可接受；这是「构造未覆盖、方法也未访问」的真留白。

### 3.2 `0xF98–0xFA0`（8B）——不是无证据，必须改

`InitEquipScreen` 中：
```
183231 mov ecx, esi
183232 call sub_47C1C0
```
`sub_47C1C0`（asm:183270–183323）用 `ecx` 为 this，写：
```
183286 mov [esi+0F9Ch], eax
183287 mov [esi+0F98h], eax
183293 mov dword ptr [esi+0F94h], 0
183317 mov [esi+0F94h], eax        ; 指向带 +54h 成员的对象
```
`Render`（`sub_47C370`）：
```
183484 call sub_47C260
```
`sub_47C260`（asm:183331–183376）读：
```
183340 mov eax, [ecx+0F94h]        ; 当指针用
183356 mov edx, [ecx+0F9Ch]        ; float
183358 mov eax, [ecx+0F98h]        ; float
```
⇒ 提交说明的「16B 真无证据段」只对 `0x70–0x78` 成立；`0xF98–0xFA0` 是活跃的 8B（两个 float，值来自 `3F400000h`=0.75 或 `3F800000h`=1.0 的全局分支），`0xF94` 是 4B 指针。

**是否违反留白形/命名铁律**：`m_unk_<offset>` 是证据不足时的允许留白形，但这里不是证据不足；用它并标 C「零访问」是证据描述错误。成员名可暂保留 `m_unk_*`（语义未证）但必须改证据等级/类型，并在 name_note 写明写读点。尺寸不变，故不退回。

## §4 census 归因

本类（`git show 88fe2440d^` vs `88fe2440d`；census `struct_holes_20261125.json`）：

| 项 | 前 | 后 |
|---|---|---|
| size | 4,004 | 4,004 |
| members | 1 | 13（0 洞类不列入 classes） |
| holes | `[["0x550","0xfa4",2644]]` | 无条目（0 段/0B） |

旧洞 2,644B 逐笔：
- `0x550–0x780` 560B → 被 `0x378` 的 3×344 按钮数组覆盖（真建模，A-）
- `0x780–0xF94` 2,068B → 被 `0x780` 的 2,068B 内嵌对象覆盖（真建模，C）
- `0xF94` 4B + `0xF98` 8B + `0xFA0` 1B → 新尾字段（其中 8B 见 §3.2 必修）
- `0xFA1–0xFA4` 3B 对齐 pad（v3 不计洞）

⇒ 洞面 2,644→0 是**成员覆盖**，但其中 8B 的“无证据”表述不成立；`0x70–0x78` 8B 是从旧 `m_YesNo` 内显式拆出的留白。全库 `_meta` 201,308→870,516（+669,208）**不能归因本提交**：同提交 census 里 CCBStage 由 36B 涨到 671,888B（size 673,988→672,040，他卡同时点变更）；本类只贡献 −2,644B。archive 多份快照（after_equipui/propui/mainpropui/skillui/swordui…）该条目均为 4,004/1员/2,644B，可作旁证。

## §5 checker

```
$ python3 tools/r7_check/check_class.py UITitle_ArcSave
未知类 UITitle_ArcSave；可用: CCBRoleState, ..., UITitle
RC=1
```
该类**未入 ORACLE**。`--all` 原样（20:04）：
```
13 类 · PASS 5，偏差需修 2，待落位 6
PropUI    28892/29056 +164 ... 偏差需修
UIScenePanel 14236/+0 ... vtable≠0x56AFFC ... 偏差需修
RC=1
```
⇒ 本类缺覆盖（建议另卡/本卡后补）;当前 rc1 不是本类引起。

## §6 match

| 运行 | 时点 | L1 | matched/partial | population | metric |
|---|---|---|---|---|---|
| 开工前 `/tmp/r190_match.log` | 15:28 | 201 | 1219/1335, partial872 | 1232/1348→1219/1335 | L1字节8523/reloc2380(27.9%)/hidden1684(19.8%) |
| 落位后 `/tmp/t8_match.log` | 18:16 | 201 | 同 | 同 | 逐项相同 |

三限定：①编译产物截到原函数 `size` 再比；②截断后长度须相等，否则 partial；③重定位覆盖 4B 为 don't care（本例重定位占 L1 字节 27.9%，隐藏差异 1,684B=19.8%）。两次 population 已变（1232/1348→1219/1335），L1 不可做时间序列比较；ratchet 报 3 个 LOST（C2DSpark::CreateStars/~C2DSpark、UICoverFrm::SetCoverTexture），均非本类，且 15:28 运行已存在；未 rebaseline。

## §7 必修项（PASS-WITH-NOTES 的 notes）

1. `0xF94`：`unsigned char[4]` → 4B 指针类型（写 183293/307/317、读 183340；`[eax+54h]` 消费）。
2. `0xF98`：拆成 `0xF98`/`0xF9C` 两个 float（写 183286/287、读 183356/358）；删除「8 方法零访问」name_note，改为 B 级写读证据。
3. census 叙事：`16B 真无证据` → 仅 `0x70–0x78` 8B 真无证据；`0xF98`8B 是活字段。
4. （覆盖缺口）`check_class.py` 增 `UITitle_ArcSave` ORACLE：4004/15段/UIListBox@0/72/vtable 0x56B850，landed=True，max_holes 8（`0x70–0x78`真留白；若后续把它改洞）——本卡只报不改。
5. `0x70–0x78` 的 `m_unk_0x70` 可保留，但 name_note 应写明「函数域扫描 0 命中」，不要写「8 方法体内 0xF98/F9C 零访问」的混合句。

## §8 复现

```bash
git show --stat 88fe2440d
git status --short | wc -l
grep -c "push    0FA4h" original/PAL3.exe.asm
sed -n '182777,182842p' original/PAL3.exe.asm
sed -n '183218,183240p;183475,183492p;183270,183376p' original/PAL3.exe.asm
python3 docs/audit/2026-11-28-r8-t8-landing-audit-gen.py
python3 tools/r7_check/check_class.py --all
grep -E '^\[metric\]|matched .*L1|ratchet' /tmp/t8_match.log
```

## §9 只读自证

- 本卡只新增：`docs/audit/2026-11-28-r8-t8-landing-audit.md`、`docs/audit/2026-11-28-r8-t8-landing-audit-gen.py`。
- 未改 `data/annotations/`、`data/status/`、`pal3/src`；未跑管线；`check_class.py` 未改。
- 工作树 18 项 M 均为他人既有（含 `data/status/*`、`pipeline/_logs/*` 与两个子模块 dirty）。
