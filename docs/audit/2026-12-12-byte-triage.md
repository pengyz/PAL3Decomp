# `byte_*` 全量四分类（只读）

## §0 结论

当前 `globals.h` 唯一 `byte_*` 符号 **479** 条（命令见 §1）。四档：
- `string_head`（串首）：**25**
- `string_middle`（串中段）：**0**
- `array_element`（数组元素）：**6**
- `scalar_byte`（独立标量）：**448**

> `string_middle=0` 是有价值的否定结论：当前 25 个字符串符号全部是串首（`string_offset=0`），这批里不存在“串中段伪名”；不把串首硬改成中段凑数，也不列为未达标。

## §1 人口与判据
```bash
grep -oE '\bbyte_[A-Za-z0-9_]+' pal3/src/globals.h | sort -u | wc -l   # 479
```
- `string_head`：`string_parent_va == VA` 且 `string_offset == 0`（串首引用；GBK/ASCII 串）。
- `string_middle`：`string_parent_va < VA < 串尾`；当前 0 条。
- `array_element`：VA 落在 `annotations/globals` 的 `char[N]`/`_BYTE[N]` 区间，或 #668 `table_base_ref`。
- `scalar_byte`：无串父串/无数组父对象；#668 `variable` 带直接访问，或 `unverifiable`。
- 35 条 `first8_hex=null`：29 条窗口期新增 +6 条 array/table 基址，属 BSS/无文件字节或表基址，不是扫描漏项。

## §2 四档计数
| 分类 | 条数 | 判据 |
|---|---:|---|
| string_head | 25 | 串首引用/父串自身 offset0 |
| string_middle | 0 | 落在串内；当前无 |
| array_element | 6 | 已知数组/表基址父对象 |
| scalar_byte | 448 | 无串/无数组父对象 |

## §3 前 100 条明细
| # | VA | name | class | evidence |
|---:|---|---|---|---|
| 1 | 0x017A7BBC | `byte_17A7BBC` | `scalar_byte` | source=none_window_added（不在 #668 证据表；无父对象/无直接访问） |
| 2 | 0x017A7E84 | `byte_17A7E84` | `scalar_byte` | source=none_window_added（不在 #668 证据表；无父对象/无直接访问） |
| 3 | 0x017A8EF5 | `byte_17A8EF5` | `scalar_byte` | source=none_window_added（不在 #668 证据表；无父对象/无直接访问） |
| 4 | 0x017A8EF6 | `byte_17A8EF6` | `scalar_byte` | source=none_window_added（不在 #668 证据表；无父对象/无直接访问） |
| 5 | 0x017A8EF7 | `byte_17A8EF7` | `scalar_byte` | source=none_window_added（不在 #668 证据表；无父对象/无直接访问） |
| 6 | 0x017A8EF8 | `byte_17A8EF8` | `scalar_byte` | source=none_window_added（不在 #668 证据表；无父对象/无直接访问） |
| 7 | 0x017A9927 | `byte_17A9927` | `scalar_byte` | source=none_window_added（不在 #668 证据表；无父对象/无直接访问） |
| 8 | 0x017A9931 | `byte_17A9931` | `scalar_byte` | source=none_window_added（不在 #668 证据表；无父对象/无直接访问） |
| 9 | 0x017A9932 | `byte_17A9932` | `scalar_byte` | source=none_window_added（不在 #668 证据表；无父对象/无直接访问） |
| 10 | 0x017A9933 | `byte_17A9933` | `scalar_byte` | source=none_window_added（不在 #668 证据表；无父对象/无直接访问） |
| 11 | 0x017A9935 | `byte_17A9935` | `scalar_byte` | source=none_window_added（不在 #668 证据表；无父对象/无直接访问） |
| 12 | 0x017A9936 | `byte_17A9936` | `scalar_byte` | source=none_window_added（不在 #668 证据表；无父对象/无直接访问） |
| 13 | 0x017A9938 | `byte_17A9938` | `scalar_byte` | source=none_window_added（不在 #668 证据表；无父对象/无直接访问） |
| 14 | 0x017A9944 | `byte_17A9944` | `scalar_byte` | source=none_window_added（不在 #668 证据表；无父对象/无直接访问） |
| 15 | 0x017A9945 | `byte_17A9945` | `scalar_byte` | source=none_window_added（不在 #668 证据表；无父对象/无直接访问） |
| 16 | 0x017A9947 | `byte_17A9947` | `scalar_byte` | source=none_window_added（不在 #668 证据表；无父对象/无直接访问） |
| 17 | 0x017A9948 | `byte_17A9948` | `scalar_byte` | source=none_window_added（不在 #668 证据表；无父对象/无直接访问） |
| 18 | 0x017A9949 | `byte_17A9949` | `scalar_byte` | source=none_window_added（不在 #668 证据表；无父对象/无直接访问） |
| 19 | 0x017A994A | `byte_17A994A` | `scalar_byte` | source=none_window_added（不在 #668 证据表；无父对象/无直接访问） |
| 20 | 0x017A994B | `byte_17A994B` | `scalar_byte` | source=none_window_added（不在 #668 证据表；无父对象/无直接访问） |
| 21 | 0x017A994C | `byte_17A994C` | `scalar_byte` | source=none_window_added（不在 #668 证据表；无父对象/无直接访问） |
| 22 | 0x017A994D | `byte_17A994D` | `scalar_byte` | source=none_window_added（不在 #668 证据表；无父对象/无直接访问） |
| 23 | 0x017A994F | `byte_17A994F` | `scalar_byte` | source=none_window_added（不在 #668 证据表；无父对象/无直接访问） |
| 24 | 0x017AA91C | `byte_17AA91C` | `scalar_byte` | source=none_window_added（不在 #668 证据表；无父对象/无直接访问） |
| 25 | 0x017AAA2C | `byte_17AAA2C` | `scalar_byte` | source=none_window_added（不在 #668 证据表；无父对象/无直接访问） |
| 26 | 0x017AB9C4 | `byte_17AB9C4` | `scalar_byte` | source=none_window_added（不在 #668 证据表；无父对象/无直接访问） |
| 27 | 0x017AFB04 | `byte_17AFB04` | `scalar_byte` | source=none_window_added（不在 #668 证据表；无父对象/无直接访问） |
| 28 | 0x0189598C | `byte_189598C` | `scalar_byte` | source=none_window_added（不在 #668 证据表；无父对象/无直接访问） |
| 29 | 0x005B1A26 | `byte_5B1A26` | `scalar_byte` | #668 variable 有直接访问；不在已知数组区间 |
| 30 | 0x005D54E0 | `byte_5D54E0` | `string_head` | 父串 0x005D54E0 offset=0；文本 `time`；first8 `74696d6500000000`；引用 `无` |
| 31 | 0x005D8848 | `byte_5D8848` | `string_head` | 父串 0x005D8848 offset=0；文本 `已将当前镜头参数存盘为%d号`；first8 `d2d1bdabb5b1c7b0`；引用 `CCBUICtrl_ResetAllSlotsvoid_004e0690.json` |
| 32 | 0x005D88FC | `byte_5D88FC` | `string_head` | 父串 0x005D88FC offset=0；文本 `无法访问CBScene目录，或者没有任何场景`；first8 `cedeb7a8b7c3ceca`；引用 `CCBUICtrl_LoadSceneByIndexint_004e1870.json` |
| 33 | 0x005D8974 | `byte_5D8974` | `string_head` | 父串 0x005D8974 offset=0；文本 `敌%d`；first8 `b5d0256400000000`；引用 `CCBRoleState_UpdateDebugTreeViewvoid_004e28f0.json` |
| 34 | 0x005D897C | `byte_5D897C` | `string_head` | 父串 0x005D897C offset=0；文本 `长卿%d`；first8 `b3a4c7e425640000`；引用 `CCBRoleState_UpdateDebugTreeViewvoid_004e28f0.json` |
| 35 | 0x005D8984 | `byte_5D8984` | `string_head` | 父串 0x005D8984 offset=0；文本 `紫萱%d`；first8 `d7cfdde625640000`；引用 `CCBRoleState_UpdateDebugTreeViewvoid_004e28f0.json` |
| 36 | 0x005D8994 | `byte_5D8994` | `string_head` | 父串 0x005D8994 offset=0；文本 `雪见%d`；first8 `d1a9bcfb25640000`；引用 `CCBRoleState_UpdateDebugTreeViewvoid_004e28f0.json` |
| 37 | 0x005D899C | `byte_5D899C` | `string_head` | 父串 0x005D899C offset=0；文本 `景天%d`；first8 `beb0ccec25640000`；引用 `CCBRoleState_UpdateDebugTreeViewvoid_004e28f0.json` |
| 38 | 0x005D89A4 | `byte_5D89A4` | `string_head` | 父串 0x005D89A4 offset=0；文本 `无效人物`；first8 `ceded0a7c8cbceef`；引用 `CCBStage_InitUIByNamevoid_004e2c50.json` |
| 39 | 0x005D89B0 | `byte_5D89B0` | `string_head` | 父串 0x005D89B0 offset=0；文本 `无`；first8 `cede000025312e35`；引用 `CCBUICtrl_InitUIvoid_004e3a20.json` |
| 40 | 0x005D8A00 | `byte_5D8A00` | `string_head` | 父串 0x005D8A00 offset=0；文本 `没有选择敌人`；first8 `c3bbd3d0d1a1d4f1`；引用 `PartySetupDialogProc_004e5800.json` |
| 41 | 0x005D8A18 | `byte_5D8A18` | `scalar_byte` | #668 unverifiable/无访问；不在已知数组/串区间 |
| 42 | 0x005D8A1C | `byte_5D8A1C` | `scalar_byte` | #668 unverifiable/无访问；不在已知数组/串区间 |
| 43 | 0x005D8A20 | `byte_5D8A20` | `scalar_byte` | #668 unverifiable/无访问；不在已知数组/串区间 |
| 44 | 0x005D8A24 | `byte_5D8A24` | `scalar_byte` | #668 unverifiable/无访问；不在已知数组/串区间 |
| 45 | 0x005D8A28 | `byte_5D8A28` | `scalar_byte` | #668 unverifiable/无访问；不在已知数组/串区间 |
| 46 | 0x005D8A2C | `byte_5D8A2C` | `scalar_byte` | #668 unverifiable/无访问；不在已知数组/串区间 |
| 47 | 0x005D8A30 | `byte_5D8A30` | `string_head` | 父串 0x005D8A30 offset=0；文本 `主角`；first8 `d6f7bdc700000000`；引用 `PAL_GDB_RefreshPartyDialogvoid_004e5b20.json` |
| 48 | 0x005D8A6C | `byte_5D8A6C` | `string_head` | 父串 0x005D8A6C offset=0；文本 `读取将会覆盖本次所作修改，确定吗？`；first8 `b6c1c8a1bdabbbe1`；引用 `CCBStageCam_UpdateEditorStatevoid_004e6020.json` |
| 49 | 0x005D8A90 | `byte_5D8A90` | `string_head` | 父串 0x005D8A90 offset=0；文本 `确定删除本列表所有任务吗？`；first8 `c8b7b6a8c9beb3fd`；引用 `CCBStageCam_UpdateEditorStatevoid_004e6020.json` |
| 50 | 0x005D8AB4 | `byte_5D8AB4` | `string_head` | 父串 0x005D8AB4 offset=0；文本 `力学`；first8 `c1a6d1a700000000`；引用 `CCBStageCam_PopulateCameraListViewvoid_004e7350.json` |
| 51 | 0x005D8ABC | `byte_5D8ABC` | `string_head` | 父串 0x005D8ABC offset=0；文本 `圆周`；first8 `d4b2d6dc00000000`；引用 `CCBStageCam_PopulateCameraListViewvoid_004e7350.json` |
| 52 | 0x005D8AC4 | `byte_5D8AC4` | `string_head` | 父串 0x005D8AC4 offset=0；文本 `直线`；first8 `d6b1cfdf00000000`；引用 `CCBStageCam_PopulateCameraListViewvoid_004e7350.json` |
| 53 | 0x005D8AD4 | `byte_5D8AD4` | `string_head` | 父串 0x005D8AD4 offset=0；文本 `时间、目标点、初速度全部已知`；first8 `cab1bce4a1a2c4bf`；引用 `CCBStageCam_LerpToTargetvoid_004e7b50.json` |
| 54 | 0x005D8AF4 | `byte_5D8AF4` | `string_head` | 父串 0x005D8AF4 offset=0；文本 `逻辑错误`；first8 `c2dfbcadb4edcef3`；引用 `CCBStageCam_LerpToTargetvoid_004e7b50.json` |
| 55 | 0x005D8B44 | `byte_5D8B44` | `string_head` | 父串 0x005D8B44 offset=0；文本 `没有指定特效组或特效组内元件或特效任务!`；first8 `c3bbd3d0d6b8b6a8`；引用 `CCBStageCam_UpdateStageCamerafloat_int_int_int_int_004e8480.json` |
| 56 | 0x005D8B6C | `byte_5D8B6C` | `string_head` | 父串 0x005D8B6C offset=0；文本 `空`；first8 `bfd50000656d7074`；引用 `CCBCamControl_GetDataint_004e9750.json` |
| 57 | 0x005D8B88 | `byte_5D8B88` | `string_head` | 父串 0x005D8B88 offset=0；文本 `产生新粒子的时间间隔太短,将会导致在不同速度机器上的视觉差异,建议调整时间间隔到`；first8 `b2fac9fad0c2c1a3`；引用 `CCBStageCam_CalculateFOVint_004e9f70.json` |
| 58 | 0x005D8BE4 | `byte_5D8BE4` | `string_head` | 父串 0x005D8BE4 offset=0；文本 `有重名的特效类型，请重新命名`；first8 `d3d0d6d8c3fbb5c4`；引用 `CCBUICtrl_DlgProcInputint_int_004eac10.json` |
| 59 | 0x005D8C20 | `byte_5D8C20` | `string_head` | 父串 0x005D8C20 offset=0；文本 `没有指定技能列表中的项目!`；first8 `c3bbd3d0d6b8b6a8`；引用 `CCBUICtrl_DlgProcCameraConfigvoid_004eb260.json` |
| 60 | 0x005DE9E4 | `byte_5DE9E4` | `string_head` | 父串 0x005DE9E4 offset=0；文本 `战斗系统虚拟线程数量超载`；first8 `d5bdb6b7cfb5cdb3`；引用 `CCBSystem_CreateProtectedObjint_int_int_int_void_const_00515b20.json` |
| 61 | 0x0080AB19 | `byte_80AB19` | `scalar_byte` | #668 unverifiable/无访问；不在已知数组/串区间 |
| 62 | 0x0080AB20 | `byte_80AB20` | `scalar_byte` | #668 unverifiable/无访问；不在已知数组/串区间 |
| 63 | 0x0080AB21 | `byte_80AB21` | `scalar_byte` | #668 unverifiable/无访问；不在已知数组/串区间 |
| 64 | 0x0080AC01 | `byte_80AC01` | `scalar_byte` | #668 unverifiable/无访问；不在已知数组/串区间 |
| 65 | 0x0080AC02 | `byte_80AC02` | `scalar_byte` | #668 unverifiable/无访问；不在已知数组/串区间 |
| 66 | 0x0080AC03 | `byte_80AC03` | `scalar_byte` | #668 unverifiable/无访问；不在已知数组/串区间 |
| 67 | 0x0080AC04 | `byte_80AC04` | `scalar_byte` | #668 unverifiable/无访问；不在已知数组/串区间 |
| 68 | 0x0080AC05 | `byte_80AC05` | `scalar_byte` | #668 unverifiable/无访问；不在已知数组/串区间 |
| 69 | 0x0080AC06 | `byte_80AC06` | `scalar_byte` | #668 unverifiable/无访问；不在已知数组/串区间 |
| 70 | 0x0080AC07 | `byte_80AC07` | `scalar_byte` | #668 unverifiable/无访问；不在已知数组/串区间 |
| 71 | 0x00A00002 | `byte_A00002` | `scalar_byte` | #668 unverifiable/无访问；不在已知数组/串区间 |
| 72 | 0x00A00215 | `byte_A00215` | `scalar_byte` | #668 unverifiable/无访问；不在已知数组/串区间 |
| 73 | 0x00A00217 | `byte_A00217` | `scalar_byte` | #668 unverifiable/无访问；不在已知数组/串区间 |
| 74 | 0x00A00218 | `byte_A00218` | `scalar_byte` | #668 unverifiable/无访问；不在已知数组/串区间 |
| 75 | 0x00A00219 | `byte_A00219` | `scalar_byte` | #668 unverifiable/无访问；不在已知数组/串区间 |
| 76 | 0x00A00220 | `byte_A00220` | `scalar_byte` | #668 unverifiable/无访问；不在已知数组/串区间 |
| 77 | 0x00A00221 | `byte_A00221` | `scalar_byte` | #668 unverifiable/无访问；不在已知数组/串区间 |
| 78 | 0x00A00222 | `byte_A00222` | `scalar_byte` | #668 unverifiable/无访问；不在已知数组/串区间 |
| 79 | 0x00A00223 | `byte_A00223` | `scalar_byte` | #668 unverifiable/无访问；不在已知数组/串区间 |
| 80 | 0x00A00224 | `byte_A00224` | `scalar_byte` | #668 unverifiable/无访问；不在已知数组/串区间 |
| 81 | 0x00A00225 | `byte_A00225` | `scalar_byte` | #668 unverifiable/无访问；不在已知数组/串区间 |
| 82 | 0x00A00226 | `byte_A00226` | `scalar_byte` | #668 unverifiable/无访问；不在已知数组/串区间 |
| 83 | 0x00A00227 | `byte_A00227` | `scalar_byte` | #668 unverifiable/无访问；不在已知数组/串区间 |
| 84 | 0x00A00228 | `byte_A00228` | `scalar_byte` | #668 unverifiable/无访问；不在已知数组/串区间 |
| 85 | 0x00A00229 | `byte_A00229` | `scalar_byte` | #668 unverifiable/无访问；不在已知数组/串区间 |
| 86 | 0x00A00230 | `byte_A00230` | `scalar_byte` | #668 unverifiable/无访问；不在已知数组/串区间 |
| 87 | 0x00A00231 | `byte_A00231` | `scalar_byte` | #668 unverifiable/无访问；不在已知数组/串区间 |
| 88 | 0x00A00319 | `byte_A00319` | `scalar_byte` | #668 unverifiable/无访问；不在已知数组/串区间 |
| 89 | 0x00A00321 | `byte_A00321` | `array_element` | 父对象 None（table_base_ref）offset=None；#668 table_base_ref; 被当作表/数组基址，不是独立标量 |
| 90 | 0x00A00322 | `byte_A00322` | `array_element` | 父对象 byte_A00321（char[2]）offset=0x1；VA 落在 byte_A00321 的 char[2] 内，偏移 0x1 |
| 91 | 0x00A00323 | `byte_A00323` | `scalar_byte` | #668 unverifiable/无访问；不在已知数组/串区间 |
| 92 | 0x00A00324 | `byte_A00324` | `array_element` | 父对象 None（table_base_ref）offset=None；#668 table_base_ref; 被当作表/数组基址，不是独立标量 |
| 93 | 0x00A00400 | `byte_A00400` | `scalar_byte` | #668 unverifiable/无访问；不在已知数组/串区间 |
| 94 | 0x00A00401 | `byte_A00401` | `scalar_byte` | #668 unverifiable/无访问；不在已知数组/串区间 |
| 95 | 0x00A00403 | `byte_A00403` | `scalar_byte` | #668 unverifiable/无访问；不在已知数组/串区间 |
| 96 | 0x00A00404 | `byte_A00404` | `scalar_byte` | #668 unverifiable/无访问；不在已知数组/串区间 |
| 97 | 0x00A00405 | `byte_A00405` | `scalar_byte` | #668 unverifiable/无访问；不在已知数组/串区间 |
| 98 | 0x00A00406 | `byte_A00406` | `scalar_byte` | #668 unverifiable/无访问；不在已知数组/串区间 |
| 99 | 0x00A00407 | `byte_A00407` | `scalar_byte` | #668 unverifiable/无访问；不在已知数组/串区间 |
| 100 | 0x00A00416 | `byte_A00416` | `scalar_byte` | #668 unverifiable/无访问；不在已知数组/串区间 |

## §4 每档样例（地址/字节/函数）
### 串首
- `byte_5D54E0` `0x005D54E0`：first8 `74696d6500000000`，文本 `time`；引用 `无`；父串自身 offset0。
- `byte_5D8848` `0x005D8848`：first8 `d2d1bdabb5b1c7b0`，文本 `已将当前镜头参数存盘为%d号`；引用 `CCBUICtrl_ResetAllSlotsvoid_004e0690.json`；父串自身 offset0。
- `byte_5D88FC` `0x005D88FC`：first8 `cedeb7a8b7c3ceca`，文本 `无法访问CBScene目录，或者没有任何场景`；引用 `CCBUICtrl_LoadSceneByIndexint_004e1870.json`；父串自身 offset0。

### 串中段
- 当前 **0 条**；没有“串中段伪名”，不伪造样例。

### 数组元素
- `byte_A00322` `0x00A00322`：父对象 `byte_A00321` @`0x00a00321` 声明 `char[2]`，offset `0x1`；本行无直接访问，字节为 BSS/表基址（first8 null）。
- `byte_A00603` `0x00A00603`：父对象 `g_pszMainEquipUICreateUIValueProcessTree` @`0x00a00602` 声明 `char[2]`，offset `0x1`；本行无直接访问，字节为 BSS/表基址（first8 null）。
- `byte_A01B25` `0x00A01B25`：父对象 `g_pszUpdateState` @`0x00a01b24` 声明 `char[232392]`，offset `0x1`；本行无直接访问，字节为 BSS/表基址（first8 null）。

### 独立标量
- `byte_5B1A26` `0x005B1A26`：first8 `01004d6f7669655c`；0x00456C73: `a0 26 1a 5b 00` `mov    al,ds:0x5b1a26` — unattributed
- `byte_D8C47C` `0x00D8C47C`：first8 `0000000000000000`；0x004329E1: `88 0d 7c c4 d8 00` `mov    BYTE PTR ds:0xd8c47c,cl` — unattributed
- `byte_D8C48C` `0x00D8C48C`：first8 `0000000000000000`；0x004329F7: `a2 8c c4 d8 00` `mov    ds:0xd8c48c,al` — unattributed

## §5 反例：看似串首/独立全局，实为数组元素（≥2）
- `byte_A00322` `0x00A00322`：class=array_element，父对象=byte_A00321（char[2]），offset=0x1；first8=`0000000000000000`。它不是独立串首/全局，而是父对象内的第 0x1 字节。
- `byte_A01B25` `0x00A01B25`：class=array_element，父对象=g_pszUpdateState（char[232392]），offset=0x1；first8=`0000000000000000`。它不是独立串首/全局，而是父对象内的第 0x1 字节。
- `byte_A00603` `0x00A00603`：class=array_element，父对象=g_pszMainEquipUICreateUIValueProcessTree（char[2]），offset=0x1；first8=`0000000000000000`。它不是独立串首/全局，而是父对象内的第 0x1 字节。

## §6 限制
- 29 个窗口期新增符号在 JSON 里为 `source=none_window_added`，不是“无直接引用”：它们不在 #668 rows，需单独补扫。
- `array_element` 的 3 个 `char[N]` 条目：`byte_A00322`（父 `byte_A00321 char[2]` offset 0x1）、`byte_A00603`（父 `g_pszMainEquipUICreateUIValueProcessTree char[2]` offset 0x1）、`byte_A01B25`（父 `g_pszUpdateState char[232392]` offset 0x1）；均无直接绝对访问，下沉前需补访问点。
- `data/annotations/globals.json` 16:43、`pipeline/gen/stages/emit_headers.py` 16:13 晚于本卡 claim 16:05:59，属并发卡写入；本卡未改 annotations、未跑 codegen/probe。