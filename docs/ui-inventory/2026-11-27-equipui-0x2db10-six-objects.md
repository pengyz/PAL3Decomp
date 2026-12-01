# EquipUI `0x2DB10` 六个 1,208B 对象：身份与界面语义（#93）

> 只读取证：数据来自 `original/PAL3.exe.asm`（行号为文件行号）与 `data/annotations/structs/EquipUI.json`；
> 本报告不改 annotation、不跑管线。所有行号由生成脚本 `2026-11-27-equipui-0x2db10-six-objects-gen.py` 现场求得（唯一命中，否则断言失败不出稿）。

## §0 结论摘要

1. `0x2DB10` 起**六个对象**，每个 **1,208B（0x4B8）**，总 **7,248B（0x1C50）**，区段 `0x2DB10–0x2F760`。
2. 每个对象 = 一个**可滚动文本列表面板**（8 行 × 84B 行结构 + 行计数 + 顶行索引 + 选中行 + 滚动条），vtable `0x56AD40`（8 槽）。
3. 六个对象是 EquipUI 的**六页内容面板**，由 `sub_49AEA0` 的 `switch` 一次只显示一个、隐藏其余五个；六页标题分别来自 `Resume/Treasure/Attack/Smelt/Ancient/Special_word.tga`。
4. 卡面写的「344B」**不成立**：344B 属于紧邻的另一段 `0x2C48C`（6×344 的页签按钮组），两者是不同的对象。
5. `cls_43dfc0` 是**地址式占位类名，不可用**；语义候选见 §6（`UITextListPanel`），并附 name_note 依据链。

## §1 六个对象的构造点

| # | 对象偏移 | ctor 调用 asm 行 | 元素尺寸 | 说明 |
|---|---|---|---|---|
| 1 | `0x2DB10` | L223808（`lea ecx,[esi+2DB10h]`）→ L223810 `call sub_43DFC0` | 1,208 (0x4B8) | 第 1 页内容面板 |
| 2 | `0x2DFC8` | L223811（`lea ecx,[esi+2DFC8h]`）→ L223813 `call sub_43DFC0` | 1,208 (0x4B8) | 第 2 页内容面板 |
| 3 | `0x2E480` | L223814（`lea ecx,[esi+2E480h]`）→ L223816 `call sub_43DFC0` | 1,208 (0x4B8) | 第 3 页内容面板 |
| 4 | `0x2E938` | L223817（`lea ecx,[esi+2E938h]`）→ L223819 `call sub_43DFC0` | 1,208 (0x4B8) | 第 4 页内容面板 |
| 5 | `0x2EDF0` | L223820（`lea ecx,[esi+2EDF0h]`）→ L223822 `call sub_43DFC0` | 1,208 (0x4B8) | 第 5 页内容面板 |
| 6 | `0x2F2A8` | L223823（`lea ecx,[esi+2F2A8h]`）→ L223825 `call sub_43DFC0` | 1,208 (0x4B8) | 第 6 页内容面板 |

- 六次 `lea` 的步长恒为 `0x4B8`，`0x2DB10 + 6×0x4B8 = 0x2F760` 即下一对象段起点（区段闭合）。
- 外层 vtable：`off_56AD40`（asm L535694），8 槽 = `sub_445E70` / `sub_43E8A0` / `sub_43EBE0` / `sub_43E520` / `sub_445B90` / `sub_43E100` / `sub_43E480` / `sub_43E1C0`。
- 析构由 EquipUI dtor 逐个调 `sub_43E120`（`lea ecx,[esi+2DB10h]` 起六处）。

## §2 单个对象的内部结构（`sub_43DFC0`，L96953–L97045）

| 偏移 | 长度 | 内容 | 证据 |
|---|---|---|---|
| `+0x00` | 72 | 基类 UIWnd（`sub_445AA0`） | ctor 首调 |
| `+0x44` | 4 | 四色字节（`FA/37/37/C8`，随 `gbColorQuad::ColorQuadFmt` 换序）；**位于基类 UIWnd(0x48) 子对象内，不是本类新增字段** | ctor 写 `[esi+44h..47h]` |
| `+0x50` | 8 | 滚动条/滚动状态（`sub_4410F0` 初始化）；`0x48` 是基类 UIWnd 的末 4B，不在本类展开 | L96994 `lea ecx,[esi+50h]` → L96996 `call sub_4410F0` |
| `+0x1B0` | 4 | **行数**（ctor 清 0；`sub_43E5C0` 以其为循环上界，行结构步长 `0x54`） | L97020 `mov [esi+1B0h], edi`；L97675 `mov eax,[esi+1B0h]` |
| `+0x1B4` | 8×84=672 | **8 行行结构** `??_L`(8,0x54) | L96998 |
| `+0x1F8` | 4 | **待证**（`sub_43E5C0` 读入作 `sub_432770` 的参数，不是行数） | L97670 `mov ebp,[esi+1F8h]` → L97674 `call sub_432770` |
| `+0x454` | 16 | 滚动视图字段组：`+0x454`=16、`+0x458`=16、`+0x45C`=顶行索引、`+0x460`=选中行(−1=无选中)，被 `sub_43E5C0` 作 `idiv` 除数/步长用 | L97027 `[esi+454h]=eax`、L97029 `[esi+458h]=eax`、L97037 `[esi+460h]=0FFFFFFFFh`；`sub_43F5B0` 维护顶行/选中 |
| `+0x4B4` | 4 | 末字段（ctor 末笔写，定 size） | L97019 `mov dword ptr [esi+4B4h],edi` |

Render `sub_43E8A0`（槽 1）按 `[esi+1B0h]` 行数循环、用 `sub_540070`/`sub_540440` 逐行绘字，行可见数由 `sub_43EBA0` 算；`sub_43F5B0` 负责滚动/选中（调 `sub_442060` 同步滚动条）。**结论：这是一个文本列表控件，不是按钮、不是图像格。**

## §3 界面功能判定：六页内容面板

页切换分发在 `sub_49AEA0`（`jpt_49AF2E`，6 个 case），每个 case：

| case | 显示对象 | 隐藏其余 | 标题字资产 | 页号写入 `[+27Ch]` |
|---|---|---|---|---|
| 0 | `0x2DB10` | 5 个（`push ebp`=0） | `UI\GameMainUI\Communal\Resume_word.tga` | 0 |
| 1 | `0x2DFC8` | 5 个（`push ebp`=0） | `UI\GameMainUI\Communal\Treasure_word.tga` | 1 |
| 2 | `0x2E480` | 5 个（`push ebp`=0） | `UI\GameMainUI\Communal\Attack_word.tga` | 2 |
| 3 | `0x2E938` | 5 个（`push ebp`=0） | `UI\GameMainUI\Communal\Smelt_word.tga` | 3 |
| 4 | `0x2EDF0` | 5 个（`push ebp`=0） | `UI\GameMainUI\Communal\Ancient_word.tga` | 4 |
| 5 | `0x2F2A8` | 5 个（`push ebp`=0） | `UI\GameMainUI\Communal\Special_word.tga` | 5 |

- 六页语义（按标题字资产）：**Resume 履历 / Treasure 宝物 / Attack 攻击 / Smelt 熔炼 / Ancient 古物 / Special 特殊**。
- 页轮转：`sub_49AAF0`（L226156）按 `[esi+60h]` 递增、跳过禁用页（使能标志数组 `[esi+26Dh..]`），写 `[esi+274h]=页号` 后调 `sub_49AEA0`；两处调用点：L234779（OnMessage `sub_4A0370` 内）、L235019（同函数直接页切换）。
- 因此这六个对象**不是六个独立弹窗**，而是同一屏内互斥切换的六页；同一时刻只有一页可见。

## §4 元素尺寸判定：1,208 而不是 344

| 证据 | 内容 | 结论 |
|---|---|---|
| ctor 末笔字段 | `mov dword ptr [esi+4B4h], edi`（L97019） | dword ⇒ 对象至少到 `0x4B8` |
| 六次实例步长 | `lea` 六处：L223808, L223811, L223814, L223817, L223820, L223823 | 步长 `0x4B8` |
| 区段长度 | `0x2F760 − 0x2DB10 = 0x1C50 = 7,248 = 6 × 1,208` | 六对象整块闭合 |
| 344B 归属 | `0x2C48C` 的 `lea eax,[esi+2C48Ch]`（L223778）+ `push 158h`（L223779） | 344B 是**页签按钮组**，不是这六个对象 |

## §5 `cls_43dfc0` 的可用性与正名

- **不可用**：`cls_<地址>` 是反编译期的地址式占位名，不含语义；`data/annotations` 里也没有该类的条目。
- **本卡结论**：该类是「可滚动文本列表面板」，语义候选 **`UITextListPanel`**（name_note：基类 UIWnd + 8 行文本行结构 + 行计数/顶行索引/选中行 + 滚动条 + Render 逐行绘字，见 §2；六实例作为六页内容面板，见 §3）。
- 命名禁令：不用 `slot_`、不用数字后缀；`cls_43dfc0` 可以作**取证过程中的临时指针**，但不得进 annotation 作为成员类型名。

## §6 与 EquipUI #43 48 段的位置关系

- #43 段 31 = `0x2DB10 / 7,248`：正是本卡的六个对象整体；#43 把它记成「6×1,208 对话框」时用的是 `cls_43dfc0` 占位名。
- #43 段 22 = `0x2C48C / 2,064`：6×344 的**页签按钮组**（本卡 §4 的 344B 出处），与本卡六对象相邻但不同段。
- 两段之和 `7,248 + 2,064 = 9,312`，只占 EquipUI 266,260 的一小部分；其余段不受本卡影响。

## §7 未决与下一步

1. **六页各自的行内容由谁填**：以 `esi` 为基址引用这六个偏移的函数只有 `sub_498820`、`sub_499030`、`sub_49AEA0`、`sub_49E8E0`、`sub_4A0370`（ctor / dtor / 切页 / 两个可见性开关处），没有任何「追加行或写行文本/行数」的调用点。可能是本 exe 版本未接线（面板只显示空列表），也可能填充走 `<edi + 偏移>` 之类的间接路径；若要落成员，这一条必须另行取证。
2. `[+0x50]` 滚动状态内部字段（`sub_4410F0` 初始化）与 `[+0x1B4]` 行结构内部字段语义（每行 84B 至少含文本指针/颜色/高亮）未逐字段定，需要读 Render 的取字段方式；`[+0x1F8]` 只知被读入作 `sub_432770` 参数，语义待证。
3. 页号字段有两套：`[+27C]`（切页时写 0–5）与 `[+274]`（页轮转时写），二者用途差异未定。

## §8 复现

```bash
python3 2026-11-27-equipui-0x2db10-six-objects-gen.py
```

## §9 只读自证

```
$ git status --short pal3/src asm/pal3
(无输出)
$ git status --short data/annotations/structs
 M data/annotations/structs/EquipUI.json
 M data/annotations/structs/MainPropUI.json
 M data/annotations/structs/PropUI.json
 M data/annotations/structs/RoleStatePanel.json
 M data/annotations/structs/SaleUI.json
 M data/annotations/structs/Scene.json
 M data/annotations/structs/SwordUI.json
 M data/annotations/structs/UIGameFrm.json
 M data/annotations/structs/UITitle_JDHY.json
$ ls -l --time-style=+%m-%d\ %H:%M data/annotations/structs/{EquipUI,MainPropUI,PropUI,RoleStatePanel,SaleUI,Scene,SwordUI,UIGameFrm,UITitle_JDHY}.json
  11-27 07:23  data/annotations/structs/EquipUI.json
  11-27 05:42  data/annotations/structs/MainPropUI.json
  11-27 04:02  data/annotations/structs/PropUI.json
  11-27 06:48  data/annotations/structs/RoleStatePanel.json
  11-27 03:21  data/annotations/structs/SaleUI.json
  11-27 06:48  data/annotations/structs/Scene.json
  11-27 06:48  data/annotations/structs/SwordUI.json
  11-27 02:18  data/annotations/structs/UIGameFrm.json
  11-27 00:21  data/annotations/structs/UITitle_JDHY.json
（以上均为他卡并发改动；本卡开工 07:33，上述 mtime 全部早于开工。）
$ git ls-files docs/ui-inventory | wc -l
0
```

说明：`docs/ui-inventory/` 整目录未纳入 git（`git ls-files` 为 0），报告与生成脚本均只在该目录内新增；本卡未运行 `pipeline/cli.py` 任何子命令。
