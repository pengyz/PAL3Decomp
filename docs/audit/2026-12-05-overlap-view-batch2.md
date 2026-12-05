# OVERLAP-VIEW 第二批：79 条分类 + 2 条落地

日期：2026-12-05；任务 #472；写域 `data/annotations/structs/`。

## 0. 口径与命令

```
python3 pipeline/cli.py check 2>&1 | grep -c 'OVERLAP-VIEW'
python3 tools/run_apply_export_idalib.py
python3 pipeline/cli.py codegen all --skip-probe
python3 probe_compile.py all
```

- 分类输入 `data/status/overlap_view_landing.json`（79 条 not_in_batch）
- 分类输出 `data/status/overlap_view_batch2.json`
- 结果：OVERLAP-VIEW **87→45**；check `0 new errors + 17 frozen(advisory), 67 warnings — PASS`（2026-12-05T21:53）。

## 1. 79 条四分类

| 分类 | 条数 | 含义 |
|---|---:|---|
| embedded_subobject | 66 | CPK/Actor 子对象区间内，注解侧补成员会 C10 或编译红 |
| overlap_existing | 11 | 落在既有成员/union 内（RoleSystem m_configData/m_partyUI3 4、PalScript 5、ScriptSystemData 2） |
| free_landed | 2 | ScriptSystemData 0xe94/0xfa0，已补视图成员 |
| insufficient | 0 | — |
| 合计 | 79 | |

每类代表：

- embedded_subobject：`g_PlayerAttBuffer / g_ScreenMode / +0x66328`，相邻成员 `m_Cpk`（CPK）；`g_ABParsedLights / g_RoleSystemCombat / +0x380`，相邻 `m_partyActor`（Actor；外层补成员实测 C10）。
- overlap_existing：`dword_C10A70 / g_palScript / +0x108`，相邻 `m_WaitObjList`（PtrArray）；`g_nSceneScriptCount / g_ScriptSystemData / +0x1014`，相邻 `m_CmdObjArray0`。
- free_landed：`g_iniReadBuf / g_ScriptSystemData / +0xe94`、`g_ScriptMgrStringBuffer / g_ScriptSystemData / +0xfa0`。

**剩余 77 条需检查器先区分「基类子对象区间内的别名」与「真重叠」，属判据卡，不是注解卡。**

## 2. 2 条落地与前后对比

`ScriptSystemData.json`：
- `0xe94 m_iniReadBufHead unsigned char[96]`：前邻 `m_fScriptTileSize2@0xe64`（ends0xe68）、后邻 `m_nCmdParamCount@0xef4`，96B 恰填满。
- `0xfa0 m_scriptMgrStringBufferHead unsigned char[4]`：前邻 `m_pCurrentBlock@0xf98`（ends0xfa0）、后邻 `m_nScriptState@0xfa4`，4B 恰填满；定长 char[4] 而非 unsigned int，因生成代码按 `[0]` 索引（int 会 C2109/C2106）。

生成行前后（同一函数 `PalScript::AddCamObj`）：

```
before: g_ScriptMgrStringBuffer[0] = ...
after : g_ScriptSystemData.m_scriptMgrStringBufferHead[0] = ...
```

Config::ReadSectionAsInt：

```
before: GetPrivateProfileStringA(..., g_iniReadBuf, 0xFF, ...)
after : GetPrivateProfileStringA(..., g_ScriptSystemData.m_iniReadBufHead, 0xFF, ...)
```

binary_size：`4128`（落地前 `/tmp/ssd472_before.json` 与落地后同值），known_members 109→111（仅新增2条视图，其余字段未动）。

读数：probe census `2026-12-05T21:57:19` = 229 / ok193 / fail_own36 / imported0，sum(errors)=167。

## 3. 87→45 的归因边界

- 本卡直接落地2条（0xe94/0xfa0），在 check 中只清2条。
- 其余40条下降来自同窗口 `apply→export` 把既有注解（RoleSystem union 变体、Actor 子对象成员等）同步进 `ida_structs.data_members` 后，`build_overlap_table` 可命中；不计入本卡“2条收益”。
- 未改检查器、未跑 match、未改 globals。

## 4. 复跑

```
python3 -c "import json;d=json.load(open('data/status/overlap_view_batch2.json'));print(d['counts'])"
python3 pipeline/cli.py check 2>&1 | grep -c 'OVERLAP-VIEW'
```
