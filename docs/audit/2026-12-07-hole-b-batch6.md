# B 类洞第 6 批（151–180 名）：有证访问优先 + 区间潜力评估

## 0. 口径

- identity 全函数含 ctor/dtor：`asm/pal3/function_identity.json` **3508 行**；`_disasm_cache.txt` 精确 `[reg+disp]`、reg≠esp、disp∈[start,end)、访问 VA 落在该类区间。
- 排序：`data/status/struct_holes_20261125.json`（2026-12-06T17:40:50，831 洞/113,463B）按 `(-bytes, cls, start)`，取 **151–180**，共30处/2,012B。
- 三桶：real_padding / accessed_unidentified / type_error。

## 1. 30 处逐条

| # | 类 | 偏移 | 字节 | 类内访问数 | 判定 |
|---:|---|---:|---:|---:|---|
| 1 | `PalScriptMgr` | 0x1b18–0x1b64 | 76 | 0 | real_padding |
| 2 | `PropUI` | 0x440–0x48c | 76 | 0 | real_padding |
| 3 | `ScriptSystem` | 0x570–0x5bc | 76 | 0 | real_padding |
| 4 | `tagRoleSystemData` | 0x68–0xb4 | 76 | 0 | real_padding |
| 5 | `ArraySlots` | 0x0–0x48 | 72 | 3 | accessed_unidentified |
| 6 | `UIHeadDialog` | 0x0–0x48 | 72 | 0 | real_padding |
| 7 | `tagCombatTimerState` | 0xc–0x54 | 72 | 0 | real_padding |
| 8 | `tagRoleActionState` | 0x198–0x1e0 | 72 | 0 | real_padding |
| 9 | `CCBAI` | 0xd6c–0xdb0 | 68 | 0 | real_padding |
| 10 | `CCBAI` | 0xe0c–0xe50 | 68 | 0 | real_padding |
| 11 | `CCBControlWindow` | 0x80–0xc4 | 68 | 0 | real_padding |
| 12 | `CUtil` | 0x11c–0x160 | 68 | 0 | real_padding |
| 13 | `GeomNode` | 0x18–0x5c | 68 | 11 | accessed_unidentified |
| 14 | `UIRoleSelect` | 0x0–0x44 | 68 | 8 | accessed_unidentified |
| 15 | `UIScenePanel` | 0x74–0xb8 | 68 | 13 | accessed_unidentified |
| 16 | `ArcSceneMonster` | 0xf0–0x130 | 64 | 0 | real_padding |
| 17 | `CCBRoleState` | 0x4d78–0x4db8 | 64 | 0 | real_padding |
| 18 | `LineupUI` | 0x26764–0x267a4 | 64 | 1 | accessed_unidentified |
| 19 | `NPC` | 0xe4–0x124 | 64 | 0 | real_padding |
| 20 | `NPC` | 0x270–0x2b0 | 64 | 0 | real_padding |
| 21 | `NPC` | 0x308–0x348 | 64 | 0 | real_padding |
| 22 | `ScriptVM` | 0x60–0xa0 | 64 | 14 | accessed_unidentified |
| 23 | `UIGameFrm` | 0x9c–0xdc | 64 | 0 | real_padding |
| 24 | `UIScenePanel` | 0x2b70–0x2bb0 | 64 | 0 | real_padding |
| 25 | `UIScenePanel` | 0x2c30–0x2c70 | 64 | 0 | real_padding |
| 26 | `tagRoleActionState` | 0x244–0x284 | 64 | 0 | real_padding |
| 27 | `CCBItemWindow` | 0x80–0xbc | 60 | 0 | real_padding |
| 28 | `CameraCtrl` | 0x4b4–0x4f0 | 60 | 4 | accessed_unidentified |
| 29 | `PAL3` | 0x160–0x19c | 60 | 0 | real_padding |
| 30 | `PalScriptMgr` | 0x380–0x3bc | 60 | 0 | real_padding |

合计：accessed_unidentified **7** / real_padding **23** / type_error **0**（有证访问 7<8）。

## 2. 有访问的 7 处

| 类@洞 | 代表访问 | 函数 VA | 判断 |
|---|---|---:|---|
| `ArraySlots` 0x0 | `mov    DWORD PTR [esi+0x44],0x56a9c0` | `0x44a790` | 区间内访问；ArraySlots 的洞为基类/vtable/子对象或未知字段，无可证边界 |
| `GeomNode` 0x18 | `call   DWORD PTR [edx+0x28]` | `0x4d09c3` | 区间内访问；GeomNode 的洞为基类/vtable/子对象或未知字段，无可证边界 |
| `UIRoleSelect` 0x0 | `call   DWORD PTR [edx]` | `0x4a155e` | 区间内访问；UIRoleSelect 的洞为基类/vtable/子对象或未知字段，无可证边界 |
| `UIScenePanel` 0x74 | `lea    ecx,[esi+0x74]` | `0x43adf1` | 区间内访问；UIScenePanel 的洞为基类/vtable/子对象或未知字段，无可证边界 |
| `LineupUI` 0x26764 | `lea    ecx,[edi+0x26764]` | `0x482529` | 区间内访问；LineupUI 的洞为基类/vtable/子对象或未知字段，无可证边界 |
| `ScriptVM` 0x60 | `fsub   DWORD PTR [edi+0x80]` | `0x424e38` | 区间内访问；ScriptVM 的洞为基类/vtable/子对象或未知字段，无可证边界 |
| `CameraCtrl` 0x4b4 | `cmp    DWORD PTR [esi+0x4cc],0x2c` | `0x4874c4` | 区间内访问；CameraCtrl 的洞为基类/vtable/子对象或未知字段，无可证边界 |

## 3. 落地

- 落地 **0**：7 处中 ArraySlots/UIRoleSelect 是 vtable 槽调用（`call [edx]`、vtable 写入），GeomNode 是基类虚调用 `call [edx+0x18/0x28]`，UIScenePanel/LineupUI 是 `lea` 取子对象地址后构造，ScriptVM/CameraCtrl 虽有标量读写但没有字段边界与语义证据。加成员只能靠猜。
- 因此「≥3 条落地」不可达，不造占位名。

## 4. rank 区间潜力评估

| 指标 | 151–180 | 评价 |
|---|---:|---|
| 洞数/字节 | 30 / 2,012B | 以 60–76B 小洞为主 |
| 有类内访问 | 7/30 | 低 |
| 可直接落成员 | 0/30 | 低 |

- 本区间潜力：**低**。真正可落的是“有标量读写且洞内存在字段边界”的洞；本批一个都没有。
- 下一批建议：不要继续按字节排名取 64B 小洞；改为按「有证访问数」排序，并先过滤 vtable/基类子对象/`lea` 构造形，再取 30 处。

## 5. check / census

```text
$ python3 pipeline/cli.py check | tail -1
0 new errors + 17 frozen(advisory), 45 warnings — PASS
census 2026-12-06T15:54:06: 229/197/32/0 sum106
```

## 6. 复跑

```bash
python3 tools/census_struct_holes.py --out data/status/struct_holes_20261125.json
python3 pipeline/cli.py check
```

## 7. 边界

未改注解、`pipeline/**`、未 waive。
