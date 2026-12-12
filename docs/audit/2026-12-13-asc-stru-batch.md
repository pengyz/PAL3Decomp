# `asc_`/`stru_` 伪名落地（#701）

- 执行时间：2026-12-13 03:5x–04:3x；写域：`data/annotations/globals.json`、本 doc、`data/status/`
- 干净树核对（落盘后）：`find pal3/src -name '*.cpp' | wc -l` = **231**；`probe_census.generated_at` = **2026-12-13T04:13:54**（231/231 ok、fail_own 0）

## 1. 实读口径

- 当前树全部 **31 条**：`asc_` 20 + `stru_` 11（卡面 25/38 为 12-12 旧口径，差额原因见 #704 doc §4）。
- 逐条判定与指令证据见 `docs/audit/2026-12-13-asc-stru-evidence.md` §2（本卡沿用同一清册，未重新分析）。

## 2. 本批落地

| 动作 | 条数 | 依据 |
|---|---|---|
| 删除 `globals.json` 中 `asc_` 条目 | **20** | 20 条在 decomp 全库整词引用 = 0（逐名 `re.findall` 计数）；删除后 `globals.h` 的 `extern char asc_` 20→**0**、总 extern 2396→**2376**、`globals.cpp` 中 `asc_` 定义 0 |
| `stru_` 父对象类型核对（不改） | **8** | 现注解已是 `gbVec3D`×3 / `gbMatrix4` / `PtrArray` / `CScreenModeNode` / `RoleSystem` / `gbVFileSystem`，与 #704 判定一致 |
| 表/虚表留证 | 2 | `stru_56AF80`、`stru_5706C`（`.rdata` 连续指针） |
| 待证留证 | 1 | `stru_D8C338`（decomp 无整词访问，缺父对象证据） |
| 单条留证 | 1 | `stru_60BDC8` 现 `DWORD`，decomp 无引用，不硬改 |

## 3. 前后计数（实跑 grep -c，不手填）

| 指标 | before（`/tmp/p700_ev/globals_0113.h`，01:13 干净树） | after（本卡落盘后） |
|---|---|---|
| `grep -c "extern char asc_" globals.h` | 20 | **0** |
| `grep -c "^extern " globals.h` | 2396 | **2376** |
| `globals.json` 条目数 | 2527 | **2507** |
| `grep -c stru_ globals.h` | 11 | 11（不动） |

## 4. 门禁

- `python3 pipeline/cli.py codegen all`：`S2 cpp: 231/231 ok | own-fail 0 | imported-only 0`（`/tmp/cg701.log:724`），census `2026-12-13T04:13:54`。
- 进程 `rc=1` 归因：probe 后的回归门仍以旧基线判「`s1:pal3/src/Misc/CPKTableU.h` 蒸发」（`/tmp/cg701.log:812`），S2 本身全绿；与本卡改动无关。
- `python3 pipeline/cli.py check --no-write`：`/tmp/check701.log:92` = `0 new errors, 8 warnings — PASS`。

## 5. 回退

- 注解备份 `/tmp/globals_before_701.json`（2527 条）；回退 = 覆盖回 `globals.json` 后重跑 `apply→export→codegen`。
- 本批未动 `byte_`/`dword_`/元素视图，未动 structs。

## 附：31 条判定表（与 #704 doc §2 同源）

| # | 名字 | VA | 判定 | 指令证据（地址: 反汇编） | 落地动作 |
|---|---|---|---|---|---|
| 1 | `asc_5C9190` | `0x5c9190` | string_head | `48d1a8:	68 90 91 5c 00       	push   0x5c9190` | 保留 `char[5]`，名字不动；串=`    ` |
| 2 | `asc_5D41EC` | `0x5d41ec` | string_head | `4bafe0:	bf ec 41 5d 00       	mov    edi,0x5d41ec` | 保留 `char[2]`，名字不动；串=`\` |
| 3 | `asc_5D4D44` | `0x5d4d44` | string_head | `4c133c:	b8 44 4d 5d 00       	mov    eax,0x5d4d44` | 保留 `char[17]`，名字不动；串=`始终面朝运动方向` |
| 4 | `asc_5D4D58` | `0x5d4d58` | string_head | `4c1334:	b8 58 4d 5d 00       	mov    eax,0x5d4d58` | 保留 `char[21]`，名字不动；串=`动作决定任务执行时间` |
| 5 | `asc_5D4D70` | `0x5d4d70` | string_head | `4c132c:	b8 70 4d 5d 00       	mov    eax,0x5d4d70` | 保留 `char[9]`，名字不动；串=`最后朝向` |
| 6 | `asc_5D4D88` | `0x5d4d88` | string_head | `4c131c:	b8 88 4d 5d 00       	mov    eax,0x5d4d88` | 保留 `char[9]`，名字不动；串=`使用目标` |
| 7 | `asc_5D4D94` | `0x5d4d94` | string_head | `4c1314:	b8 94 4d 5d 00       	mov    eax,0x5d4d94` | 保留 `char[9]`，名字不动；串=`右手武器` |
| 8 | `asc_5D4DA0` | `0x5d4da0` | string_head | `4c130c:	b8 a0 4d 5d 00       	mov    eax,0x5d4da0` | 保留 `char[9]`，名字不动；串=`左手武器` |
| 9 | `asc_5D8B80` | `0x5d8b80` | string_head | `4e9b53:	68 80 8b 5d 00       	push   0x5d8b80` | 保留 `char[2]`，名字不动；串=`x` |
| 10 | `asc_5D8C0C` | `0x5d8c0c` | string_head | `4eb52a:	c7 44 24 20 0c 8c 5d 	mov    DWORD PTR [esp+0x20],0x5d8c0c` | 保留 `char[5]`，名字不动；串=`名称` |
| 11 | `asc_5D8C14` | `0x5d8c14` | string_head | `4eb4c6:	c7 44 24 2c 14 8c 5d 	mov    DWORD PTR [esp+0x2c],0x5d8c14` | 保留 `char[9]`，名字不动；串=`第一组件` |
| 12 | `asc_5D8E20` | `0x5d8e20` | string_head | `4ed5f0:	c7 85 f4 02 00 00 20 	mov    DWORD PTR [ebp+0x2f4],0x5d8e20` | 保留 `char[14]`，名字不动；串=`??????/??????` |
| 13 | `asc_5D8E30` | `0x5d8e30` | string_head | `4ed5e4:	c7 85 f4 02 00 00 30 	mov    DWORD PTR [ebp+0x2f4],0x5d8e30` | 保留 `char[12]`，名字不动；串=`?????/?????` |
| 14 | `asc_5D8E3C` | `0x5d8e3c` | string_head | `4ed5d1:	c7 85 f4 02 00 00 3c 	mov    DWORD PTR [ebp+0x2f4],0x5d8e3c` | 保留 `char[10]`，名字不动；串=`????/????` |
| 15 | `asc_5D8E48` | `0x5d8e48` | string_head | `4ed5be:	c7 85 f4 02 00 00 48 	mov    DWORD PTR [ebp+0x2f4],0x5d8e48` | 保留 `char[8]`，名字不动；串=`???/???` |
| 16 | `asc_5DBA0C` | `0x5dba0c` | string_head | `504e9c:	68 0c ba 5d 00       	push   0x5dba0c` | 保留 `char[33]`，名字不动；串=`Couldn't open cb c` |
| 17 | `asc_5E2A38` | `0x5e2a38` | string_head | `5227e6:	68 38 2a 5e 00       	push   0x5e2a38` | 保留 `char[2]`，名字不动；串=`*` |
| 18 | `asc_5E2A3C` | `0x5e2a3c` | string_head | `522428:	68 3c 2a 5e 00       	push   0x5e2a3c` | 保留 `char[2]`，名字不动；串=`&` |
| 19 | `asc_5E9090` | `0x5e9090` | string_head | `52785b:	68 90 90 5e 00       	push   0x5e9090` | 保留 `char[9]`，名字不动；串=`        ` |
| 20 | `asc_5F9D04` | `0x5f9d04` | string_head | `532563:	68 04 9d 5f 00       	push   0x5f9d04` | 保留 `char[8]`，名字不动；串=`       ` |
| 21 | `stru_17A7B90` | `0x17a7b90` | parent_object / gbVec3D | `4d1623:	c7 05 90 7b 7a 01 00 	mov    DWORD PTR ds:0x17a7b90,0x0` | `type` 改为父类型（gbVec3D），名字/VA 不动 |
| 22 | `stru_17A7BA0` | `0x17a7ba0` | parent_object / gbVec3D | `4d15e2:	c7 05 a0 7b 7a 01 00 	mov    DWORD PTR ds:0x17a7ba0,0x0` | `type` 改为父类型（gbVec3D），名字/VA 不动 |
| 23 | `stru_17A7BB0` | `0x17a7bb0` | parent_object / gbVec3D | `4d15a1:	c7 05 b0 7b 7a 01 00 	mov    DWORD PTR ds:0x17a7bb0,0x3f800000` | `type` 改为父类型（gbVec3D），名字/VA 不动 |
| 24 | `stru_17AB828` | `0x17ab828` | parent_object / gbMatrix4 | `50a9c5:	b9 28 b8 7a 01       	mov    ecx,0x17ab828` | `type` 改为父类型（gbMatrix4），名字/VA 不动 |
| 25 | `stru_17B3EB0` | `0x17b3eb0` | parent_object / PtrArray | `53d15e:	b9 b0 3e 7b 01       	mov    ecx,0x17b3eb0` | `type` 改为父类型（PtrArray），名字/VA 不动 |
| 26 | `stru_17B3ED8` | `0x17b3ed8` | parent_object / CScreenModeNode | `53dade:	b9 d8 3e 7b 01       	mov    ecx,0x17b3ed8` | `type` 改为父类型（CScreenModeNode），名字/VA 不动 |
| 27 | `stru_56AF80` | `0x56af80` | vtable_or_ptr_table | `446175:	c7 06 80 af 56 00    	mov    DWORD PTR [esi],0x56af80` | 不改名/不改型；表指针序列，留证 |
| 28 | `stru_5706CC` | `0x5706cc` | vtable_or_ptr_table | `52543b:	c7 06 cc 06 57 00    	mov    DWORD PTR [esi],0x5706cc` | 不改名/不改型；表指针序列，留证 |
| 29 | `stru_60BDC8` | `0x60bdc8` | parent_object / gbVFileSystem | `401c40:	b9 c8 bd 60 00       	mov    ecx,0x60bdc8` | `type` 改为父类型（gbVFileSystem），名字/VA 不动 |
| 30 | `stru_C0A360` | `0xc0a360` | parent_object / RoleSystem | `40e7f0:	b9 60 a3 c0 00       	mov    ecx,0xc0a360` | `type` 改为父类型（RoleSystem），名字/VA 不动 |
| 31 | `stru_D8C338` | `0xd8c338` | unknown | `431d90:	b9 38 c3 d8 00       	mov    ecx,0xd8c338` | 留证不动；缺「谁是父对象」的证据 |
