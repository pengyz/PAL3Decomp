# R8 第六类 oracle + 六列执行清单：UICoverFrm（扎营界面）

> 对象选取（抄 `docs/audit/2026-11-27-r8-candidate-list.md` 原句）：
> - `:13`：「首批建议 **5 张**：CCBRoleState（尺寸修正）→ UIScenePanel → CCBUIPanel → MainEquipUI → UITitle。」
> - 第六位起按 §1 top-12 顺延为 `PalScriptMgr`（`:44`，§2.2 判 **blocked：实例形式未证、且非界面类**）。其后的 `ScriptSystem`（`:46`）、`RoleSystem`（`:48`）、`UITitle_QCYM`（`:50`）同样 blocked；§2.1「可直接开」仅 5 类且均已交付。
> - 故按卡面「取其后首个可开类」取 §2.3 中唯一以「找构造点/宿主槽位」为放行条件、且属界面类的 `UICoverFrm`；本卡补其构造点与宿主（§1）。此选择属 **scope 扩展**，请 PMO 追认。

- 类名：`UICoverFrm`
- 真尺寸：**12,956B（0x329C）**，独立分配
- 洞字节/段数：**对象内 13 段 / 1,049B**；另 **7 段 / 1,883B** 越出真尺寸（注解仍按 14,952B 计，合计 census 2,932B / 20 段）
- 取自 `#113` 排序第六位（跳因见上）

## §0 口径

- 证据等级：`A`=指令直证（asm 行号+原文）；`A-`=共用对象构造（ctor/表地址已证）；`B`=构造已定位但内部类型/类名未证；`C`=无本类写点或仅有算术边界，标「实施时需补证」，不给类型。
- 段表由 ctor `sub_52BA10`（asm:450712–450809）算术闭合推出，**17 个构造段 + 0x5D4–0x5D8 的 4B 尾隙**，Σ=12,956=0x329C；脚本断言。
- 洞面取 `data/status/struct_holes_20261125.json`（v3 对齐感知口径）；因注解尺寸比真尺寸大，洞面按真尺寸切成「对象内/越界」两栏，两栏之和仍= census 2,932B。
- 「0 命中」扫描面：本类 8 个方法体（§10.2），基址寄存器 esi/ebp/ebx/eax/ecx/edx/edi，匹配 `[reg+NNNh]`；`lea reg,[esi+Xh]` 记基址偏移。

## §1 对象存在形式与宿主（blocker 补齐）

- 分配：`sub_52B3B0` 内 `asm:450474 push 329Ch ; Size` → `450477 call ??2` → `450482 call sub_52BA10`（ctor）→ 存 `[esp+168h+var_158]`。
- 构造点：UI 总工厂 `sub_44F8D0` 的 `loc_44FD1D`（jumptable 0044F8F6 分支）`asm:123512 call sub_52B3B0`。
- 宿主：`asm:123513 mov dword_BFDA80, esi`；该全局随后在 `asm:7880`、`asm:8305`、`asm:122956` 被读作 UICoverFrm*。⇒ 对象是**挂在 UI 总工厂上的全局单件指针**，不是无主类；§2.3 的放行条件满足。
- 类语义佐证：ctor 链上资产为 `SubGame\Encampment\Encamp_Scene\%s.pol`（asm:449841）、`EncampFlag\WZ07..WZ10\`（asm:450363/450370/450377/450384）、`Encamp.scene`（asm:450414）、`Encamp.rmk`（asm:451039）。⇒ 扎营（Encampment）界面；注解里的主菜单成员名与本类资产互斥（见 §8-4）。

## §2 尺寸三证

1. **分配立即数唯一**：`grep -c "push    329Ch"`=1（asm:450474，带 `; Size`）；全库无第二处 `329Ch` 分配。
2. **ctor 建链求和**：`sub_52BA10` **17 个构造段**首尾相接，加 4B 尾隙：
   `72 + 8 + 272 + 524 + 256 + 28 + 152 + 180 + 608 + 16 + 152 + 152 + 7,760 + 24 + 1,368 + 1,368 + 12 = 12,952`；`+4B（0x5D4–0x5D8 对齐间隙）= 12,956 = 0x329C`。
   关键子链：`L450731 call sub_43DCD0`（基类 72B）→ `[58h]=0x320`/`[5Ch]=0x258` → `L450737 call sub_431870`（+0x160，512B 清 + `[+200h/+204h/+208h]`=0 ⇒ 524B 块）→ `sub_4422E0` 容器 → `??_L(0x5D8,0x98,4)` → `??_L(0x978,0x610,5)`（5×1,552B）→ 两个 `sub_4A12F0`（+0x27E0/+0x2D38，各 1,368B）→ `[3299h]=1`。
3. **写界**：ctor 对 `[esi+disp]` 的最高位移是 `asm:450801 mov byte ptr [esi+3299h], 1`；无 ≥0x329C 的 this 写点（§10.2 扫描面现算）。
4. **注解差额**：`UICoverFrm.json binary_size=14,952`，比真尺寸多 **1,996B（0x7CC）**；尾部成员从 0x32A1 起全部越界（§8-1）。

## §3 洞面（对象内 13 段 / 1,049B；越界 7 段 / 1,883B）

| 对象内洞起点 | 终点 | 字节 | 落在段 | 成因 | 可用证据 |
|---|---|---:|---|---|---|
| `0x1F0` | `0x1F8` | 8 | `0x0160` | 已构造未建模（清零块内空槽） | `sub_431870` 512B 清零覆盖；无本类字段写点 |
| `0x1150` | `0x11C8` | 120 | `0x0978` | 已构造未建模（云层元素内部） | `??_L(0x978,0x610,5)` 构造 5×1,552B 元素；元素类未注册 |
| `0x15C4` | `0x1600` | 60 | `0x0978` | 同上 | 同上 |
| `0x19FC` | `0x1A38` | 60 | `0x0978` | 同上 | 同上 |
| `0x2164` | `0x21D0` | 108 | `0x0978` | 同上 | 同上 |
| `0x2268` | `0x2270` | 8 | `0x0978` | 同上 | 同上 |
| `0x2308` | `0x2310` | 8 | `0x0978` | 同上 | 同上 |
| `0x23A8` | `0x23B0` | 8 | `0x0978` | 同上 | 同上 |
| `0x2448` | `0x2450` | 8 | `0x0978` | 同上 | 同上 |
| `0x2518` | `0x2520` | 8 | `0x0978` | 同上 | 同上 |
| `0x25E0` | `0x25E8` | 8 | `0x0978` | 同上 | 同上 |
| `0x300C` | `0x3290` | 644 | `0x2D38` | 已构造未建模（UIRoleDialog 内部） | `L450786 call sub_4A12F0` 构造 1,368B 对话框 |
| `0x3298` | `0x3299` | 1 | `0x3290` | 对齐留白 | 12B 状态块写点止于 0x3299；0x3298 单字节无访问 |

**断言**：13 段和=**1,049B**；全部落在 §4 段表内（成因=共用对象内部/对齐/未证块，逐段见表）。

| 越界洞起点 | 终点 | 字节 | 说明 |
|---|---|---:|---|
| `0x32A1` | `0x3648` | 935 | ≥0x329C，不属本对象 |
| `0x3650` | `0x36E8` | 152 | 同上 |
| `0x36F0` | `0x36F4` | 4 | 同上 |
| `0x3744` | `0x3798` | 84 | 同上 |
| `0x379C` | `0x38D0` | 308 | 同上 |
| `0x38D4` | `0x3908` | 52 | 同上 |
| `0x390C` | `0x3A68` | 348 | 同上 |

**总账**：1,049 + 1,883 = **2,932B**（= census `hole_bytes`；脚本断言）。

## §4 六列执行清单（脚本生成）

| 段偏移 | 长度 | 类型 | 拟用名 | 证据等级 | 证据指针 |
|---|---:|---|---|---|---|
| `0x0000` | 72 | UIListBox | 基类子对象 | A | ctor L450731 call sub_43DCD0 |
| `0x0048` | 8 | 待补证 | — | C | 跨度 0x48–0x50=8B；ctor 无写点；扫描面见 §2 |
| `0x0050` | 272 | 待补证 | — | C | 跨度 0x50–0x160=272B；L450735/L450736 仅写 [58h]/[5Ch] |
| `0x0160` | 524 | 待补证 | — | C | 跨度 0x160–0x36C=524B；L450737 call sub_431870（512B 清 + [200h..]） |
| `0x036C` | 256 | 待补证 | — | C | 跨度 0x36C–0x46C=256B；0 命中；扫描面见 §2 |
| `0x046C` | 28 | int[6]+uchar[4] | m_layoutParams | A | L450740 一簇写 46Ch/470h/474h/478h/47Ch/480h/484h/485h/487h |
| `0x0488` | 152 | UIFrameContainer | m_frameA | A- | ctor 同型 152B/表 0x56ADD0；L450751 |
| `0x0520` | 180 | 待补证 | m_unk_0x520 | B | L450754 call sub_442E10（写表 0x56AE10） |
| `0x05D8` | 608 | UIFrameContainer[4] | m_frames | A- | L450758 `??_L(0x5D8,0x98,4)` |
| `0x0838` | 16 | int[4] | m_invalidIdx | A | L450789 [838h..847h]=-1 |
| `0x0848` | 152 | UIFrameContainer | m_frameB | A- | L450751 call sub_4422E0 |
| `0x08E0` | 152 | UIFrameContainer | m_frameC | A- | L450751 call sub_4422E0 |
| `0x0978` | 7760 | uchar[7760] | m_cloudElements | B | L450772 `??_L(0x978,0x610,5)`；元素 ctor sub_52BBD0 |
| `0x27C8` | 24 | int[5]+uchar[4] | m_stateBlock | A | L450797 一簇写 27C8h/27CCh/27D0h/27D4h/27D8h/27DEh/27D9h |
| `0x27E0` | 1368 | UIRoleDialog | m_dialogA | A- | L450777 call sub_4A12F0 |
| `0x2D38` | 1368 | UIRoleDialog | m_dialogB | A- | L450786 call sub_4A12F0 |
| `0x3290` | 12 | uchar[12] | m_logoState | A | L450801 [3299h]=1；[3290h]/[3294h] 见方法体 |

- `C` 段共 4 个（0x0048/0x0050/0x0160/0x036C），实施时需补证，不给类型/名；各段字节跨度写在证据指针列。
- **间隙 0x5D4–0x5D8（4B）不是构造段**：0x520+180=0x5D4，下一构造点 0x5D8，`[5D4h]` 无写点；单列 C 级尾隙，不计入 17 个构造段。
- `B` 段 2 个：0x0520（sub_442E10 控件）与 0x0978（5×1,552B 云层元素）：元素 ctor `sub_52BBD0` 已证（7×`sub_4422E0` 152B + 2×`sub_43F7F0` 244B = 1,552B），但元素类未注册、无类名；落位卡按不透明数组处理。
- 0x0520 的 `sub_442E10`（写表 0x56AE10）构造已证，类未注册，按 B 级不透明控件。

## §5 横向对照（#115/#117/#124/#143）

| 同型族 | 本类 | 对照 | 结论 |
|---|---|---|---|
| 152B `UIFrameContainer`（0x56ADD0） | 0x488/0x848/0x8E0 + 0x5D8×4 + 云层元素内 7×5 | #115/#117/#124/#143 均见 152B | 同类同尺寸 ✅ |
| 1,368B `UIRoleDialog`（0x56E190） | 0x27E0/0x2D38 | #124 两个、#143 四个 | 同类同尺寸 ✅ |
| 344B `UIButton`（0x56AC70 族） | **无** | #115 三处、#143 三处 | 本类不用 344B ✅（口径差异） |
| 248B `UIPushButton` | **无** | #115 六处 | 本类不用 248B |
| 1,208B `UITextListPanel` | **无** | #124 6×1,208 | 本类不用 1,208B |
| 192B 文本块（0x56AE48） | **无** | #117 两处 | 本类不用 192B |
| 244B `UIButton`（0x56AD64） | 云层元素内 2×5 | #130/#131 亦见 244B | 同类同尺寸 ✅ |

> 结论：本类没有 344/248/1208/192 族，故不存在「同族尺寸不一致」；出现的 152/1368/244 与既有四类一致。

## §6 共用构建层（单列，不得私有命名）

- `UIFrameContainer`（表 0x56ADD0，152B）：本类 0x488/0x848/0x8E0/0x5D8×4，落位时只按容器数组引用，不得在 UICoverFrm 私有命名其内部字段。
- `UIRoleDialog`（表 0x56E190，1,368B）：0x27E0/0x2D38，同上。
- `UIButton`（表 0x56AD64，244B）：仅出现在云层元素 `sub_52BBD0` 内部，属元素类，不属 UICoverFrm。
- **无页签栏共用构建层**：全类方法体无 `Communal\StpCtl\*` 资产，与 #118/#130 的页签栏口径不同（差异，不是冲突）。

## §7 验收检查点（落位卡逐条勾）

1. `grep -c "push    329Ch"`=1，且 `450477 call ??2` 紧随其后。
2. ctor `sub_52BA10` 17 个构造段 Σ=12,952 + 4B 尾隙 = 12,956；报告 §2 的加式可复算。
3. ctor 最高 this 位移=0x3299，无 ≥0x329C 写点。
4. 洞面 13 段/1,049B + 越界 7 段/1,883B = 2,932B（= census）。
5. 六列清单 17 行；C 段 4 行均未给类型/名；0x5D4–0x5D8 尾隙单列。
6. bases 按 §8-2 改为 UIListBox@0（本卡只报不改）。
7. 生成器 `docs/audit/2026-11-27-r8-batch1-oracle-6-gen.py` 连跑两遍输出逐字相同，TABLE_MD5=`7d2ddd64a60c020ab90500054734a0e8`。
8. 落位只动 `UICoverFrm.json`（另卡）；本卡只读。

## §8 冲突与口径（只报不改）

1. **尺寸多 1,996B**：注解 14,952，真 12,956；尾部 `0x32A1` 起的成员（含 `m_CoverWnd@0x3700`、`0x379C`、`0x38D0`、`0x3908` 等）全部在分配之外。落位时必须先裁到 0x329C，否则洞面/成员均不可信。
2. **bases 错**：注解 `UIFrameWnd@0`（72B），但 ctor 首调 `sub_43DCD0`（写 `off_56AD20`=UIListBox，72B），从未调用 `sub_43BB70`（UIFrameWnd ctor，才写 `off_56ACB8`+`[44]=0`）⇒ 真基类应为 **UIListBox@0**；0x44–0x48 应显 4B 尾隙。
3. **vtable 表**：注解第一表 0x570830（7 槽，slot1 Render 0x52C450、slot2 Update 0x52C480、slot6 OnMessage 0x52CA10）；本卡只登记，不裁决第二表 0x5706EC。
4. **类身份 vs 成员名互斥**：ctor/方法资产全是 `SubGame\Encampment\*`（扎营），而注解成员名是主菜单语义（`m_XDGS`/`m_QCYM`/`m_XJTM`/`pLoadingFrm` 等）。本卡按 asm 记「扎营界面」，注解名只作 `name` 级，不作证据；改名交另卡。
5. **0x36C–0x46C 无写点**：本类 8 个方法体均 0 命中，保持 C 级，不猜类型。

## §9 只读自证

- 本卡仅新增两个文件：报告 `docs/audit/2026-11-27-r8-batch1-oracle-6.md`、生成器 `docs/audit/2026-11-27-r8-batch1-oracle-6-gen.py`（均为 `??`）。
- 未修改 `data/annotations/**`、未跑 `apply/export/codegen/probe/match`。
- 工作树中 `UICoverFrm.json` 无 diff；`git status --short` 的其他 M 为他人既改。

## §10 复现

### 10.1 生成器（两遍一致）

```bash
cd /home/peng/workspace/PAL3Decomp
python3 docs/audit/2026-11-27-r8-batch1-oracle-6-gen.py | tail -1
# ALLOC 450474 WRITE_MAX 0x3299 TABLE_MD5 7d2ddd64a60c020ab90500054734a0e8
```

### 10.2 关键命令

```bash
grep -n "push    329Ch" original/PAL3.exe.asm          # 仅 450474
sed -n '450712,450809p' original/PAL3.exe.asm          # ctor 17 段 + 4B 尾隙
sed -n '123512,123513p' original/PAL3.exe.asm          # call sub_52B3B0 / dword_BFDA80=esi
python3 - <<'PY'
import json
d=json.load(open('data/status/struct_holes_20261125.json'))
c=[x for x in d['classes'] if x['cls']=='UICoverFrm'][0]
print(c['size'],c['members'],c['hole_bytes'],c['total_holes'])
print(sum(h[2] for h in c['holes'] if int(h[0],16)<0x329C))
print(sum(h[2] for h in c['holes'] if int(h[0],16)>=0x329C))
PY
```
