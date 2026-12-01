# UIGameFrm `+0x6E10` 的 2864B 对象身份与界面语义

> 任务 #88。只读卡：不改 annotation、不跑管线；写面仅 `docs/ui-inventory/`。
> 行号口径 = `original/PAL3.exe.asm` 的文件行号（非 VA），全部由生成器 `find()` 唯一命中求得。

## §0 结论摘要（先看这段）

1. **它是场景常驻 HUD 的复合子对象**：外层 72B 容器（`UIListBox` 派生，vtable `0x56B1BC`）里内嵌两块 panel ——
   `+0x48` 起 1012B 的**小地图 panel**（vtable `0x56B1DC`）与 `+0x43C` 起 1780B 的**队伍头像/状态 panel**（vtable `0x56B19C`）。
   `72 + 1012 + 1780 = 2864 = 0xB30`，与分配点 `push 0B30h` 闭合。
2. **分配与构造链（code 级）**：`L122403 push 0B30h` → `L122404 call ??2` → `L122411 call sub_452580`（ctor）→ `L122421 mov [esi+6E10h],eax` → `L122422 call sub_452670`（初始化）。
3. **界面判定（string + code）**：小地图 panel 载 `ui\scene\role.tga`、`ui\flex\map`、`ui\scene\map\base.tga`/`compass.tga`/`probe`；头像 panel 载 `ui\scene\face\bk.tga` + `hp.tga`/`mp.tga` + 四张状态小图 `bx`/`tm`/`sy`/`jj`。⇒ 场景里「地图 + 队伍头像/血蓝/状态」这一层。
4. **显隐**：外层 Render `sub_4526F0` 与 Update `sub_4526C0` 都以 `dword_DBD898 == 0Ch` 为门（`L127973` / `L127945`，Update 过门后走 `sub_445C60`，`L127960`）；`sub_44F8D0` 的 `case 0`（默认场景模式）直接返回 `[edi+6E10h]`（`L123247`）；`sub_44F430` 析构时对 `[esi+6E10h]` 调槽 5（删）并清 0（`L122615`/`L122621`）。
5. **与 0x6E14 / 0x6E18 是兄弟**：三者由同一个 `InitUIComponents` 依次 `new` 后分别存 `+6E10`/`+6E14`/`+6E18`，**不是嵌套**（见 §4 表）。

## §1 分配点与构造链

| # | asm 行 | 指令（原文） | 含义 |
|---|---|---|---|
| 1 | 122403 | `push    0B30h           ; Size` | 分配 2864B（0xB30） |
| 2 | 122404 | `call    ??2@YAPAXI@Z    ; operator new(uint)` | `operator new` |
| 3 | 122411 | `call    sub_452580` | ctor `sub_452580`（写 vtable `0x56B1BC`） |
| 4 | 122421 | `mov     [esi+6E10h], eax` | 挂到 UIGameFrm `+0x6E10` |
| 5 | 122422 | `call    sub_452670` | 初始化 `sub_452670`（建两块 panel 的资产/尺寸） |
| 6 | 127818 | `mov     dword ptr [esi], offset off_56B1BC` | 外层 ctor 写自己的表 `off_56B1BC` |

ctor 体（`sub_452580`，L127792 起）：`call sub_43DCD0`（基类，72B，其体 L96584 写 `off_56AD20`=UIListBox）→ `lea ecx,[esi+48h]; call sub_452790`（内嵌地图 panel）→ `lea ecx,[esi+43Ch]; call sub_451CC0`（内嵌头像 panel）→ 写本表。

## §2 内部布局（三层，逐段闭合）

| 偏移 | 长度 | 构造器 / 内容 | vtable | 界面含义 | 证据 |
|---|---|---|---|---|---|
| +0x000 | 72 | `sub_43DCD0` 基类（UIListBox 72B） | `0x56AD20` | 外层容器（列表式渲染 `sub_43DDF0`） | L127810 |
| +0x048 | 1012 | `sub_452790` 小地图 panel | `0x56B1DC` | 场景小地图/方位盘（见 §3.1） | L127813 |
| +0x43C | 1780 | `sub_451CC0` 头像状态 panel | `0x56B19C` | 队伍头像 + HP/MP + 状态图（见 §3.2） | L127816 |

### 2.1 内嵌小地图 panel `sub_452790`（1012B = 0x3F4）

| 偏移 | 长度 | 构造器 | vtable | asm |
|---|---|---|---|---|
| +0x000 | 72 | `sub_445AA0`（UIWnd 基类） | — | L128063 |
| +0x044 | — | `sub_43A770` | 见构造器 | L128064 |
| +0x19C | — | `sub_4422E0` | 见构造器 | L128067 |
| +0x234 | — | `sub_442E10` | 见构造器 | L128070 |
| +0x2EC | — | `sub_444F60` | 见构造器 | L128073 |
| +0x3AC | — | `sub_445EA0` | 见构造器 | L128076 |
| （合计） | 1012 | 五件 + 基类首尾相接：0x44→0x19C→0x234→0x2EC→0x3AC→0x3F4 | `0x56B1DC` | L128080 |

> 注：`+0x44` 的 `sub_43A770` 写 `0x56AC70`（344B 类，注解暂未具名）；`+0x234` 的 `sub_442E10` 写 `0x56AE10`（flex 条）；`+0x2EC` 的 `sub_444F60` 是 192B 文本区；`+0x3AC` 的 `sub_445EA0` 是 72B 串对象。

### 2.2 内嵌头像 panel `sub_451CC0`（1780B = 0x6F4）

| 偏移 | 长度 | 构造器 / 内容 | 说明 | asm |
|---|---|---|---|---|
| +0x000 | 72 | `sub_445AA0` | UIWnd 基类 | L126967 |
| +0x044 | 244 | `sub_43F7F0` | 按钮 1（表 `0x56AD64`，`sub_43F7F0` 是该表 ctor） | L126968 |
| +0x138 | 244 | `sub_43F7F0` | 按钮 2 | L126971 |
| +0x22C | 456 | `??_L` 3×152（`sub_4422E0`） | 3 个 152B 容器（状态图框） | L126977 |
| +0x3F4 | 152 | `sub_4422E0` | 1 个 152B 容器 | L126982 |
| +0x494 | 608 | `??_L` 4×152（`sub_4422E0`） | 4 个 152B 容器 | L126988 |
| +0x490 | 4 | ctor 写 0 | 3×152 与 4×152 之间的标量 | L126995 |

闭合：`0x44+0xF4=0x138`、`0x138+0xF4=0x22C`、`0x22C+3×0x98=0x3F4`、`0x3F4+0x98=0x48C`、`0x494+4×0x98=0x6F4`，末件止 `0x6F4=1780`，与 `0xB30−0x43C` 一致。

## §3 界面功能判定（哪一屏 / 可见形态）

### 3.1 小地图 panel：`ui\scene\map\*` + `ui\scene\role.tga`

| 资产串 | asm 行 | 所属函数 | 界面含义 |
|---|---|---|---|
| ui\scene\role.tga | 128194 | sub_4528F0 | 场景地图底图/罗盘/探针/角色标记 |
| ui\flex\map | 128209 | sub_4528F0 | 场景地图底图/罗盘/探针/角色标记 |
| ui\scene\map\base.tga | 128253 | sub_4528F0 | 场景地图底图/罗盘/探针/角色标记 |
| ui\scene\map\compass.tga | 128276 | sub_4528F0 | 场景地图底图/罗盘/探针/角色标记 |
| ui\scene\map\probe | 128289 | sub_4528F0 | 场景地图底图/罗盘/探针/角色标记 |

`sub_4528F0` 是这块 panel 的初始化函数（由 `sub_452670` 以 `push esi` + `push 64h` 调用，L128175）：先给串对象设 `ui\scene\role.tga`（L128194），再 `sub_445B90` 设窗口矩形，然后用 `ui\flex\map`（九宫）搭地图底（L128209），最后 `base.tga`/`compass.tga`/`probe` 三件套画地图与罗盘（L128253/L128276/L128289）。

### 3.2 头像/状态 panel：`ui\scene\face\*`

| 资产串 | asm 行 | 所属函数 | 界面含义 |
|---|---|---|---|
| ui\scene\face\bk.tga | 127142 | sub_451E50 | 头像框 / 血条 / 气条 / 状态小图 |
| ui\scene\face\hp.tga | 127217 | sub_451E50 | 头像框 / 血条 / 气条 / 状态小图 |
| ui\scene\face\mp.tga | 127194 | sub_451E50 | 头像框 / 血条 / 气条 / 状态小图 |
| ui\scene\face\bx.tga | 127236 | sub_451E50 | 头像框 / 血条 / 气条 / 状态小图 |
| ui\scene\face\tm.tga | 127237 | sub_451E50 | 头像框 / 血条 / 气条 / 状态小图 |
| ui\scene\face\sy.tga | 127238 | sub_451E50 | 头像框 / 血条 / 气条 / 状态小图 |
| ui\scene\face\jj.tga | 127239 | sub_451E50 | 头像框 / 血条 / 气条 / 状态小图 |

`sub_451E50`（由 `sub_452670` 调用，L127097）用 `bk.tga` 做头像底（L127142），`mp.tga`/`hp.tga` 做两条（L127194/L127217），再把 `bx`/`tm`/`sy`/`jj` 四张状态小图分别塞进 4 个 `+0x494` 组容器（L127236–L127239 四连 `mov [esp+..],offset aUi`）。另有头像模板串 `ui\scene\face\face%d\face%02d.tga`（L127717）说明头像图形是按角色编号拼路径的。

### 3.3 显隐与调用面（code 级）

| 行为 | 判据（asm） | 说明 |
|---|---|---|
| 渲染门 | L127973 `cmp     eax, 0Ch` | `sub_4526F0`：`dword_DBD898==0Ch` 时才绘制外层（→`sub_43DDF0`） |
| 更新门 | L127945 `cmp     dword_DBD898, 0Ch` / L127960 `call    sub_445C60` | `sub_4526C0`：同条件时走 `sub_445C60`（子控件更新） |
| 模式 0 取面板 | L123247 `mov     eax, [edi+6E10h] ; jumptable 0044F8F6 case 0` | `sub_44F8D0` 的 `case 0` 直接返回本对象 ⇒ 默认场景模式下的当前面板 |
| 析构 | L122615 `mov     ecx, [esi+6E10h]` | `sub_44F430` 对 `[esi+6E10h]` 调槽 5 后清 0 |
| 模式 10 通知 | L122918 `mov     ecx, [ebp+6E10h]` | `sub_44F610` 里 `ebx==0Ah` 分支对本对象发槽 0（参数 0） |

## §4 与 `+0x6E14` / `+0x6E18` 的关系

| 槽 | 对象 | 尺寸 | 创建（asm） | 关系 |
|---|---|---|---|---|
| +0x6E10 | 本卡对象（场景 HUD 复合层） | 2864 / 0xB30 | L122403 push 0B30h → L122411 ctor | 兄弟 |
| +0x6E14 | `RoleStatePanel`（#26 已定名） | 176,256 / 0x2B080 | L122423 push 2B080h → L122431 ctor → L122442 init | 兄弟 |
| +0x6E18 | `UITitle_YXXX`（#26 已定名） | 3,832 / 0xEF8 | L122463 push 0EF8h → L122471 ctor | 兄弟 |

三者都是 `UIGameFrm::InitUIComponents` 里独立 `new` 后各自存槽，**互不嵌套**；本对象的块在其内部（见 §2），与 `RoleStatePanel` 的结构无关。

注解现状（`data/annotations/structs/UIGameFrm.json`）：`0x6e10 m_pGameObj unsigned char *`、`0x6e14 m_nMode RoleStatePanel *`、`0x6e18 m_pGameObjB UITitle_YXXX *` ——本对象的槽位已有成员，但类型是 `unsigned char *`（占位），内部 2864B 的布局（§2）在注解里没有分解；本卡不改注解，只提供落位依据。

## §5 命名候选（只给候选，不裁决归属）

| 候选名 | 依据 | 等级 |
|---|---|---|
| `m_pSceneHud` | 场景常驻 HUD（地图 + 头像/状态）复合层；`case 0` 默认场景模式下返回本对象（L123247） | code + string |
| `m_pSceneMapFaceLayer` | 结构直译：小地图 panel + 头像 panel 两层（§2.1/§2.2） | code |
| `m_pSceneMiniMapPanel`（仅指 `+0x48` 内嵌件） | `ui\scene\map\*` + `ui\flex\map` 资产族 | string |

> 禁数字后缀与 `slot_`；不裁决归属（归属由落位卡与 check 门禁定）。

## §6 未决与下一步取证

1. `bx`/`tm`/`sy`/`jj` 四张状态小图各代表哪种状态：需读 `sub_451E50` 后半段（`L127237` 起）与 `sub_452420` 的置位逻辑；本卡只证「四张状态小图进了 4 个容器」。
2. `dword_DBD898==0Ch`（模式 12）在游戏语义里是哪一屏：`sub_436ED0` 是唯一设 mode12 的调用点（L85059），但它自身是 thunk 形态；需从调用者（战斗/存档流程）反推。
3. 小地图 panel 的 `+0x44`（344B 类，表 `0x56AC70`）用途：本卡只给「panel 内第 1 件」，未读其 Render 语义。
4. 注解侧 `UIButton.binary_size=344` 与本卡实测的「按钮 244B（0x44→0x138）」冲突，属另一张卡的尺寸裁决题（此处只记录，不下结论）。

## §7 复现命令

```bash
python3 docs/ui-inventory/2026-11-27-uigamefrm-0x6e10-gen.py   # 重跑本报告（脚本自己写文件）
grep -n "push    0B30h" original/PAL3.exe.asm                 # 分配点
sed -n '127792,127822p' original/PAL3.exe.asm                        # ctor 体
sed -n '128175,128335p' original/PAL3.exe.asm                        # 小地图 panel 初始化
sed -n '127097,127297p' original/PAL3.exe.asm                        # 头像 panel 初始化
```

## §8 边界自证（生成时实跑照抄）

```
$ git status --short pal3/src asm/pal3
（无输出）
$ git status --short data/annotations/structs
M data/annotations/structs/MainPropUI.json
 M data/annotations/structs/PropUI.json
 M data/annotations/structs/RoleStatePanel.json
 M data/annotations/structs/SaleUI.json
 M data/annotations/structs/Scene.json
 M data/annotations/structs/SwordUI.json
 M data/annotations/structs/UIGameFrm.json
 M data/annotations/structs/UITitle_JDHY.json
$ git ls-files docs/ui-inventory | wc -l
0   # 整目录未跟踪（此前各卡同样如此）
$ python3 -c "import json;print(json.load(open('data/annotations/structs/UIGameFrm.json'))['binary_size'])"
28268
# 上面 M 状态文件的 mtime：
00:21:56   data/annotations/structs/UITitle_JDHY.json
02:18:13   data/annotations/structs/UIGameFrm.json
03:21:55   data/annotations/structs/SaleUI.json
04:02:18   data/annotations/structs/PropUI.json
05:42:25   data/annotations/structs/MainPropUI.json
06:48:30   data/annotations/structs/RoleStatePanel.json
06:48:30   data/annotations/structs/Scene.json
06:48:30   data/annotations/structs/SwordUI.json
# 本卡开工时间 07:21:58；上列 mtime 全部早于开工 ⇒ 这些改动是并发卡（#61 等）的，不是本卡
```

本卡只读：未改任何 annotation、未跑 `pipeline/cli.py` 任何子命令、未改生成树；本卡只写 `docs/ui-inventory/` 下两件（报告 + 生成器）。
