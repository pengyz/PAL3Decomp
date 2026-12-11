# `.rdata` 伪名定谳（84 条任务人口 + 全量对账）

## §0 结论

- 生成时刻 `2026-12-11T01:58:04`；`pal3/src/globals.cpp` mtime `2026-12-11T01:15:44`，当前 1,796 个 IDA 形定义，`.rdata` 共 `313` 条。
- 任务人口 84 = `forced_globals_frozen.json` 的 `.rdata` **62 条**（flt37+dword25，全无注解）+ `pseudo_globals_evidence` 中**已注解 `.rdata` 22 条**。
- 84 条分类：**vtable 0 / const_table 14 / table_base_ref 12 / string_blob 6 / misc_const 52**。
- 全量 `.rdata` 313 条：vtable 67 / const_table 14 / table_base_ref 12 / string_blob 146 / misc_const 74。
- **A-3 硬口径：`.rdata` 条目一律禁止补成可写变量**。vtable 改 const；常量表并入父表（不写 stride/limit）；字符串并进字符串；单标量改 const；无法定的降 unverifiable。

## §1 人口与对账

**一句话：`313 = 84 + 67 stru_* vtable 表起点 + 162 其他 .rdata`；`84 = 62 forced + 22 annotated`。**
```text
$ python3 - <<PY ...  # /tmp/classify_665.py
rows=84 (forced .rdata=62, annotated .rdata=22)  all_rdata=313
84: {'table_base_ref': 12, 'string_blob': 6, 'const_table': 14, 'misc_const': 52}
313: {'table_base_ref': 12, 'string_blob': 146, 'const_table': 14, 'misc_const': 74, 'vtable': 67}
```
| 口径 | 总数 | vtable | const_table | table_base_ref | string_blob | misc_const |
|---|---:|---:|---:|---:|---:|---:|
| 任务 84（62 forced +22 annotated） | 84 | 0 | 14 | 12 | 6 | 52 |
| 全量 .rdata 313 | 313 | 67 | 14 | 12 | 146 | 74 |

> 62 条 forced 中 12 条是常量表/字面量池，按 lead 口径 `kind=table_base_ref`，`table_note` 只取 `stride_unproven`/`ptr_table_annotated`，不写 stride/limit；22 条已注解项若类型是可写 `int/float` 则标 `should_const`+`globals.json` 键路径，本卡不改。22 条已注解项中 4 条类型为 `unsigned int`，已在 JSON 标 `should_const=true` + `globals_key_path`：`off_56D5A0`/`off_56D5C4`/`off_57042C`/`off_570440`；其余为 `ptr_table`/`pending`/`game_state` 指针/状态。

## §2 判据

- `vtable`：VA 精确等于 `asm/pal3/ida_structs.json` 的 `vtables[].addr`；给 owner 类与槽号。
- `const_table`：VA 处连续同型元素；给元素数、stride、至少 2 条访问原文。
- `table_base_ref`：只表示被当表/数组基址访问；不证 stride/limit。
- `string_blob`：VA 处直接是 ASCII/GBK 串，或指向串的指针数组；给解码原文与条数。
- `misc_const`：单标量；给 4 字节 hex、int/float/指针值和引用 `file:line`。

## §3 卷宗

### 3.1 vtable（5 条；全量 67，任务 84 内 0）

- `off_56A66C` @ `0x0056A66C` → owner=WeatherEffectNode 类 # slot0..20；table=0x0056A66C 槽数=21 首槽=['0x00404d40', '0x005420a2', '0x0054209c', '0x00542096']；改 const。
- `stru_56A6B4` @ `0x0056A6B4` → owner=WeatherEffectNode 类 # slot0..2；table=0x0056A6B4 槽数=3 首槽=['0x00405560', '0x005420c6', '0x005420c0']；改 const。
- `stru_56AB34` @ `0x0056AB34` → owner=gbLightObj 类 # slot0..2；table=0x0056AB34 槽数=3 首槽=['0x00423860', '0x0042bee0', '0x004af760']；改 const。
- `stru_56AB9C` @ `0x0056AB9C` → owner=PtrArray 类 # slot0..0；table=0x0056AB9C 槽数=1 首槽=['0x00432960']；改 const。
- `off_56ABB8` @ `0x0056ABB8` → owner=PalScriptMgr 类 # 0 槽；table=0x0056ABB8 槽数=0 首槽=[]；改 const。

### 3.2 const_table（5 条；任务 84 内 14）

- `off_56B22C` @ `0x0056B22C` → count=7 stride=4 range=0x43de40..0x454590 `sub_454590_00454590.json:43` `while ( (int)v7 < (int)&off_56B22C );`；`sub_454590_00454590.json:75` `if ( (int)v12 >= (int)&off_56B22C )`；并入父表。
- `off_56B504` @ `0x0056B504` → count=15 stride=4 range=0xa00144..0xa00158 `SaleUI_InitCombatUIint_0045b990.json:603` `(&off_56B504)[this->m_unk_0x150_view.dword[5]],`；`SaleUI_sub_46B4B0_0046b4b0.json:820` `else if ( (const char *)a3 == (&off_56B504)[v65] )`；并入父表。
- `off_56B518` @ `0x0056B518` → count=10 stride=4 range=0xa00149..0xa00158 `SaleUI_InitCombatUIint_0045b990.json:539` `(&off_56B518)[this->m_unk_0x150_view.dword[5]],`；`SaleUI_sub_46B4B0_0046b4b0.json:824` `else if ( (const char *)a3 == (&off_56B518)[v65] )`；并入父表。
- `off_56B97C` @ `0x0056B97C` → count=52 stride=4 range=0x43de40..0xa00651 `StateUI_CreatePreviewSceneRoleStatePanel_00483650.json:196` `(&off_56B97C)[v25],`；`StateUI_OnMessageint_uint_int_00485df0.json:173` `v29 = &off_56B97C;`；并入父表。
- `off_56B990` @ `0x0056B990` → count=47 stride=4 range=0x43de40..0xa00651 `StateUI_OnMessageint_uint_int_00485df0.json:93` `if ( (const char *)a3 == (&(&off_56B990)[6 * v9])[v10] )`；`StateUI_OnMessageint_uint_int_00485df0.json:178` `if ( (int)v29 >= (int)&off_56B990 )`；并入父表。

### 3.2b table_base_ref（5 条；任务 84 内 12；只证“表基址访问”）

- `dword_56A898` @ `0x0056A898` → table_note=stride_unproven `RoleSystem_LoadWeaponModelchar_0041b420.json:44` `v6 = dword_56A898[v2] - 1;`；`RoleSystem_LoadWeaponModelchar_0041b420.json:45` `if ( dword_56A898[v2] == 1 )`；并入父表。
- `dword_56B4DC` @ `0x0056B4DC` → table_note=stride_unproven `SaleUI_InitCombatUIint_0045b990.json:476` `dword_56B4DC[this->m_unk_0x150_view.dword[5]],`；`SaleUI_sub_46B4B0_0046b4b0.json:812` `if ( a3 == dword_56B4DC[v65] )`；并入父表。
- `dword_56B4F0` @ `0x0056B4F0` → table_note=stride_unproven `SaleUI_InitCombatUIint_0045b990.json:571` `dword_56B4F0[this->m_unk_0x150_view.dword[5]],`；`SaleUI_sub_46B4B0_0046b4b0.json:816` `else if ( a3 == dword_56B4F0[v65] )`；并入父表。
- `dword_56B540` @ `0x0056B540` → table_note=stride_unproven `SaleUI_InitCombatUIint_0045b990.json:507` `dword_56B540[this->m_unk_0x150_view.dword[5]],`；`SaleUI_sub_46B4B0_0046b4b0.json:834` `if ( a3 != dword_56B540[v65] )`；并入父表。
- `dword_56B554` @ `0x0056B554` → table_note=stride_unproven `SaleUI_InitCombatUIint_0045b990.json:492` `dword_56B554[this->m_unk_0x150_view.dword[5]],`；`SaleUI_sub_46B4B0_0046b4b0.json:980` `if ( a3 == dword_56B554[v73]`；并入父表。

### 3.3 string_blob（6 条任务内全列；全量 146）

- `off_56ABA4` @ `0x0056ABA4` → count=5 entries=['Jingtian', 'Xuejian', 'Longkui', 'Zixuan', 'Changqing']；`PalScript_Op_CameraSetvoid_00437550.json:26` `(char *)(&off_56ABA4)[*((_DWORD *)String + 1)]);`；并进字符串。
- `off_56B24C` @ `0x0056B24C` → count=10 entries=['UI\\GameMainUI\\System\\jt.tga', 'UI\\GameMainUI\\System\\xj.tga', 'UI\\GameMainUI\\System\\lk.tga', 'UI\\GameMainUI\\System\\zx.tga', 'UI\\GameMainUI\\System\\cq.tga']；`TaskBookUI_SaveDatavoid_00455f20.json:65` `UIPushButton::CreateFromTemplate((UIPushButton *)v12, (&off_56B24C)[v11], v13);`；并进字符串。
- `off_56D5A0` @ `0x0056D5A0` → count=9 entries=['UI\\GameMainUI\\Equip\\Equip_Ctrl', 'UI\\GameMainUI\\Equip\\Equip_Ctrl2.tga', 'UI\\GameMainUI\\Equip\\Weapon_Ctrl', 'UI\\GameMainUI\\Equip\\Weapon_Ctrl2.tga', 'UI\\GameMainUI\\Communal\\jt_name.tga']；`CreateSceneEntities_00496190.json:177` `while ( (int)v13 < (int)&off_56D5A0 );`；并进字符串。
- `off_57042C` @ `0x0057042C` → count=31 entries=['ui\\combat\\state\\Jingtian.tga', 'ui\\combat\\state\\Xuejian.tga', 'ui\\combat\\state\\Longkui.tga', 'ui\\combat\\state\\Zixuan.tga', 'ui\\combat\\state\\Changqing.tga']；`CCBUI_SetupAIWindowvoid_00516a30.json:127` `UIPushButton::CreateFromTemplate(*v8, *(void **)((char *)&off_57042C + v7 * 4), `；并进字符串。
- `off_570440` @ `0x00570440` → count=26 entries=['ui\\combat\\state\\JingtianName.tga', 'ui\\combat\\state\\XuejianName.tga', 'ui\\combat\\state\\LongkuiName.tga', 'ui\\combat\\state\\ZixuanName.tga', 'ui\\combat\\state\\ChangqingName.tga']；`CCBUI_SetupAIWindowvoid_00516a30.json:137` `UIPushButton::CreateFromTemplate((UIPushButton *)*v6, *(void **)((char *)&off_57`；并进字符串。
- `off_570904` @ `0x00570904` → count=50 entries=['c01', 'c02', 'c03', 'c15', 'c04']；`Actor_CompareActionNameint_int_00536c50.json:3` `if ( !strcmp((&off_570904)[actionIdx], (const char *)this->m_dwMatMsg) )`；并进字符串。

### 3.4 misc_const（5 条；任务 84 内 52）

- `dword_56B294` @ `0x0056B294` → hex=b2000000 int=178 float=2.4943112664981744e-43 ptr=None；`sub_456C20_00456c20.json:48` `dword_56B294[i],`；改 const。
- `dword_56B3C8` @ `0x0056B3C8` → hex=18010000 int=280 float=3.923635700109488e-43 ptr=None；`SaleUI_InitCombatUIint_0045b990.json:455` `dword_56B3C8[v36],`；改 const。
- `dword_56B608` @ `0x0056B608` → hex=18010000 int=280 float=3.923635700109488e-43 ptr=None；`PropUI_InitPlayerListint_0046df40.json:344` `dword_56B608[this->i],`；改 const。
- `off_56D5C4` @ `0x0056D5C4` → hex=0903a000 int=10486537 float=1.4694768194185374e-38 ptr=0xa00309；`CreateSceneEntities_00496190.json:157` `v58 = &off_56D5C4;`；改 const。
- `dword_56D5F0` @ `0x0056D5F0` → hex=00ab0cab int=2869734144 float=-4.997530167472064e-13 ptr=None；`MainPropUI_HandleKeyInputvoid_004970b0.json:20` `return (*(int (__thiscall **)(MainPropUI *, int, int, _DWORD))(v4 + 24))(this, 1`；`MainPropUI_HandleKeyInputvoid_004970b0.json:27` `return (*(int (__thiscall **)(MainPropUI *, int, int, _DWORD))(v6 + 24))(this, 1`；改 const。

## §4 任务 84 条逐条清单

| # | name | VA | kind | owner_or_parent | evidence | action |
|---:|---|---|---|---|---|---|
| 1 | `dword_56A898` | `0x0056A898` | table_base_ref | 父表基址 0x0056A898 | table_note=stride_unproven `RoleSystem_LoadWeaponModelchar_0041b420.json:44` `v6 = dword_56A898[v2] - 1;`；`RoleSystem_LoadWeaponModelchar_0041b420.json:45` `if ( dword_56A898[v2] == 1 )` | 并入父表 |
| 2 | `off_56ABA4` | `0x0056ABA4` | string_blob | 串指针表@ 0x0056ABA4 | count=5 entries=['Jingtian', 'Xuejian', 'Longkui', 'Zixuan', 'Changqing']；`PalScript_Op_CameraSetvoid_00437550.json:26` `(char *)(&off_56ABA4)[*((_DWORD *)String + 1)]);` | 并进字符串 |
| 3 | `off_56B22C` | `0x0056B22C` | const_table | 父表基址 0x0056B22C | count=7 stride=4 range=0x43de40..0x454590 `sub_454590_00454590.json:43` `while ( (int)v7 < (int)&off_56B22C );`；`sub_454590_00454590.json:75` `if ( (int)v12 >= (int)&off_56B22C )` | 并入父表 |
| 4 | `off_56B24C` | `0x0056B24C` | string_blob | 串指针表@ 0x0056B24C | count=10 entries=['UI\\GameMainUI\\System\\jt.tga', 'UI\\GameMainUI\\System\\xj.tga', 'UI\\GameMainUI\\System\\lk.tga', 'UI\\GameMainUI\\System\\zx.tga', 'UI\\GameMainUI\\System\\cq.tga']；`TaskBookUI_SaveDatavoid_00455f20.json:65` `UIPushButton::CreateFromTemplate((UIPushButton *)v12, (&off_56B24C)[v11], v13);` | 并进字符串 |
| 5 | `dword_56B294` | `0x0056B294` | misc_const | 标量常量 | hex=b2000000 int=178 float=2.4943112664981744e-43 ptr=None；`sub_456C20_00456c20.json:48` `dword_56B294[i],` | 改 const |
| 6 | `dword_56B3C8` | `0x0056B3C8` | misc_const | 标量常量 | hex=18010000 int=280 float=3.923635700109488e-43 ptr=None；`SaleUI_InitCombatUIint_0045b990.json:455` `dword_56B3C8[v36],` | 改 const |
| 7 | `dword_56B4DC` | `0x0056B4DC` | table_base_ref | 父表基址 0x0056B4DC | table_note=stride_unproven `SaleUI_InitCombatUIint_0045b990.json:476` `dword_56B4DC[this->m_unk_0x150_view.dword[5]],`；`SaleUI_sub_46B4B0_0046b4b0.json:812` `if ( a3 == dword_56B4DC[v65] )` | 并入父表 |
| 8 | `dword_56B4F0` | `0x0056B4F0` | table_base_ref | 父表基址 0x0056B4F0 | table_note=stride_unproven `SaleUI_InitCombatUIint_0045b990.json:571` `dword_56B4F0[this->m_unk_0x150_view.dword[5]],`；`SaleUI_sub_46B4B0_0046b4b0.json:816` `else if ( a3 == dword_56B4F0[v65] )` | 并入父表 |
| 9 | `off_56B504` | `0x0056B504` | const_table | 父表基址 0x0056B504 | count=15 stride=4 range=0xa00144..0xa00158 `SaleUI_InitCombatUIint_0045b990.json:603` `(&off_56B504)[this->m_unk_0x150_view.dword[5]],`；`SaleUI_sub_46B4B0_0046b4b0.json:820` `else if ( (const char *)a3 == (&off_56B504)[v65] )` | 并入父表 |
| 10 | `off_56B518` | `0x0056B518` | const_table | 父表基址 0x0056B518 | count=10 stride=4 range=0xa00149..0xa00158 `SaleUI_InitCombatUIint_0045b990.json:539` `(&off_56B518)[this->m_unk_0x150_view.dword[5]],`；`SaleUI_sub_46B4B0_0046b4b0.json:824` `else if ( (const char *)a3 == (&off_56B518)[v65] )` | 并入父表 |
| 11 | `dword_56B540` | `0x0056B540` | table_base_ref | 父表基址 0x0056B540 | table_note=stride_unproven `SaleUI_InitCombatUIint_0045b990.json:507` `dword_56B540[this->m_unk_0x150_view.dword[5]],`；`SaleUI_sub_46B4B0_0046b4b0.json:834` `if ( a3 != dword_56B540[v65] )` | 并入父表 |
| 12 | `dword_56B554` | `0x0056B554` | table_base_ref | 父表基址 0x0056B554 | table_note=stride_unproven `SaleUI_InitCombatUIint_0045b990.json:492` `dword_56B554[this->m_unk_0x150_view.dword[5]],`；`SaleUI_sub_46B4B0_0046b4b0.json:980` `if ( a3 == dword_56B554[v73]` | 并入父表 |
| 13 | `dword_56B568` | `0x0056B568` | table_base_ref | 父表基址 0x0056B568 | table_note=stride_unproven `SaleUI_InitCombatUIint_0045b990.json:587` `dword_56B568[this->m_unk_0x150_view.dword[5]],`；`SaleUI_sub_46B4B0_0046b4b0.json:981` `\|\| a3 == dword_56B568[v73]` | 并入父表 |
| 14 | `dword_56B57C` | `0x0056B57C` | table_base_ref | 父表基址 0x0056B57C | table_note=stride_unproven `SaleUI_InitCombatUIint_0045b990.json:619` `dword_56B57C[this->m_unk_0x150_view.dword[5]],`；`SaleUI_sub_46B4B0_0046b4b0.json:982` `\|\| a3 == dword_56B57C[v73]` | 并入父表 |
| 15 | `dword_56B590` | `0x0056B590` | table_base_ref | 父表基址 0x0056B590 | table_note=stride_unproven `SaleUI_InitCombatUIint_0045b990.json:555` `dword_56B590[this->m_unk_0x150_view.dword[5]],`；`SaleUI_sub_46B4B0_0046b4b0.json:983` `\|\| a3 == dword_56B590[v73]` | 并入父表 |
| 16 | `dword_56B5A4` | `0x0056B5A4` | table_base_ref | 父表基址 0x0056B5A4 | table_note=stride_unproven `SaleUI_InitCombatUIint_0045b990.json:651` `dword_56B5A4[this->m_unk_0x150_view.dword[5]],`；`SaleUI_sub_46B4B0_0046b4b0.json:984` `\|\| a3 == dword_56B5A4[v73]` | 并入父表 |
| 17 | `dword_56B5B8` | `0x0056B5B8` | table_base_ref | 父表基址 0x0056B5B8 | table_note=stride_unproven `SaleUI_InitCombatUIint_0045b990.json:523` `dword_56B5B8[this->m_unk_0x150_view.dword[5]],`；`SaleUI_sub_46B4B0_0046b4b0.json:985` `\|\| a3 == dword_56B5B8[v73] )` | 并入父表 |
| 18 | `dword_56B608` | `0x0056B608` | misc_const | 标量常量 | hex=18010000 int=280 float=3.923635700109488e-43 ptr=None；`PropUI_InitPlayerListint_0046df40.json:344` `dword_56B608[this->i],` | 改 const |
| 19 | `dword_56B6F0` | `0x0056B6F0` | table_base_ref | 父表基址 0x0056B6F0 | table_note=stride_unproven `LineupUI_InitListViewvoid_00471590.json:189` `v14 = dword_56B6F0[v2];`；`LineupUI_InitListViewvoid_00471590.json:201` `dword_56B6F0[v2],` | 并入父表 |
| 20 | `dword_56B77C` | `0x0056B77C` | table_base_ref | 父表基址 0x0056B77C | table_note=stride_unproven `LineupUI_GetUpdateFlagvoid_00474990.json:32` `dword_56B77C[this->m_btnPar2[76]._element.m_wndcolor.Color],`；`LineupUI_GetUpdateFlagvoid_00474990.json:44` `dword_56B77C[this->m_btnPar2[76]._element.m_wndcolor.Color],` | 并入父表 |
| 21 | `off_56B97C` | `0x0056B97C` | const_table | 父表基址 0x0056B97C | count=52 stride=4 range=0x43de40..0xa00651 `StateUI_CreatePreviewSceneRoleStatePanel_00483650.json:196` `(&off_56B97C)[v25],`；`StateUI_OnMessageint_uint_int_00485df0.json:173` `v29 = &off_56B97C;` | 并入父表 |
| 22 | `off_56B990` | `0x0056B990` | const_table | 父表基址 0x0056B990 | count=47 stride=4 range=0x43de40..0xa00651 `StateUI_OnMessageint_uint_int_00485df0.json:93` `if ( (const char *)a3 == (&(&off_56B990)[6 * v9])[v10] )`；`StateUI_OnMessageint_uint_int_00485df0.json:178` `if ( (int)v29 >= (int)&off_56B990 )` | 并入父表 |
| 23 | `off_56BA08` | `0x0056BA08` | const_table | 父表基址 0x0056BA08 | count=17 stride=4 range=0x43de40..0xa00651 `StateUI_CreatePreviewSceneRoleStatePanel_00483650.json:206` `(&off_56BA08)[v25],`；`StateUI_OnMessageint_uint_int_00485df0.json:296` `if ( (const char *)a3 == (&off_56BA08)[v40] )` | 并入父表 |
| 24 | `off_56D5A0` | `0x0056D5A0` | string_blob | 串指针表@ 0x0056D5A0 | count=9 entries=['UI\\GameMainUI\\Equip\\Equip_Ctrl', 'UI\\GameMainUI\\Equip\\Equip_Ctrl2.tga', 'UI\\GameMainUI\\Equip\\Weapon_Ctrl', 'UI\\GameMainUI\\Equip\\Weapon_Ctrl2.tga', 'UI\\GameMainUI\\Communal\\jt_name.tga']；`CreateSceneEntities_00496190.json:177` `while ( (int)v13 < (int)&off_56D5A0 );` | 并进字符串 |
| 25 | `off_56D5C4` | `0x0056D5C4` | misc_const | 标量常量 | hex=0903a000 int=10486537 float=1.4694768194185374e-38 ptr=0xa00309；`CreateSceneEntities_00496190.json:157` `v58 = &off_56D5C4;` | 改 const |
| 26 | `dword_56D5F0` | `0x0056D5F0` | misc_const | 标量常量 | hex=00ab0cab int=2869734144 float=-4.997530167472064e-13 ptr=None；`MainPropUI_HandleKeyInputvoid_004970b0.json:20` `return (*(int (__thiscall **)(MainPropUI *, int, int, _DWORD))(v4 + 24))(this, 1`；`MainPropUI_HandleKeyInputvoid_004970b0.json:27` `return (*(int (__thiscall **)(MainPropUI *, int, int, _DWORD))(v6 + 24))(this, 1` | 改 const |
| 27 | `off_56E130` | `0x0056E130` | const_table | 父表基址 0x0056E130 | count=6 stride=4 range=0xa00403..0xa00408 `EquipUI_NavigateSlotsvoid_0049ff90.json:65` `(&off_56E130)[this->m_unk_0x27c[0]],`；`EquipUI_OnMessageint_uint_int_004a0370.json:118` `if ( (&off_56E130)[m_nCurPage] == (const char *)a3 )` | 并入父表 |
| 28 | `dword_56E148` | `0x0056E148` | misc_const | 标量常量 | hex=00ab00ab int=2868947712 float=-4.571204526016004e-13 ptr=None；`EquipUI_NavigateSlotsvoid_0049ff90.json:23` `return (*(int (__thiscall **)(EquipUI *, int, int, _DWORD))(v5 + 24))(this, 1001`；`EquipUI_NavigateSlotsvoid_0049ff90.json:40` `dword_56E148[*(_DWORD *)&this->m_unk_0x26c[8]],` | 改 const |
| 29 | `off_56F1A4` | `0x0056F1A4` | const_table | 父表基址 0x0056F1A4 | count=30 stride=4 range=0xa00517..0xa00570 `SwordUI_OnMessageint_uint_int_004adc30.json:548` `if ( (const char *)a3 == (&off_56F1A4)[v44] && this->m_bHasWeapon )`；`SwordUI_OnMessageint_uint_int_004adc30.json:835` `&& !(&off_56F1A4)[v49]` | 并入父表 |
| 30 | `off_56F1B8` | `0x0056F1B8` | const_table | 父表基址 0x0056F1B8 | count=25 stride=4 range=0xa00522..0xa00570 `SwordUI_OnMessageint_uint_int_004adc30.json:556` `if ( (const char *)a3 == (&off_56F1B8)[v44] && this->m_bHasWeapon )`；`SwordUI_OnMessageint_uint_int_004adc30.json:836` `&& !(&off_56F1B8)[v49]` | 并入父表 |
| 31 | `off_56F1CC` | `0x0056F1CC` | const_table | 父表基址 0x0056F1CC | count=20 stride=4 range=0xa00542..0xa00570 `SwordUI_OnMessageint_uint_int_004adc30.json:218` `while ( v13 != (&off_56F1CC)[v18] )`；`SwordUI_OnMessageint_uint_int_004adc30.json:534` `if ( (const char *)a3 == (&off_56F1CC)[v44] && this->m_bHasWeapon )` | 并入父表 |
| 32 | `off_56F1E0` | `0x0056F1E0` | const_table | 父表基址 0x0056F1E0 | count=15 stride=4 range=0xa00547..0xa00570 `SwordUI_OnMessageint_uint_int_004adc30.json:220` `if ( v13 == (&off_56F1E0)[v18] )`；`SwordUI_OnMessageint_uint_int_004adc30.json:542` `if ( (const char *)a3 == (&off_56F1E0)[v44] && this->m_bHasWeapon )` | 并入父表 |
| 33 | `off_56F208` | `0x0056F208` | const_table | 父表基址 0x0056F208 | count=5 stride=4 range=0xa00566..0xa00570 `SwordUI_OnMessageint_uint_int_004adc30.json:216` `while ( (int)v14 < (int)&off_56F208 );`；`SwordUI_OnMessageint_uint_int_004adc30.json:564` `if ( (const char *)a3 != (&off_56F208)[v44] \|\| !this->m_bHasWeapon )` | 并入父表 |
| 34 | `dword_56FE98` | `0x0056FE98` | misc_const | 标量常量 | hex=03000000 int=3 float=4.203895392974451e-45 ptr=None；`CCBStage_RunActiveTaskgbMatrixStack_00509b90.json:105` `switch ( dword_56FE98[v11] )` | 改 const |
| 35 | `off_57042C` | `0x0057042C` | string_blob | 串指针表@ 0x0057042C | count=31 entries=['ui\\combat\\state\\Jingtian.tga', 'ui\\combat\\state\\Xuejian.tga', 'ui\\combat\\state\\Longkui.tga', 'ui\\combat\\state\\Zixuan.tga', 'ui\\combat\\state\\Changqing.tga']；`CCBUI_SetupAIWindowvoid_00516a30.json:127` `UIPushButton::CreateFromTemplate(*v8, *(void **)((char *)&off_57042C + v7 * 4), ` | 并进字符串 |
| 36 | `off_570440` | `0x00570440` | string_blob | 串指针表@ 0x00570440 | count=26 entries=['ui\\combat\\state\\JingtianName.tga', 'ui\\combat\\state\\XuejianName.tga', 'ui\\combat\\state\\LongkuiName.tga', 'ui\\combat\\state\\ZixuanName.tga', 'ui\\combat\\state\\ChangqingName.tga']；`CCBUI_SetupAIWindowvoid_00516a30.json:137` `UIPushButton::CreateFromTemplate((UIPushButton *)*v6, *(void **)((char *)&off_57` | 并进字符串 |
| 37 | `off_5706AC` | `0x005706AC` | const_table | 父表基址 0x005706AC | count=15 stride=4 range=0x43de40..0xaa0c30 `SkillUI_InitSkillUIint_005257b0.json:194` `v16 = &off_5706AC;`；`SkillUI_OnMessageint_uint_int_00526a40.json:46` `v8 = &off_5706AC;` | 并入父表 |
| 38 | `off_5706C0` | `0x005706C0` | const_table | 父表基址 0x005706C0 | count=10 stride=4 range=0x43de40..0xaa0c30 `SkillUI_InitSkillUIint_005257b0.json:213` `while ( (int)v16 < (int)&off_5706C0 );`；`SkillUI_InitSkillUIint_005257b0.json:230` `v20 = &off_5706C0;` | 并入父表 |
| 39 | `off_570748` | `0x00570748` | misc_const | 标量常量 | hex=01ab8000 int=8432385 float=1.1816288151095623e-38 ptr=0x80ab01；`UIEmote_Rendervoid_00529870.json:35` `v17 = &off_570748;` | 改 const |
| 40 | `off_570904` | `0x00570904` | string_blob | 串指针表@ 0x00570904 | count=50 entries=['c01', 'c02', 'c03', 'c15', 'c04']；`Actor_CompareActionNameint_int_00536c50.json:3` `if ( !strcmp((&off_570904)[actionIdx], (const char *)this->m_dwMatMsg) )` | 并进字符串 |
| 41 | `flt_56A610` | `0x0056A610` | misc_const | 标量常量 | hex=0000003f int=1056964608 float=0.5 ptr=None；`CCBStage_ResetAllvoid_00503020.json:220` `fmul    ds:flt_56A610`；`CCBStage_ResetAllvoid_00503020.json:228` `fmul    ds:flt_56A610` | 改 const |
| 42 | `flt_56A63C` | `0x0056A63C` | misc_const | 标量常量 | hex=0000803f int=1065353216 float=1.0 ptr=None；`RoleSystem_PathFollowUpdatevoid_00413cd0.json:43` `fsub    ds:flt_56A63C`；`RoleSystem_PathFollowUpdatevoid_00413cd0.json:51` `fsub    ds:flt_56A63C` | 改 const |
| 43 | `flt_56A644` | `0x0056A644` | misc_const | 标量常量 | hex=00000000 int=0 float=0.0 ptr=None；`RoleSystem_AdvanceToTargetdouble_00413850.json:231` `fcom    ds:flt_56A644`；`RoleSystem_PathFollowUpdatevoid_00413cd0.json:203` `fcom    ds:flt_56A644` | 改 const |
| 44 | `flt_56A648` | `0x0056A648` | misc_const | 标量常量 | hex=0000c03f int=1069547520 float=1.5 ptr=None；`RoleSystem_ApplyMoveStepdouble_int_float_char_00411e00.json:34` `fmul    ds:flt_56A648` | 改 const |
| 45 | `flt_56A64C` | `0x0056A64C` | misc_const | 标量常量 | hex=00002042 int=1109393408 float=40.0 ptr=None；`CCBStage_ResetAllvoid_00503020.json:264` `fmul    ds:flt_56A64C`；`CCBStage_ResetAllvoid_00503020.json:270` `fmul    ds:flt_56A64C` | 改 const |
| 46 | `flt_56A658` | `0x0056A658` | misc_const | 标量常量 | hex=0000803e int=1048576000 float=0.25 ptr=None；`ScriptVM_ExecuteBlockvoid_00424c20.json:1602` `fmul    ds:flt_56A658` | 改 const |
| 47 | `flt_56A65C` | `0x0056A65C` | misc_const | 标量常量 | hex=00004041 int=1094713344 float=12.0 ptr=None；`PAL3_Updatefloat_004055d0.json:286` `fld     ds:flt_56A65C` | 改 const |
| 48 | `flt_56A668` | `0x0056A668` | misc_const | 标量常量 | hex=00003443 int=1127481344 float=180.0 ptr=None；`PAL3_Updatefloat_004055d0.json:320` `fcomp   ds:flt_56A668` | 改 const |
| 49 | `flt_56A6C0` | `0x0056A6C0` | misc_const | 标量常量 | hex=00007042 int=1114636288 float=60.0 ptr=None；`PAL3_Updatefloat_004055d0.json:237` `fcomp   ds:flt_56A6C0` | 改 const |
| 50 | `flt_56A6C8` | `0x0056A6C8` | misc_const | 标量常量 | hex=00008040 int=1082130432 float=4.0 ptr=None；`ScriptVM_ExecuteBlockvoid_00424c20.json:452` `fmul    ds:flt_56A6C8`；`ScriptVM_ExecuteBlockvoid_00424c20.json:1767` `fcomp   ds:flt_56A6C8` | 改 const |
| 51 | `flt_56A744` | `0x0056A744` | misc_const | 标量常量 | hex=0000a040 int=1084227584 float=5.0 ptr=None；`ScriptVM_ExecuteBlockvoid_00424c20.json:1623` `fsub    ds:flt_56A744` | 改 const |
| 52 | `flt_56A768` | `0x0056A768` | misc_const | 标量常量 | hex=00004040 int=1077936128 float=3.0 ptr=None；`RoleSystem_AdvanceToTargetdouble_00413850.json:72` `fmul    ds:flt_56A768`；`ScriptVM_ExecuteBlockvoid_00424c20.json:836` `fmul    ds:flt_56A768` | 改 const |
| 53 | `flt_56A774` | `0x0056A774` | misc_const | 标量常量 | hex=0000c842 int=1120403456 float=100.0 ptr=None；`ScriptVM_ExecuteBlockvoid_00424c20.json:1492` `fcomp   ds:flt_56A774` | 改 const |
| 54 | `flt_56A77C` | `0x0056A77C` | misc_const | 标量常量 | hex=0000a042 int=1117782016 float=80.0 ptr=None；`CCBStage_ResetAllvoid_00503020.json:137` `fadd    ds:flt_56A77C`；`ScriptVM_ExecuteBlockvoid_00424c20.json:1844` `fadd    ds:flt_56A77C` | 改 const |
| 55 | `flt_56A984` | `0x0056A984` | misc_const | 标量常量 | hex=00004041 int=1094713344 float=12.0 ptr=None；`RoleSystem_AdvanceToTargetdouble_00413850.json:56` `fld     ds:flt_56A984`；`RoleSystem_AdvanceToTargetdouble_00413850.json:57` `fmul    ds:flt_56A984` | 改 const |
| 56 | `flt_56A99C` | `0x0056A99C` | misc_const | 标量常量 | hex=0000fa43 int=1140457472 float=500.0 ptr=None；`UIScene_RenderVertexPoolvoid_00419c20.json:39` `fld     ds:flt_56A99C`；`UIScene_RenderVertexPoolvoid_00419c20.json:45` `fld     ds:flt_56A99C` | 改 const |
| 57 | `flt_56A9D0` | `0x0056A9D0` | misc_const | 标量常量 | hex=00003442 int=1110704128 float=45.0 ptr=None；`ScriptSystem_UpdateTimersfloat_00411f60.json:138` `fcomp   ds:flt_56A9D0` | 改 const |
| 58 | `flt_56A9D4` | `0x0056A9D4` | misc_const | 标量常量 | hex=0ad7a33b int=1000593162 float=0.004999999888241291 ptr=None；`ScriptSystem_UpdateTimersfloat_00411f60.json:99` `fcomp   ds:flt_56A9D4` | 改 const |
| 59 | `flt_56A9F0` | `0x0056A9F0` | misc_const | 标量常量 | hex=35fa8e3c int=1016003125 float=0.01745329238474369 ptr=None；`ScriptVM_ExecuteBlockvoid_00424c20.json:199` `fmul    ds:flt_56A9F0`；`ScriptVM_ExecuteBlockvoid_00424c20.json:1342` `fmul    ds:flt_56A9F0` | 改 const |
| 60 | `flt_56A9F4` | `0x0056A9F4` | misc_const | 标量常量 | hex=cdccccbd int=3184315597 float=-0.10000000149011612 ptr=None；`RoleSystem_AdvanceToTargetdouble_00413850.json:243` `fcomp   ds:flt_56A9F4`；`RoleSystem_PathFollowUpdatevoid_00413cd0.json:211` `fcomp   ds:flt_56A9F4` | 改 const |
| 61 | `flt_56A9F8` | `0x0056A9F8` | misc_const | 标量常量 | hex=17b75138 int=944879383 float=4.999999873689376e-05 ptr=None；`RoleSystem_AdvanceToTargetdouble_00413850.json:222` `fcomp   ds:flt_56A9F8`；`RoleSystem_PathFollowUpdatevoid_00413cd0.json:187` `fcomp   ds:flt_56A9F8` | 改 const |
| 62 | `flt_56A9FC` | `0x0056A9FC` | misc_const | 标量常量 | hex=9a99993e int=1050253722 float=0.30000001192092896 ptr=None；`RoleSystem_PathFollowUpdatevoid_00413cd0.json:170` `fmul    ds:flt_56A9FC` | 改 const |
| 63 | `flt_56AA00` | `0x0056AA00` | misc_const | 标量常量 | hex=f4fdb43f int=1068826100 float=1.4140000343322754 ptr=None；`RoleSystem_PathFollowUpdatevoid_00413cd0.json:127` `fmul    ds:flt_56AA00` | 改 const |
| 64 | `flt_56AA04` | `0x0056AA04` | misc_const | 标量常量 | hex=00018038 int=947912960 float=6.103701889514923e-05 ptr=None；`RoleSystem_PathFollowUpdatevoid_00413cd0.json:42` `fmul    ds:flt_56AA04`；`RoleSystem_PathFollowUpdatevoid_00413cd0.json:50` `fmul    ds:flt_56AA04` | 改 const |
| 65 | `flt_56AA08` | `0x0056AA08` | misc_const | 标量常量 | hex=cdcc4c3e int=1045220557 float=0.20000000298023224 ptr=None；`RoleSystem_PathFollowUpdatevoid_00413cd0.json:35` `fmul    ds:flt_56AA08`；`RoleSystem_PathFollowUpdatevoid_00413cd0.json:67` `__asm { fmul    ds:flt_56AA08 }` | 改 const |
| 66 | `flt_56AA24` | `0x0056AA24` | misc_const | 标量常量 | hex=0000b442 int=1119092736 float=90.0 ptr=None；`ScriptVM_ExecuteBlockvoid_00424c20.json:489` `fadd    ds:flt_56AA24` | 改 const |
| 67 | `flt_56AA3C` | `0x0056AA3C` | misc_const | 标量常量 | hex=00002041 int=1092616192 float=10.0 ptr=None；`ScriptVM_ExecuteBlockvoid_00424c20.json:313` `fsub    ds:flt_56AA3C`；`ScriptVM_ExecuteBlockvoid_00424c20.json:1659` `fmul    ds:flt_56AA3C` | 改 const |
| 68 | `flt_56AA54` | `0x0056AA54` | misc_const | 标量常量 | hex=00003443 int=1127481344 float=180.0 ptr=None；`ScriptVM_ExecuteBlockvoid_00424c20.json:982` `fadd    ds:flt_56AA54` | 改 const |
| 69 | `flt_56AA5C` | `0x0056AA5C` | misc_const | 标量常量 | hex=00000040 int=1073741824 float=2.0 ptr=None；`UIScene_RenderVertexPoolvoid_00419c20.json:158` `fadd    ds:flt_56AA5C` | 改 const |
| 70 | `flt_56AB10` | `0x0056AB10` | misc_const | 标量常量 | hex=00004041 int=1094713344 float=12.0 ptr=None；`ScriptVM_ExecuteBlockvoid_00424c20.json:451` `fld     ds:flt_56AB10`；`ScriptVM_ExecuteBlockvoid_00424c20.json:532` `fld     ds:flt_56AB10` | 改 const |
| 71 | `flt_56AB20` | `0x0056AB20` | misc_const | 标量常量 | hex=9a99993f int=1067030938 float=1.2000000476837158 ptr=None；`ScriptVM_ExecuteBlockvoid_00424c20.json:187` `fcomp   ds:flt_56AB20`；`ScriptVM_ExecuteBlockvoid_00424c20.json:246` `fcomp   ds:flt_56AB20` | 改 const |
| 72 | `flt_56AB24` | `0x0056AB24` | misc_const | 标量常量 | hex=00001644 int=1142292480 float=600.0 ptr=None；`ScriptVM_ExecuteBlockvoid_00424c20.json:701` `fcomp   ds:flt_56AB24`；`ScriptVM_ExecuteBlockvoid_00424c20.json:802` `fcomp   ds:flt_56AB24` | 改 const |
| 73 | `flt_56AB40` | `0x0056AB40` | misc_const | 标量常量 | hex=00004843 int=1128792064 float=200.0 ptr=None；`ScriptVM_ExecuteBlockvoid_00424c20.json:1267` `fcomp   ds:flt_56AB40`；`ScriptVM_ExecuteBlockvoid_00424c20.json:1744` `fsub    ds:flt_56AB40` | 改 const |
| 74 | `flt_56AB44` | `0x0056AB44` | misc_const | 标量常量 | hex=00004042 int=1111490560 float=48.0 ptr=None；`ScriptVM_ExecuteBlockvoid_00424c20.json:2006` `fsub    ds:flt_56AB44` | 改 const |
| 75 | `flt_56AB48` | `0x0056AB48` | misc_const | 标量常量 | hex=0000e040 int=1088421888 float=7.0 ptr=None；`ScriptVM_ExecuteBlockvoid_00424c20.json:1560` `fsub    ds:flt_56AB48` | 改 const |
| 76 | `flt_56AB4C` | `0x0056AB4C` | misc_const | 标量常量 | hex=00008c43 int=1133248512 float=280.0 ptr=None；`ScriptVM_ExecuteBlockvoid_00424c20.json:217` `fmul    ds:flt_56AB4C`；`ScriptVM_ExecuteBlockvoid_00424c20.json:224` `fmul    ds:flt_56AB4C` | 改 const |
| 77 | `dword_56AEE8` | `0x0056AEE8` | misc_const | 标量常量 | hex=f1000000 int=241 float=3.377129299022809e-43 ptr=None；`CCBUIPanel_OnMessageint_uint_int_0044a540.json:27` `v8 = &dword_56AEE8;` | 改 const |
| 78 | `flt_56B5E8` | `0x0056B5E8` | misc_const | 标量常量 | hex=0ad72341 int=1092867850 float=10.239999771118164 ptr=None；`CCBStage_TaskResolveActionint_00500d50.json:78` `fmul    ds:flt_56B5E8` | 改 const |
| 79 | `dword_56B884` | `0x0056B884` | misc_const | 标量常量 | hex=1100bcaa int=2864447505 float=-3.339555465931704e-13 ptr=None；`UITitle_YXXX_Initvoid_0047de40.json:38` `v6 = dword_56B884;`；`UITitle_YXXX_OnMessageint_uint_int_0047e4e0.json:11` `v6 = dword_56B884;` | 改 const |
| 80 | `dword_570324` | `0x00570324` | misc_const | 标量常量 | hex=00000000 int=0 float=0.0 ptr=None；`CCBSkillWindow_Createint_int_0051c330.json:65` `while ( (int)v7 < (int)dword_570324 );` | 改 const |
| 81 | `dword_573800` | `0x00573800` | misc_const | 标量常量 | hex=612b1d6f int=1864182625 float=4.864158842174344e+28 ptr=None；`GRPinput_CreateHINSTANCE_int_int_004020e0.json:31` `dword_573800,` | 改 const |
| 82 | `dword_573810` | `0x00573810` | misc_const | 标量常量 | hex=602b1d6f int=1864182624 float=4.864158369937696e+28 ptr=None；`GRPinput_CreateHINSTANCE_int_int_004020e0.json:12` `dword_573810,` | 改 const |
| 83 | `dword_573A5C` | `0x00573A5C` | misc_const | 标量常量 | hex=18000000 int=24 float=3.363116314379561e-44 ptr=None；`GRPinput_CreateHINSTANCE_int_int_004020e0.json:37` `dword_573A5C);` | 改 const |
| 84 | `dword_573C64` | `0x00573C64` | misc_const | 标量常量 | hex=18000000 int=24 float=3.363116314379561e-44 ptr=None；`GRPinput_CreateHINSTANCE_int_int_004020e0.json:18` `dword_573C64);` | 改 const |

## §5 不在本卡范围：67 条 vtable 表起点

只给表名 → vtable VA → owner 类，不做定谳；其中 62 个 `stru_*` + 5 个 `off_*` 同属 vtable 命名线（`#584`/N31）：

| # | table name | vtable VA | owner | 槽数 |
|---:|---|---|---|---:|
| 1 | `off_56A66C` | `0x0056A66C` | WeatherEffectNode 类 # slot0..20 | 21 |
| 2 | `stru_56A6B4` | `0x0056A6B4` | WeatherEffectNode 类 # slot0..2 | 3 |
| 3 | `stru_56AB34` | `0x0056AB34` | gbLightObj 类 # slot0..2 | 3 |
| 4 | `stru_56AB9C` | `0x0056AB9C` | PtrArray 类 # slot0..0 | 1 |
| 5 | `off_56ABB8` | `0x0056ABB8` | PalScriptMgr 类 # 0 槽 | 0 |
| 6 | `stru_56ABC4` | `0x0056ABC4` | PalScriptBlendTimer 类 # slot0..2 | 3 |
| 7 | `stru_56ABE0` | `0x0056ABE0` | PalScriptWaitTimer 类 # slot0..2 | 3 |
| 8 | `stru_56ABEC` | `0x0056ABEC` | PalScriptFadeOutTimer 类 # slot0..3 | 4 |
| 9 | `stru_56AC20` | `0x0056AC20` | UIProgressBar 类 # slot0..6 | 7 |
| 10 | `stru_56AC4C` | `0x0056AC4C` | PalScript 类 # slot0..6 | 7 |
| 11 | `stru_56ACB8` | `0x0056ACB8` | UIScene 类 # slot0..6 | 7 |
| 12 | `stru_56ACD8` | `0x0056ACD8` | UIScene 类 # slot0..7 | 8 |
| 13 | `stru_56ACFC` | `0x0056ACFC` | UI3DCtrl 类 # slot0..7 | 8 |
| 14 | `stru_56AD20` | `0x0056AD20` | UIListBox 类 # slot0..6 | 7 |
| 15 | `stru_56AD88` | `0x0056AD88` | UIPushButton 类 # slot0..7 | 8 |
| 16 | `stru_56ADAC` | `0x0056ADAC` | UIMap 类 # slot0..7 | 8 |
| 17 | `stru_56AE10` | `0x0056AE10` | UIPanel 类 # slot0..6 | 7 |
| 18 | `stru_56AE2C` | `0x0056AE2C` | CCBPanelSlot 类 # slot0..6 | 7 |
| 19 | `stru_56AE84` | `0x0056AE84` | CCBResultWindow 类 # slot0..6 | 7 |
| 20 | `stru_56AEA4` | `0x0056AEA4` | UITextArea 类 # slot0..6 | 7 |
| 21 | `stru_56AEC8` | `0x0056AEC8` | UIWnd 类 # slot0..6 | 7 |
| 22 | `stru_56AF80` | `0x0056AF80` | CCBUIPanel 类 # slot0..6 | 7 |
| 23 | `off_56AFB0` | `0x0056AFB0` | UICaption 类 # 0 槽 | 0 |
| 24 | `stru_56AFD4` | `0x0056AFD4` | UITitle 类 # slot0..6 | 7 |
| 25 | `stru_56B018` | `0x0056B018` | UIScenePanel 类 # slot0..5 | 6 |
| 26 | `stru_56B050` | `0x0056B050` | scScriptInstance 类 # slot0..6 | 7 |
| 27 | `stru_56B094` | `0x0056B094` | UIGameFrm 类 # slot0..6 | 7 |
| 28 | `stru_56B0B4` | `0x0056B0B4` | UISceneMap 类 # slot0..6 | 7 |
| 29 | `stru_56B100` | `0x0056B100` | UILoadingFrm 类 # slot0..6 | 7 |
| 30 | `stru_56B19C` | `0x0056B19C` | UITitle_BBTY 类 # slot0..6 | 7 |
| 31 | `stru_56B1DC` | `0x0056B1DC` | UIAnimateCtrlEX 类 # slot0..6 | 7 |
| 32 | `stru_56B364` | `0x0056B364` | CCBRoleState 类 # slot0..6 | 7 |
| 33 | `stru_56B394` | `0x0056B394` | UISceneFrm 类 # slot0..6 | 7 |
| 34 | `stru_56B5CC` | `0x0056B5CC` | SaleUI 类 # slot0..6 | 7 |
| 35 | `stru_56B820` | `0x0056B820` | MainEquipUI 类 # slot0..6 | 7 |
| 36 | `stru_56B850` | `0x0056B850` | UITitle_ArcSave 类 # slot0..6 | 7 |
| 37 | `stru_56B90C` | `0x0056B90C` | LineupUI 类 # slot0..6 | 7 |
| 38 | `stru_56BA30` | `0x0056BA30` | StateUI 类 # slot0..6 | 7 |
| 39 | `stru_56C590` | `0x0056C590` | RenderTarget 类 # slot0..6 | 7 |
| 40 | `stru_56D618` | `0x0056D618` | MainPropUI 类 # slot0..6 | 7 |
| 41 | `stru_56E170` | `0x0056E170` | EquipUI 类 # slot0..6 | 7 |
| 42 | `stru_56E190` | `0x0056E190` | UIRoleDialog 类 # slot0..6 | 7 |
| 43 | `stru_56F29C` | `0x0056F29C` | SwordUI 类 # slot0..6 | 7 |
| 44 | `stru_56F36C` | `0x0056F36C` | RenderTarget3 类 # slot0..2 | 3 |
| 45 | `stru_56F668` | `0x0056F668` | CEffBink 类 # slot0..2 | 3 |
| 46 | `stru_56F710` | `0x0056F710` | CEffCallBack 类 # slot0..2 | 3 |
| 47 | `stru_56F71C` | `0x0056F71C` | CEffCallBack 类 # slot0..14 | 15 |
| 48 | `stru_56F824` | `0x0056F824` | CEffectSystem 类 # slot0..7 | 8 |
| 49 | `off_56F844` | `0x0056F844` | CEffectSystem 类 # 0 槽 | 0 |
| 50 | `stru_56F878` | `0x0056F878` | CEffExplosive 类 # slot0..14 | 15 |
| 51 | `stru_56FA24` | `0x0056FA24` | CEffQuad 类 # slot0..2 | 3 |
| 52 | `stru_56FA7C` | `0x0056FA7C` | CEffQuake 类 # slot0..2 | 3 |
| 53 | `stru_56FADC` | `0x0056FADC` | CEffShock 类 # slot0..14 | 15 |
| 54 | `stru_56FB28` | `0x0056FB28` | CEffSParticle 类 # slot0..7 | 8 |
| 55 | `stru_56FD78` | `0x0056FD78` | CCBStageCam 类 # slot0..0 | 1 |
| 56 | `stru_5704A8` | `0x005704A8` | CCBUI 类 # slot0..6 | 7 |
| 57 | `stru_5704C8` | `0x005704C8` | CCBUICtrl 类 # slot0..6 | 7 |
| 58 | `stru_570500` | `0x00570500` | CCBItemWindow 类 # slot0..7 | 8 |
| 59 | `stru_5705D0` | `0x005705D0` | CCBStage 类 # slot0..6 | 7 |
| 60 | `off_5705F4` | `0x005705F4` | CUtil 类 # 0 槽 | 0 |
| 61 | `stru_570630` | `0x00570630` | gbBinkVideo 类 # slot0..6 | 7 |
| 62 | `stru_5706CC` | `0x005706CC` | SkillUI 类 # slot0..6 | 7 |
| 63 | `stru_5706EC` | `0x005706EC` | UICoverFrm 类 # slot0..6 | 7 |
| 64 | `stru_570728` | `0x00570728` | JusticeBookUI 类 # slot0..6 | 7 |
| 65 | `stru_57076C` | `0x0057076C` | UIRoleSelectDialog 类 # slot0..6 | 7 |
| 66 | `stru_570830` | `0x00570830` | UICoverFrm 类 # slot0..6 | 7 |
| 67 | `stru_570A58` | `0x00570A58` | TextureLib 类 # slot0..3 | 4 |

## §6 复现

```bash
# 人口 62 forced +22 annotated；生成脚本 /tmp/classify_665.py /tmp/final665.py /tmp/doc665.py
python3 - <<PY
import json,collections
d=json.load(open('data/status/rdata_pseudo_names.json'))
print(len(d['rows']), collections.Counter(r['kind'] for r in d['rows']))
PY
```
- 只读：未改 `pal3/src`、`data/annotations/`；未跑 codegen/probe。
