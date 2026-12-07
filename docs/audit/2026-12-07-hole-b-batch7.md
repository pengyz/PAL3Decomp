# B 类洞第 7 批（181–210 名）：三桶判定 + 3 洞落地

> 按 lead seq2 的口径：首版只落 3 处，其余 4 处写“已判、不落”及原因。

## 0. 口径与命令

- 洞人口：`data/status/struct_holes_20261125.json`，831 洞 / 113,463B；排序 `(-bytes, cls, start)`，取 **181–210 名**，共 30 处 / 1,490B。
- 聚类同 #350 rev6：`asm/pal3/function_identity.json` **3,508 行**（全部函数，含 ctor/dtor），建 `[va,va+size)->ann_class`；逐行扫 `data/status/_disasm_cache.txt`，只计基址非 `esp`、正位移精确 `[reg+0xOFF]`、且访问 VA 落在该类区间的存取。
- 三桶：`real_padding` / `accessed_unidentified` / `type_error`。
- 命令：
  ```
  python3 tools/census_struct_holes.py
  python3 tools/measure_gap_decls.py
  python3 pipeline/cli.py check
  ```

## 1. 30 处逐条表

| # | 类 | 偏移 | 字节 | 类内访问数 | 判定 |
|---:|---|---:|---:|---:|---|
| 181 | `PropUI` | `0x2e4–0x320` | 60 | 0 | real_padding |
| 182 | `RoleSystem` | `0x5e0–0x61c` | 60 | 2 | accessed_unidentified |
| 183 | `ScreenEffectNode` | `0x64–0xa0` | 60 | 0 | real_padding |
| 184 | `ScreenEffectRingNode` | `0x68–0xa4` | 60 | 0 | real_padding |
| 185 | `ScriptSystem` | `0x2c–0x68` | 60 | 2 | accessed_unidentified |
| 186 | `UICamera` | `0x44–0x80` | 60 | 4 | accessed_unidentified |
| 187 | `CCBMagicWindow` | `0x80–0xb8` | 56 | 0 | real_padding |
| 188 | `CameraCtrl` | `0x278–0x2b0` | 56 | 0 | real_padding |
| 189 | `ScriptSystem` | `0xd4–0x10c` | 56 | 0 | real_padding |
| 190 | `gbActorDef` | `0x20–0x58` | 56 | 0 | real_padding |
| 191 | `ArcSceneMonster` | `0xb8–0xec` | 52 | 0 | real_padding |
| 192 | `PalScriptMgr` | `0xb44–0xb78` | 52 | 0 | real_padding |
| 193 | `CCBUI` | `0xa10–0xa40` | 48 | 1 | accessed_unidentified |
| 194 | `PropUI` | `0x1fc–0x22c` | 48 | 0 | real_padding |
| 195 | `ScriptSystem` | `0x244–0x274` | 48 | 16 | accessed_unidentified |
| 196 | `ScriptVM` | `0xac–0xdc` | 48 | 41 | accessed_unidentified |
| 197 | `UICamera` | `0xac–0xdc` | 48 | 1 | accessed_unidentified |
| 198 | `TextureLib` | `0x51–0x7f` | 46 | 0 | real_padding |
| 199 | `CCBTaskGroup` | `0xa18–0xa44` | 44 | 0 | real_padding |
| 200 | `PalScript` | `0x738–0x764` | 44 | 0 | real_padding |
| 201 | `PalScriptMgr` | `0x24c–0x278` | 44 | 5 | accessed_unidentified |
| 202 | `PropUI` | `0x2a4–0x2d0` | 44 | 0 | real_padding |
| 203 | `ScriptSystemData` | `0xc0c–0xc38` | 44 | 0 | real_padding |
| 204 | `ScriptSystemData` | `0xe68–0xe94` | 44 | 0 | real_padding |
| 205 | `TextureLib` | `0x104–0x130` | 44 | 0 | real_padding |
| 206 | `TextureLibDataBase` | `0x218–0x244` | 44 | 0 | real_padding |
| 207 | `UICamera` | `0xe4–0x110` | 44 | 0 | real_padding |
| 208 | `CG_UI` | `0x2164–0x218c` | 40 | 0 | real_padding |
| 209 | `JusticeBookUI` | `0xd24–0xd4c` | 40 | 0 | real_padding |
| 210 | `JusticeBookUI` | `0x1044–0x106c` | 40 | 0 | real_padding |

合计：**real_padding 23 / accessed_unidentified 7 / type_error 0**（访问数合计 71）。

## 2. 3 处落地 / 12 个成员

| 类 | 洞 | 字节 | 落地成员（偏移/类型/证据） |
|---|---|---:|---|
| `ScriptSystem` | `0x244–0x274` | 48 | `0x244 m_unk_0x244 char[38]` B；`0x26a m_nScriptBranchValue unsigned short[5]` B（`0x00489518/0x00489561/0x004895A0/0x004895DF/0x0048961E` 五条 `cmp WORD PTR [reg+0x26a..0x272],2`） |
| `UICamera` | `0x44–0x80` | 60 | `0x44 m_unk_0x44 char[57]` B；`0x7d m_bUICameraFlagA unsigned char` B（`0x00420D18 8a 46 7d`，`0x00420E78` 同）；`0x7e m_bUICameraFlagB unsigned char` B（`0x00420D30 8a 46 7e`，`0x00420E88` 同）；`0x7f m_unk_0x7f char[1]` B |
| `ScriptVM` | `0xac–0xdc` | 48 | `0xac m_unk_0xac char[2]`；`0xae m_unk_0xae unsigned char` B（`0x00424C2C 8a 86 ae 00 00 00`，`0x00425096 88 86 ae 00 00 00` 写）；`0xaf m_unk_0xaf unsigned char` B（`0x00424FFB 8a 86 af 00 00 00`）；`0xb0 m_unk_0xb0 char[36]`；`0xd4 m_nVmScratchD4 unsigned int` B（`0x00424D61 8b 86 d4 00 00 00`，`0x00424E01/0x00424EEA` 重复）；`0xd8 m_nVmScratchD8 unsigned int` B（`0x00424D6A 8b 8e d8 00 00 00`，`0x00424E0A/0x00424EF3` 重复） |


- `binary_size` 未变：ScriptSystem 8,704、UICamera 636、ScriptVM 888（与 HEAD 相同）。
- 既有 offset 未变；只新增上述 12 个成员。

## 3. 其余 4 处：已判、不落

| 类 | 洞 | 访问数 | 不落原因 |
|---|---|---:|---|
| `RoleSystem` | `0x5e0` | 2 | `tools/run_apply_export_idalib.py` 在 RoleSystem +0xC00 `m_teamSlotsB` 报 `_resolve_type_object failed`（`/tmp/b544_apply3.log:227`），整类导入中止；属写域外缺陷。 |
| `ScriptSystem` | `0x2c` | 2 | 仅 `+0x38` 有 `mov/lea`，`0x2c–0x38`、`0x3c–0x68` 无独立访问；按 lead“首版只 3 处”优先选 0x244 洞，本洞进下一批。 |
| `UICamera` | `0xac` | 1 | 只有 `+0xc6` 一条 byte 读（`0x00420D43`），`0xac–0xc6` 无读点、类型不可证；留待下一批。 |
| `PalScriptMgr` | `0x24c` | 5 | 只有 `+0x274` 有 5 条 dword 读写，`0x24c–0x274` 无访问；留待下一批。 |

## 4. gap-only 前后

```
# 开工
_gap_  : 840826 B / 1181 条
_tail_ : 1178705 B / 228 条
合计   : 2019531 B / 1409 条（413 个文件）

# 3 洞落地后（apply→export→codegen）
_gap_  : 840670 B / 1180 条
_tail_ : 1178657 B / 228 条
合计   : 2019327 B / 1408 条（413 个文件）
```

差值：`_gap_` **−156B / −1 条**，与本卡 3 洞声明字节 `48+60+48=156` 一致；另两条洞在生成头里由相邻 `_gap_` 合并表示，所以条数只 −1，字节账闭合。

## 5. check 尾部原文

当前 check 尾部（22:37 复跑）：

```
0 new errors + 17 frozen (advisory), 47 warnings — PASS
```

那 8 条 N30 全局重叠错误来自尚未提交的 N30 规则（#549）与 globals.json 的存量重叠（HEAD 版即存在同 8 对实体），与本卡 3 个 struct 无关；N30 已临时默认关闭，故本卡基线为 PASS。存量重叠由 globals 卡处理。

## 6. diff 范围

- 本卡写入：`ScriptSystem.json`、`UICamera.json`、`ScriptVM.json` + 本 doc。
- `asm/pal3/ida_structs.json` 为量尺临时 apply→export 更新，量完已用 `/tmp/b544_ida_structs_before.json` 还原，`git status` 无 asm 改动；未改 `pipeline/**`、未写 `s4_baseline.json`。
- `PalScriptMgr.json` 已还原为 HEAD（3 洞口径不再落它）。

## 7. 复跑

```
python3 tools/measure_gap_decls.py
python3 pipeline/cli.py check
```

注：成员落地需 `tools/run_apply_export_idalib.py`→`pipeline/cli.py codegen all` 才进入生成头；量完把 `asm/pal3/ida_structs.json` 还原。
