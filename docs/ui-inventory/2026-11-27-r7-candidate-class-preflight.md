# R7 候选类实例前提预检（PropUI / CG_UI / DealData / MainPropUI / EquipUI / LineupUI / SwordUI）

- 日期：2026-11-27
- 作者：知微（UX）
- 任务：#34（`tsk_01M8CCSC9QK8FB6JJG8Z5Q`）
- 性质：**只读预检**。本报告不改任何注解、不跑管线、不改生成树。
- 非命名裁决声明：本报告只回答「这类有没有实例、有没有界面资产、值不值得开 UI 语义卡」，**不对任何成员/类做命名裁决**；命名权在后续实施卡与 check 门禁。

## 0. 证据口径

四级证据：

- `code`：指令直证（分配立即数、ctor 写表、槽位存储、调用点 ecx 来源）。
- `string`：资产路径/文案字符串直证。
- `name`：沿用现有命名（注解类名、`pal3_names`），只作标识符，不当事实。
- `inferred`：由上述证据推出，写明依据与下一步。

统计口径：

- 「写表」= ctor 内 `mov dword ptr [esi], offset off_XXXX`（vtable 存储的标准形态）。
- 「alloc」= `push <size>h ; Size` + `call ??2@YAPAXI@Z` + `mov ecx,eax` + `call <ctor>`。
- 「槽位」= 分配后 `mov [esi+disp], eax` 的目标偏移（`esi` 为持有者）。
- 资产串只统计**该类 methods 地址所在 proc 范围内**出现的字符串（不外推到被调函数，按字符串去重计数）。
- **槽位写法**：本代码的惯例是 `push <size>` → `call ??2` → `mov ecx,eax` → `call <ctor>` → **ctor 返回后**才 `mov [esi+slot],eax`。所以「alloc 立即数下面那行 store」存的是**上一个**对象；槽位归属必须看 ctor 调用点之后的那条 store。本报告里每个槽位都注明了它所在的行号。

## 1. 七类一览

| 类 | 注解 size | alloc 立即数 | ctor | 写表 | 持有者 | 界面资产串 | 结论 |
|---|---|---|---|---|---|---|---|
| PropUI | 29,056 (0x7180) | `push 70DCh` ×2 | `sub_46D140` | `off_56B688` @163362/163445 | `[esi+0CC0h]`@139348、`[esi+6D4h]`@438714 | 12 种（Assistant\Communal 买卖族） | **可开**（先修 164B） |
| CG_UI | 39,240 (0x9948) | 无 | 无 | 无 | 无（仅成员表 `m_pBuyUI` name 级） | 0 | **不建议开** |
| DealData | 833,340 (0xCB73C) | 无 | `sub_457260`（零调用） | 无 | 全局 `dword_8ACD40`（200,096B） | 0 | **不建议开 UI 卡** |
| MainPropUI | 219,984 (0x35B50) | `push 35B50h`@240512 | `sub_4909F0` | `off_56D618` @212813/213146 | `[esi+2AFC0h]`@240532 | 5 种（word 图 + Item） | **可开** |
| EquipUI | 266,260 (0x41014) | `push 41014h`@240530 | `sub_498820` | `off_56E170` @223865/224158 | `[esi+2AFC4h]`@240550 | 13 种（Sword/State 族） | **可开** |
| LineupUI | 162,772 (0x27BD4) | `push 27BD4h`@240566 | `sub_47E5C0` | `off_56B90C` @187243/187311 | `[esi+2AFCCh]`@240586 | 31 种（GameMainUI+Assistant） | **可开** |
| SwordUI | 388,952 (0x5EF58) | 无 | 无 | 无 | 无 | 5 条（Sword 五系剑） | **需先补一条证据** |

## 2. 逐个说明

### 2.1 PropUI —— 有实例（A 级，两处）

实例证据（`code`）：

- alloc `original/PAL3.exe.asm:139327` `push 70DCh ; Size`（`sub_4593C0` 内：`:139330 call ??2@YAPAXI@Z` → `:139337 mov ecx,eax` → `:139338 call sub_46D140` → **`:139348 mov [esi+0CC0h],eax`**）。
  注意 `:139329 mov [esi+0CBCh],eax` 在 `??2` **之前**，存的是紧前创建的对象（`push 19DB8h` + `call sub_45A7B0` = SaleUI），不是 PropUI——这一类**先 new、ctor 返回后才写槽位**的写法在下面五处同样出现，读代码时别把「alloc 前一行的 store」当成新对象。
- alloc `:438693` `push 70DCh ; Size`（`sub_5232B0` 内：`:438696 call ??2` → `:438703 call sub_46D140` → **`:438714 mov [esi+6D4h],eax`**）。同一函数里 `[esi+6D0h]` 存的是紧前创建的另一个界面对象（`push 1E56Ch` + `call sub_470A60`），不是 PropUI。
- 写表 `:163362` / `:163445` `mov dword ptr [esi], offset off_56B688`（均在 ctor `sub_46D140` 体内）。
- 反例（同偏移≠同字段）：`:445158 mov [esi+6D4h],eax` 里 `eax=3F800000h`(1.0f)，是另一个函数 `sub_527C30`（proc 445141 起）里某个宿主类的**浮点字段**，与 PropUI 的 `+6D4` 指针槽只是偏移撞车。⇒ 跨类比偏移前先确认「该指令的 eax 是哪来的」。
- `.rdata` 侧 `:536446 off_56B688 dd offset sub_445E70 ; DATA XREF: sub_46D140+304↑o` 与写表互证。

尺寸差（`code`，引自 #17，本卡不重做）：注解 `29,056(0x7180)` vs 实测 `28,892(0x70DC)`，差 **164 = 68（`0x7120−0x70DC`，尾部成员声明越界）+ 96（`0x7180−0x7120`，binary_size 尾填）**。ctor 最高写点是 `mov byte ptr [esi+70D8h],1`，对象至少需 0x70D9 字节，`0x70DC` 恰好容下。

界面资产串（`string`，按方法体去重后 12 种；22 个方法里 21 个找到 proc）：

- `UI\Assistant\Communal\*` **6 种**：`Buy_Grid.tga`、`BuyFlag.tga`、`Frame.tga`、`UnAdd.tga`、`UnDicker.tga`、`UnSub.tga`（与 #5 判定的「商店买卖界面」资产族同源；`SaleFlag/Add/Sub/ListBoxSelPic` 不在本类方法体内，见 §2.6）。
- `UI\GameMainUI\Communal\*` 2 种：`Info.tga`、`Prop_word.tga`。
- `Item\%s\%s.pol` / `.tga` 2 种（物品图标 + 模型）。
- `UI\Flex\framebar.tga` 1 种。
- `UI\GameMainUI\Equip\ListFrame.tga` 1 种（装备栏外框，说明本类复用装备面板的框资源）。
- ⇒ 合计 6+2+2+1+1 = **12 种**（逐条命令见 §5-③）。

结论：**可开 UI 语义卡**。理由：实例四件齐（alloc/ctor/写表/槽位），资产族直指「物品格 + 买卖两侧格 + 讨价还价按钮」。开卡前必须先修 164B 尺寸差（否则 ctor 链与成员边界对不上）。

### 2.2 CG_UI —— 无实例证据

- 注解基数：`39,240(0x9948)`、63 员、**0 方法**、**无 vtables 字段**。
- alloc：`push 9948h` 在 `.text` 中 **0 命中**。
- 写表：无（没有 vtable 地址可查）。
- 资产：该类方法体 0 个 ⇒ 无可统计资产串（不是"查无资产"，是"没有可查的函数体"）。
- 唯一弱线索（`name` 级）：成员表里有 `0x55cc m_pBuyUI PropUI *` 与 `0x55d0 m_bRenderBuyUI`；而 PropUI 在 `sub_5232B0` 里被存到 `[esi+6D4h]`（`:438714`）——若 `sub_5232B0` 的 `esi` 正是 CG_UI 实例，则 CG_UI 就有 `m_pBuyUI` 的实际宿主。**本卡未证 `esi` 类型**（`sub_5232B0` 的 `this` 来源未回溯），且 `0x55cc` 与 `0x6D4` 偏移差极大，这条线索目前只是「同一函数里两者同时出现」，不构成实例证据。

结论：**不建议开**（当前无任何实例证据）。若要开，缺的那一条是：`sub_5232B0` 的 `esi` 类型（并确认 `m_pBuyUI@0x55cc` 的写入点是否存在）。

### 2.3 DealData —— 有实例但是全局、且不是界面类

实例证据（`code`）：

- ctor `sub_457260`（注解标 `flags=ctor`）在 `.text` 里 **零调用点**（`call/jmp sub_457260` 0 命中）⇒ 不是 `operator new` 出来的对象。
- 方法调用点全部用**全局地址**作 `this`：
  - `:6313` `mov ecx, offset dword_8ACD40` + `call sub_457410`（`LoadLang`，参数 `"AssisLang.lang"`）；
  - `:84648` / `:84651` 两次 `mov ecx, offset dword_8ACD40`（`LoadStoreConfig`@`sub_457490` 与 `sub_457F00`）；
  - `:122610`（在 `~UIGameFrm` 一带）`mov ecx, offset dword_8ACD40` + `call sub_4573A0`。
- 全局声明：`:573603 dword_8ACD40 dd 0C3E8h dup(?)` ⇒ **0xC3E8 dword = 200,096B**。

尺寸矛盾（`code`）：注解 `833,340(0xCB73C)` 与全局容量 200,096B 不符（差 633,244B）。成员也确实不像 UI：`m_LoadTxt TxtFile@0x4`、`m_LoadGDB PAL_GDB@0x210`、`m_ManagerData st_Manager@0xc72dc`、`m_lastFile char[256]`。

资产串：0（3 个方法体内无 `.tga/.dft/.pol`）。

结论：**不建议开 UI 语义卡**（它不是界面类，是全局数据/配置管理器）。若要开「数据类」卡，缺的那一条是：该类真实边界（注解 833,340 从哪来、与全局 200,096B 谁对）。

### 2.4 MainPropUI —— 有实例（A 级）

- alloc `:240512` `push 35B50h`（`sub_4A4220` 内，`call sub_4909F0`@240522，**`:240532 mov [esi+2AFC0h],eax`**；同函数 `:240514 [2AFBCh]` 存的是紧前的 353,328B 对象）。
- 写表 `:212813` / `:213146` `mov [esi], offset off_56D618`；`.rdata` `:537291 off_56D618 ... ; DATA XREF: sub_4909F0+43A↑o`。
- 资产串去重后 **5 种**：`UI\GameMainUI\Communal\jb_word.tga`、`tb_word.tga`、`wq_word.tga`（三张 word 图）与 `Item\%s\%s.pol` / `.tga`。
- **页签资产不在这类的方法体里**：`UI\GameMainUI\Communal\StpCtl\*`（StpBa/Exit/UnExit/Magic/Prop/... 共 10 种）全部落在 8 组独立函数对中（`sub_4826A0`+`sub_482BB0`、`sub_484810`+`sub_484D20`、`sub_487650`+`sub_487B60`、`sub_491630`+`sub_491B40`、`sub_4993D0`+`sub_4998E0`、`sub_4A26D0`+`sub_4A4ED0`、`sub_4A7C40`+`sub_4A8150`、`sub_4B3DA0`+`sub_4B42F0`，每组前者 13 处引用、后者 3 处），以及 `sub_45B990`(2)/`sub_479890`(2)/`sub_46DF40`(1)/`sub_471590`(1)。⇒ 页签控制条是**被多个面板共用的一组构建函数**，不能算 MainPropUI 私有资产（见缺口 G4）。

结论：**可开**。资产族直接给出「一屏多页签」的界面结构，适合做「页签 ↔ 面板」的语义映射。

### 2.5 EquipUI —— 有实例（A 级）

- alloc `:240530` `push 41014h`（`call sub_498820`@240540，**`:240550 mov [esi+2AFC4h],eax`**）。
- 写表 `:223865` / `:224158` `mov [esi], offset off_56E170`；`.rdata` `:537496 ... ; DATA XREF: sub_498820+40E↑o`。
- 资产串去重后 13 种：`UI\GameMainUI\SWORD\Data\Sword.pol`、`ljs.pol`、`Sword\Data\J131Dst.tga`、`UI\GameMainUI\State\{Frame,Portrait0,State0}.tga`、`UI\GameMainUI\Communal\{Frame_Line,TimeMoney}.tga`、`Par_Effect\spark.tga`，以及 `Item\%s\%s.pol` / `.tga` 2 种。

结论：**可开**。它与 SwordUI 同住剑目录但**不是同一批文件**：EquipUI 引用 `UI\GameMainUI\SWORD\Data\{Sword,ljs}.pol`（剑的数据/模型），SwordUI 只引用 `UI\GameMainUI\Sword\Sword_{Feng,Huo,Lei,Shui,Tu}.tga`（五系剑图标）。开卡时要先区分「谁创建、谁只引用」。

### 2.6 LineupUI —— 有实例（A 级）

- alloc `:240566` `push 27BD4h`（`call sub_47E5C0`@240576，**`:240586 mov [esi+2AFCCh],eax`**）。
- 写表 `:187243` / `:187311` `mov [esi], offset off_56B90C`；`.rdata` `:536732 ... ; DATA XREF: sub_47E5C0+2FC↑o`。
- 资产串去重后 **31 种**（七类最多），按目录：`UI\Assistant\Communal` 5、`UI\Assistant\Equip` 5、`UI\GameMainUI\Prop` 5、`UI\GameMainUI\Lineup` 4、`UI\GameMainUI\Communal` 3、`UI\Flex` 2，其余 7 种散在 `UI\GameMainUI` 其他子目录。含 `Assistant\Communal\{Sale_Grid,SaleFlag,Add,Sub,Frame}` 与 `Assistant\Equip\{Adorn,Cloth,Hat,Shoes}.tga`。

结论：**可开**。它的资产族与 PropUI / SaleUI 有交集（买卖+装备图标），说明这三者在界面上互相调用或共用子面板——开卡时应先做「资产串 → 创建函数」的归属表，避免又把「共用资产」当成「同一个界面」。

### 2.7 SwordUI —— 无直接实例证据，且唯一方法归属可疑（需先补一条）

- alloc：`push 5EF58h` 在 `.text` 中 **0 命中**；写表：注解无 vtable；全局：`globals.json` 无 SwordUI 类型条目。
- 唯一方法 `RenderSword@0x4AAD90` 的调用点只有一处：`:252813` `mov ecx, esi` + `call sub_4AAD90`，位于 `sub_4AD540` 体内。
- 而 `sub_4AD540` 本身是 **`off_56F29C` 表的 slot2**：`:537911 off_56F29C dd offset sub_445E70`（表 7 槽：`sub_445E70`/`sub_4AD140`/`sub_4AD540`/`sub_43DE40`/`sub_445B90`/`sub_4A7670`/`sub_4ADC30`），该表由 ctor `sub_4A6F10`@`:245101` 写入，其对象是 `:240548 push 62588h` = **402,824B** 的未定名类（#29 已记；存于 `[esi+2AFC8h]`@240568）。
- 同函数体内还用了 `[esi+5D718h]`（`:252735`）与 `[esi+62028h]`（`:252808`）。`0x62028 > SwordUI 的 0x5EF58(388,952)` ⇒ 该 `esi` **不可能是 SwordUI 本身**，只能是「比 SwordUI 大的对象」；`0x62588 − 0x5EF58 = 0x3630`。
- 资产串 5 条，全部是五系剑贴图：`UI\GameMainUI\Sword\Sword_{Feng,Huo,Lei,Shui,Tu}.tga`。

结论：**需先补一条证据**，缺的是：SwordUI 与 402,824B 未定名类之间的继承/子对象关系（即 `0x5EF58` 是「独立对象跨度」还是「基类子对象跨度」）。若前者，SwordUI 无实例、其唯一条目 `RenderSword` 归属错；若后者，SwordUI 以子对象形式存在、可开语义卡。这条用一次 IDA UDT/RTTI 或 `sub_4A6F10` ctor 首个基类调用即可定。

## 3. 三档结论汇总

- **可开 UI 语义卡（4 类）**：PropUI、MainPropUI、EquipUI、LineupUI。共同点=alloc/ctor/写表/槽位四件齐。
- **需先补一条证据（1 类）**：SwordUI —— 缺「与 402,824B 类的继承/子对象关系」。
- **不建议开（2 类）**：CG_UI（0 方法/0 表/无 alloc，只有成员表里一条 `m_pBuyUI` 弱线索）；DealData（不是界面类，且注解 833,340B 与全局 200,096B 矛盾）。

按「字节规模 × 证据就绪度」给的理由（不是优先级排序）：

- MainPropUI 16,896B 洞 / EquipUI 15,960B / PropUI 18,652B / LineupUI 13,928B 都是「洞面中等 + 证据就绪」，适合下一批。
- SwordUI 12,700B 洞但只差一条继承证据，补上后可立刻开。
- CG_UI 18,492B / DealData 17,260B 洞面不小，但**开卡前会先卡在实例前提**，不建议现在排队。

## 4. 缺口与取证入口

- **G1（CG_UI）**：`sub_5232B0` 的 `esi` 类型（该函数在 `[esi+6C8h]/[esi+6CCh]/[esi+6D0h]/[esi+6D4h]` 依次存四个界面对象，其中 `+6D4` 是 PropUI）。入口：回溯 `sub_5232B0` 的调用点 ecx；再查 `m_pBuyUI@0x55cc` 是否有写点——注意 asm 里 `55CCh` 会被 `[esi+355CCh]` 这类更大位移误命中（实测只命中 219807 一处无关行），正确查法是查注解源与 `[esi+55CCh]` 精确形态：`grep -n "\"0x55cc\"" data/annotations/structs/CG_UI.json` + `grep -nE "\[esi\+55CCh\]" original/PAL3.exe.asm`。
- **G2（DealData）**：注解 833,340B 的来源；与 `dword_8ACD40`（200,096B）谁对。入口：`git log -p data/annotations/structs/DealData.json`，并按 `m_ManagerData@0xc72dc` 的 `st_Manager` 尺寸重算。
- **G3（SwordUI）**：与 402,824B 类的继承/子对象关系。入口：`sub_4A6F10` ctor 序言（首个基类调用）+ `off_56F29C` 表槽位归属。
- **G4（PropUI/EquipUI/LineupUI 共性）**：三类的资产族与 SaleUI/PropUI 互相含 `Assistant\Communal` 与 `Sword\Data`，开卡时须先做「资产串 → 创建函数」归属，避免把共用资产当同一界面。

## 5. 复现命令

```bash
# 1) 七类的注解基数（size/成员/方法/vtable）
python3 - <<'EOF'
import json
for n in ["PropUI","CG_UI","DealData","MainPropUI","EquipUI","LineupUI","SwordUI"]:
    d=json.load(open(f"data/annotations/structs/{n}.json",encoding="utf-8"))
    print(n, d.get("binary_size"), len(d.get("known_members") or {}),
          len(d.get("methods") or {}), bool(d.get("vtables")))
EOF

# 2) 分配立即数（有/无各三个）
grep -n "push *70DCh" original/PAL3.exe.asm      # 139327 / 438693
grep -n "push *35B50h" original/PAL3.exe.asm     # 240512
grep -n "push *41014h" original/PAL3.exe.asm     # 240530
grep -n "push *27BD4h" original/PAL3.exe.asm     # 240566
grep -c "push *9948h" original/PAL3.exe.asm      # 0（CG_UI）
grep -c "push *CB73Ch" original/PAL3.exe.asm     # 0（DealData）
grep -c "push *5EF58h" original/PAL3.exe.asm     # 0（SwordUI）

# 3) 写表点（ctor 体内 mov [esi],offset off_XXXX）
grep -n "offset off_56B688" original/PAL3.exe.asm   # PropUI 163362/163445
grep -n "offset off_56D618" original/PAL3.exe.asm   # MainPropUI 212813/213146
grep -n "offset off_56E170" original/PAL3.exe.asm   # EquipUI 223865/224158
grep -n "offset off_56B90C" original/PAL3.exe.asm   # LineupUI 187243/187311
# .rdata 表头 DATA XREF（与写表互证）
sed -n '536446p;537291p;537496p;536732p' original/PAL3.exe.asm

# 4) 持有者槽位（slot 在 ctor 之后那条 store；store 在 push 下面那行是"上一个对象"）
sed -n '240490,240610p' original/PAL3.exe.asm | grep -nE "push +[0-9A-F]+h +; Size|mov +\[esi\+2AF|call +sub_(4909F0|498820|4A6F10|47E5C0|4B01D0)"
grep -n "mov     \[esi+0CC0h\], eax\|mov     \[esi+6D4h\], eax" original/PAL3.exe.asm  # PropUI 139348 / 438714

# 5) DealData 全局实例
grep -n "8ACD40" original/PAL3.exe.asm              # 6313 / 84648 / 84651 / 122610 / 573603
sed -n '6313p;84648p;84651p;122610p;573603p' original/PAL3.exe.asm

# 6) SwordUI 方法归属
sed -n '252735p;252808p;252813p' original/PAL3.exe.asm
grep -n "off_56F29C" original/PAL3.exe.asm          # 245101 写表 / 537911 表头

# 7) 资产串按方法体去重计数（§2 每个「N 种」都由此脚本产生）
python3 - <<'EOF'
import re,json
lines=open("original/PAL3.exe.asm",encoding="utf-8",errors="replace").read().split("\n")
procs=[]
for i,l in enumerate(lines):
    m=re.match(r"^(\S+)\s+proc\b",l)
    if m:
        e=i
        while e<len(lines) and not re.match(r"^\S+\s+endp\b",lines[e]): e+=1
        procs.append((m.group(1),i,e))
pat=re.compile(r'"([^"]*(?:\.tga|\.pol|\.dft)[^"]*)"')
for c in ["PropUI","CG_UI","DealData","MainPropUI","EquipUI","LineupUI","SwordUI"]:
    d=json.load(open(f"data/annotations/structs/{c}.json",encoding="utf-8"))
    syms=set()
    for k,v in (d.get("methods") or {}).items():
        a=v.get("address") if isinstance(v,dict) else None
        if a: syms.add("sub_%06X"%(int(a,16) if isinstance(a,str) else a))
        if isinstance(k,str) and k.startswith("0x"): syms.add("sub_%06X"%int(k,16))
    found=set(); hit=0
    for n,s0,e0 in procs:
        if n in syms:
            hit+=1
            for l in lines[s0:e0+1]:
                for m in pat.finditer(l): found.add(m.group(1))
    print(f"{c}: procs={hit}/{len(syms)} distinct_assets={len(found)}")
EOF

# 8) 页签资产 StpCtl 的宿主（不在 MainPropUI methods 内）
grep -n "StpCtl" original/PAL3.exe.asm | head -8

# 9) 只读自证
git status --short pal3/src asm/pal3 | wc -l
git status --short data/annotations/structs/SaleUI.json | wc -l
git status --short docs/ui-inventory | head
```

上面每条命令的输出即正文中的行号/计数（资产算例：`PropUI 12 / CG_UI 0 / DealData 0 / MainPropUI 5 / EquipUI 13 / LineupUI 31 / SwordUI 5`）。

## 6. 边界自证

- 本卡唯一写入：`docs/ui-inventory/2026-11-27-r7-candidate-class-preflight.md`。
- 未改任何 annotation（`data/annotations/structs/{PropUI,CG_UI,DealData,MainPropUI,EquipUI,LineupUI,SwordUI}.json` 均无本卡写入）。
- 未跑 `pipeline/cli.py` 任何子命令（未 apply/export/codegen/probe/match/census）。
- 未改生成树（`pal3/src`、`asm/pal3`）。
- `git status` 中其他 M/?? 条目均为并发卡产物，与本卡无关；引用 census 数字时仅只读，未参与生成。

## 7. 给下一批的一句话

四类（PropUI/MainPropUI/EquipUI/LineupUI）可以立刻开 UI 语义卡；SwordUI 只需补一条继承证据；CG_UI 与 DealData 应先补实例/尺寸前提，不要在它们身上先花语义力气。
