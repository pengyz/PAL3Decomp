# B 类洞第 5 批（91–120 名）：四桶判定与落地

- 洞排序源：`tools/census_struct_holes.py` 输出的 `data/status/struct_holes_20261125.json`（09:18 本轮普查），按洞字节降序取第 91–120 名。
- 访问计数：`asm/pal3/function_identity.json` 的类函数区间 + `data/status/_disasm_cache.txt`，只数 `[reg+disp]`、reg≠esp/ebp、disp 落在洞内；命中数≠本类 this，仅作候选。
- 四桶：`landed`（本卡落地）、`real_padding`（0 命中）、`type_error`（有命中但类型/归属未证，不落）、`non_member`（命中来自非本类对象）。
- 本卡落地 8 个成员（30 名内 6 + 相邻名次 2），全部 B 级；`binary_size`/既有 offset 未变。

## 1. 30 处逐条

| # | 类 | 洞起-止 | 字节 | identity访问数 | 首条访问原文 | 判定 |
|---|---|---|---|---|---|---|
| 91 | PlayerAtts | 0x0-0xc0 | 192 | 0 | — | real_padding |
| 92 | SwordUI | 0xa8-0x168 | 192 | 0 | — | real_padding |
| 93 | PalScriptMgr | 0x13b4-0x146c | 184 | 0 | — | real_padding |
| 94 | UICamera | 0x114-0x1cc | 184 | 0 | — | real_padding |
| 95 | CScreenMode | 0xe6c-0xf1c | 176 | 0 | — | real_padding |
| 96 | ScriptSystem | 0x110-0x1c0 | 176 | 0 | — | real_padding |
| 97 | ScriptSystem | 0x1c4-0x274 | 176 | 13 | `0x48910e mov    al,BYTE PTR [edx+0x241]` | landed |
| 98 | ScriptSystem | 0x440-0x4f0 | 176 | 0 | — | real_padding |
| 99 | CameraCtrl | 0x2c0-0x36d | 173 | 0 | — | real_padding |
| 100 | ScriptSystem | 0x390-0x43c | 172 | 0 | — | real_padding |
| 101 | PalScriptMgr | 0x1b68-0x1c10 | 168 | 0 | — | real_padding |
| 102 | CCBRoleState | 0x4cd4-0x4d74 | 160 | 0 | — | real_padding |
| 103 | PalScriptMgr | 0x52c-0x5cc | 160 | 3 | `0x42ef33 mov    DWORD PTR [ebx+0x5c8],edx` | landed |
| 104 | ArcSceneMonster | 0x8-0xa4 | 156 | 88 | `0x441e49 lea    ebx,[edi+0x10]` | landed |
| 105 | CG_UI | 0x2190-0x222c | 156 | 0 | — | real_padding |
| 106 | NPC | 0x17c-0x218 | 156 | 0 | — | real_padding |
| 107 | PalScriptMgr | 0x280-0x318 | 152 | 0 | — | real_padding |
| 108 | CCBRoleState | 0x4dc9-0x4e60 | 151 | 4 | `0x46d8a4 mov    BYTE PTR [esi+0x4dc9],al` | landed |
| 109 | PalScriptMgr | 0x156c-0x1600 | 148 | 0 | — | real_padding |
| 110 | PalScriptDialogOverlay | 0x0-0x8c | 140 | 0 | — | real_padding |
| 111 | PalScriptMgr | 0xb7c-0xc08 | 140 | 0 | — | real_padding |
| 112 | tagRoleActionState | 0x2e0-0x36c | 140 | 0 | — | real_padding |
| 113 | tagScriptPtrQuad | 0x0-0x8c | 140 | 0 | — | real_padding |
| 114 | Camera | 0x198-0x220 | 136 | 44 | `0x41bed5 mov    DWORD PTR [esi+0x1a4],edi` | landed |
| 115 | UIItem | 0x60-0xe8 | 136 | 0 | — | real_padding |
| 116 | UIScene | 0xd4-0x158 | 132 | 299 | `0x4220a6 mov    eax,DWORD PTR [ebx+0xdc]` | landed |
| 117 | IMAGE_OPTIONAL_HEADER32 | 0x78-0xf8 | 128 | 0 | — | real_padding |
| 118 | RoleStatePanel | 0x25af8-0x25b78 | 128 | 0 | — | real_padding |
| 119 | UIScenePanel | 0xd8-0x158 | 128 | 0 | — | real_padding |
| 120 | UICamera | 0x1f8-0x274 | 124 | 0 | — | real_padding |
- 判定汇总：landed 6、real_padding 24、type_error 0、non_member 0（30 名内）。另落地 2 个相邻名次：UIRoleSelect 0x44、CCBItemWindow 0x74，合计 8。
- 零命中 24 处按卡面规则不落（无访问证据）；PE 头 `IMAGE_OPTIONAL_HEADER32` 不是游戏类，只作为排序噪声保留，不落。

## 2. 落地成员与证据

| 类 | 偏移 | 成员/类型 | 代表访问（≥3 或说明） | 等级 |
|---|---|---|---|---|
| ScriptSystem | 0x241 | `m_bScriptStateFlag` unsigned char | `0x48910E mov al,[edx+0x241]`；同洞还有 0x1C4..0x274 的 13 处 | B |
| PalScriptMgr | 0x5C8 | `m_nScriptCacheValue` int | `0x42EF33 mov [ebx+0x5c8],edx`；0x52C..0x5CC 共 3 处 | B |
| ArcSceneMonster | 0x8 | `m_aMonsterState` unsigned char[156] | `0x441E49 lea ebx,[edi+0x10]` 等 0x8..0xA4 共 88 处；记录区级 | B |
| CCBRoleState | 0x4DC9 | `m_bCombatResultFlag` unsigned char | `0x46D8A4 mov [esi+0x4dc9],al`；同洞 4 处 | B |
| Camera | 0x1A4 | `m_nCameraStateValue` int | `0x41BED5 mov [esi+0x1a4],edi`；同洞 44 处 | B |
| UIScene | 0xDC | `m_nSceneStateValue` int | `0x4220A6 mov eax,[ebx+0xdc]`；同洞 299 处 | B |
| UIRoleSelect | 0x44 | `m_nSelectState` int | `0x4A15FA mov [esi+0x44],1`；SetByte | B |
| CCBItemWindow | 0x74 | `m_aResetState` int[3] | `0x51B1F8/0x51B1FB/0x51B1FE` 连写 0x74/78/7C | B |

- 字段级语义多数只到“状态/记录区”级，`source` 已写明“字段级用途未证”，未使用 `m_unk_*`/地址后缀占位。
- `binary_size`（ScriptSystem 8704、PalScriptMgr 9516、ArcSceneMonster 352、CCBRoleState 20568、Camera 544、UIScene 344、UIRoleSelect 1488、CCBItemWindow 188）与改动前一致；既有 offset 零变化。

## 3. 洞字节对账

- 生成头 `measure_gap_decls.py`：改动前 `_gap_ 845993 B / 1191 条`；改动后 `_gap_ 845847 B / 1194 条`，**−146 B / +3 条**。
- 8 个成员合计声明字节 `4+4+156+1+4+4+4+12=189 B`；净减 146 B，差 43 B 来自插入点把大洞切成前后两段后，尾部保留的 padding 不同（条数 +3 即新增切分）。
- 结论：洞字节确实下降（−146 B），条数不是单调下降而是切分后 +3，按“字节优先、条数解释切分”对账。

## 4. 门禁

- `probe_census` `2026-12-06T09:32:43`：229/196/33/0，sum **108**（≤114，未增）。
- `check` 收盘 `0 new errors + 17 frozen(advisory), 44 warnings — PASS`。
- ok→fail=0：落地前后 ok 单元集合一致（196 ok，sum 108→108）。
- 只改 8 个 structs JSON（8 insertions），未改 pipeline/tests/globals。

## 5. 复跑

```
python3 tools/census_struct_holes.py
python3 - <<'PY'
# 30 名排序 + 访问计数见 §1；本轮脚本 /tmp/b507b.py（同命令见会话记录）
PY
python3 tools/run_apply_export_idalib.py
python3 pipeline/cli.py codegen all --skip-probe
python3 pipeline/probe_compile.py all
python3 tools/measure_gap_decls.py
```
