# #371 carrier unpaired 6 类 + suspect 3 条：dtor 对偶与槽位证据

日期：2026-12-03
范围：只读证据 + 5 条对偶落地；`binary_size` 全部未动。

## §1 六类 unpaired：逐类定谳

| 类 | deleting | 对偶目标 | 槽值（rdata 直读） | 定谳 |
|---|---|---|---|---|
| AStarPathFinder | `0x401030` slot0 | `0x401050` | `0x56A600+0 = 0x401030` | 成立，已落地 |
| Actor | `0x4083B0` slot0 | `0x4083D0`（未注解） | `0x56A6D0+0 = 0x4083B0`；另表 `0x56AAC4+0 = 0x41F340` | **不成立/待证据** |
| CCBRoleState | `0x456B60` slot5 | `0x456B80` | `0x56B364+20 = 0x456B60` | 成立，已落地 |
| CCBStage | `0x51DD80` slot5 | `0x51DDA0` | `0x5705D0+20 = 0x51DD80` | 成立，已落地 |
| CCBStageCam | `0x504060` slot0 | `0x504080` | `0x56FD78+0 = 0x504060` | 成立，已落地 |
| CCBUICtrl | `0x519360` slot5 | `0x519380` | `0x5704C8+20 = 0x519360` | 成立，已落地 |

### AStarPathFinder
deleting `0x401030` 首三条：`56`(push esi) / `8b f1`(mov esi,ecx) / `e8 1b 00 00 00`(call `0x401050`)；随后 `f6 44 24 08 01`(test flag) / `e8 …`(call `0x541D10` operator delete) / `c2 04 00`(ret 4)。
complete `0x401050` 首三条：`56` / `8b f1` / `c7 06 00 a6 56 00`(mov [esi],`0x56A600`)；尾 `5e`(pop esi) / `c3`(ret)。
rdata `0x56A600`：`0x401030, 0x4014E0, 0x4014F0, 0x41400000, 0x3F000000, …` ⇒ 槽0=deleting。

### Actor（不落地）
- `0x4083B0` deleting 首：`56 8b f1 e8 18 00 00 00`(call `0x4083D0`)；尾 operator delete。
- `0x4083D0` 体（11B）：`c7 01 d0 a6 56 00`(mov [ecx],`0x56A6D0`) / `e9 75 8c ff ff`(jmp `0x401050`)——是 ICF 折叠到 AStar complete 的**别名 complete**，当前未注解。
- 注解的 `~Actor 0x41F340` 体：`56 8b f1 e8 18 00 00 00`(call `0x41F360`) + `f6 44 24 08 01`(test flag) + `e8 …`(operator delete) + `c2 04 00` ⇒ 它是**删除式**，不是 `0x4083B0` 的 complete。
- `0x41F360` 已是 `OnEvent`（sig 2×int，2 个调用点），不是 dtor。
- 结论：Actor 有两张表（`0x56A6D0`/`0x56AAC4`），当前注解缺 `0x4083D0` 且 `0x41F340` 形态标错；先要定“两表各属哪个子对象”，否则补 `0x4083D0` 会与现有 `~Actor` 重名。**待证据：两表 RTTI/ctor 写点归属、`0x4083D0` 的 ICF 源判定。** 本卡不动 Actor。

### CCBRoleState
deleting `0x456B60`：`56 8b f1 e8 18 00 00 00`(call `0x456B80`) + flag test + operator delete + `c2 04 00`。
complete `0x456B80`：SEH 序 `6a ff`/`68 4f 12 56 00`/`64 a1 00 00 00 00`；`0x456B9D c7 06 64 b3 56 00`(mov [esi],`0x56B364`)；尾 `64 89 0d 00 00 00 00`(restore fs:0) / `83 c4 10` / `c3`。
rdata `0x56B364+0x14 = 0x456B60`。

### CCBStage
deleting `0x51DD80`：`56 8b f1 e8 18 00 00 00`(call `0x51DDA0`) + flag test + operator delete + `c2 04 00`。
complete `0x51DDA0`：SEH 序；`0x51DDBD c7 06 d0 05 57 00`(mov [esi],`0x5705D0`)；尾 restore fs:0 / `83 c4 10` / `c3`。
rdata `0x5705D0+0x14 = 0x51DD80`。

### CCBStageCam
deleting `0x504060`：`56 8b f1 e8 18 00 00 00`(call `0x504080`) + flag test + operator delete + `c2 04 00`。
complete `0x504080`：SEH 序；`0x50409D c7 06 78 fd 56 00`(mov [esi],`0x56FD78`)；尾 restore fs:0 / `83 c4 10` / `c3`。
rdata `0x56FD78+0 = 0x504060`。

### CCBUICtrl
deleting `0x519360`：`56 8b f1 e8 18 00 00 00`(call `0x519380`) + flag test + operator delete + `c2 04 00`。
complete `0x519380`：SEH 序；`0x51939D c7 06 c8 04 57 00`(mov [esi],`0x5704C8`)；尾 restore fs:0 / `83 c4 10` / `c3`。
rdata `0x5704C8+0x14 = 0x519360`。

## §2 suspect 3 条：deleting 槽位证据与 L1 判对原因

| 类 | deleting | 槽证据 | L1 仍判对的原因 |
|---|---|---|---|
| EffCallBackNode | `0x4C34B0` | **无**：`0x56F758` 槽2=complete `0x4C3340`；deleting 的 call 目标 `0x4C34D0` 不在表内 | `??_GEffCallBackNode` 的字节与符号直接匹配；sdtor 静态锚定缺失≠字节不匹配 |
| UIFrameWnd | `0x43BB90` | **有**：`0x56ACB8+0x14 = 0x43BB90`；第二个 deleting `0x442D20` 在 `0x56ADF0+0x14` | 同左；注解 complete `0x4433C0` 写的是另一表 `0x56AE48`，与 deleting 的 call 目标不是同一对，不影响该 deleting 的 L1 |
| UIScenePanel | `0x44BE00` | **有**：`0x56B018+0x14 = 0x44BE00`；`0x43B4B0` 是另一删除式 | 同左；`0x44BE80` 是 `type=exclude` 的 complete，但 deleting 的字节匹配独立成立 |

**口径说明**：carrier suspect 的“无槽证据”指 `sdtor` 静态锚定（谁在 vtable 槽里指向它）缺失；`L1` 是“编译字节 vs 原函数字节”的判据，两者不是同一维度。EffCallBackNode 是真无槽；UIFrameWnd/UIScenePanel 的 deleting 在 rdata 中有槽，suspect 标的是其**对偶 complete 未被槽锚定**。

## §3 落地 5 条与 binary_size

只改 `methods` 元数据，不改 `known_members`/`binary_size`：

| 类 | deleting 新增 | complete 新增 | binary_size（前=后） |
|---|---|---|---|
| AStarPathFinder | `role=scalar_deleting_dtor`, `slot_verified=true` | `role=complete_dtor` | 24 |
| CCBRoleState | 同上 | 同上 | 20568 |
| CCBStage | 同上 | 同上 | 672040 |
| CCBStageCam | 同上 | 同上 | 6272 |
| CCBUICtrl | 同上 | 同上 | 116 |

`binary_size` 对照：AStar/CCBRoleState/CCBStageCam/CCBUICtrl 与 `HEAD` 值相同；CCBStage 与 `/tmp/ccb368_array.json` 的 672040 相同（0xA8 数组改动是 #368 的，不属于本卡）。

## §4 check 读数

```bash
python3 pipeline/cli.py check
# 0 new errors + 19 frozen(advisory), 492 warnings — PASS
```

两态对照（只回退本卡 5 个文件的 `role`/`slot_verified` 行，其余不动）：回退态 `0 new errors + 19 frozen(advisory), 492 warnings — PASS`；落地态同值 ⇒ 本卡元数据零影响。

## §5 复跑命令

```bash
cd /home/peng/workspace/PAL3Decomp
python3 - <<'PY'
import struct,json
p=open('original/PAL3.exe','rb').read()
def d(v): return struct.unpack_from('<I',p,v-0x400000)[0]
for t in (0x56A600,0x56B364,0x5705D0,0x56FD78,0x5704C8):
    print(hex(t),[hex(d(t+4*i)) for i in range(7)])
for n in ('AStarPathFinder','CCBRoleState','CCBStage','CCBStageCam','CCBUICtrl'):
    j=json.load(open(f'data/annotations/structs/{n}.json'))
    print(n,j['binary_size'],[(a,m.get('name'),m.get('role'),m.get('slot_verified')) for a,m in j['methods'].items() if 'dtor' in (m.get('flags') or [])])
PY
python3 pipeline/cli.py check | tail -3
```

## §6 缺口

- Actor 未落地：需要两套 vtable（`0x56A6D0`/`0x56AAC4`）的子对象归属与 `0x4083D0` ICF 源证据，补齐前不动，避免重名。
- suspect 3 的完整 L1 行号/字节对比属于 `match` 输出，本卡只读不跑 `match`；结论基于 `s4_baseline` 的 `match_L1` 状态与 rdata 直读。
- 未做 codegen 前后树哈希：本卡只改 role/slot_verified 元数据，不改生成输入类型/布局。
