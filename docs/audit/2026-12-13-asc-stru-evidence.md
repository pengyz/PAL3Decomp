# `asc_` / `stru_` 定谳清册（doc-only，#704）

- 生成：2026-12-13 03:3x（只读）；数据源：`pal3/src/globals.h` extern + `data/annotations/globals.json` + `original/PAL3.exe` 字节 + `data/status/_disasm_cache.txt` + `asm/pal3/decomp`
- 干净树核对：`find pal3/src -name '*.cpp' | wc -l` = **231**；`probe_census.generated_at` = **2026-12-13T01:30:59**（231/231 ok）；无 pipeline 进程
- 实读口径：`asc_` 20 + `stru_` 11 = **31 条**（当前树全部；与卡面 25/38 的差额见 §4，按实读交、不凑数）

## 1. 判定计数

| 前缀 | 判定 | 条数 |
|---|---|---|
| `asc_` | string_head | 20 |
| `stru_` | parent_object | 8 |
| `stru_` | unknown | 1 |
| `stru_` | vtable_or_ptr_table | 2 |

## 2. 逐条定谳（判定 / 指令证据 / 落地动作 / 目标文件）

| # | 名字 | VA | 判定 | 指令证据（地址: 反汇编） | 落地动作 | 目标文件/字段 |
|---|---|---|---|---|---|---|
| 1 | `asc_5C9190` | `0x5c9190` | string_head | `48d1a8:	68 90 91 5c 00       	push   0x5c9190` | 保留 `char[5]`，名字不动；串=`    ` | data/annotations/globals.json → type |
| 2 | `asc_5D41EC` | `0x5d41ec` | string_head | `4bafe0:	bf ec 41 5d 00       	mov    edi,0x5d41ec` | 保留 `char[2]`，名字不动；串=`\` | data/annotations/globals.json → type |
| 3 | `asc_5D4D44` | `0x5d4d44` | string_head | `4c133c:	b8 44 4d 5d 00       	mov    eax,0x5d4d44` | 保留 `char[17]`，名字不动；串=`始终面朝运动方向` | data/annotations/globals.json → type |
| 4 | `asc_5D4D58` | `0x5d4d58` | string_head | `4c1334:	b8 58 4d 5d 00       	mov    eax,0x5d4d58` | 保留 `char[21]`，名字不动；串=`动作决定任务执行时间` | data/annotations/globals.json → type |
| 5 | `asc_5D4D70` | `0x5d4d70` | string_head | `4c132c:	b8 70 4d 5d 00       	mov    eax,0x5d4d70` | 保留 `char[9]`，名字不动；串=`最后朝向` | data/annotations/globals.json → type |
| 6 | `asc_5D4D88` | `0x5d4d88` | string_head | `4c131c:	b8 88 4d 5d 00       	mov    eax,0x5d4d88` | 保留 `char[9]`，名字不动；串=`使用目标` | data/annotations/globals.json → type |
| 7 | `asc_5D4D94` | `0x5d4d94` | string_head | `4c1314:	b8 94 4d 5d 00       	mov    eax,0x5d4d94` | 保留 `char[9]`，名字不动；串=`右手武器` | data/annotations/globals.json → type |
| 8 | `asc_5D4DA0` | `0x5d4da0` | string_head | `4c130c:	b8 a0 4d 5d 00       	mov    eax,0x5d4da0` | 保留 `char[9]`，名字不动；串=`左手武器` | data/annotations/globals.json → type |
| 9 | `asc_5D8B80` | `0x5d8b80` | string_head | `4e9b53:	68 80 8b 5d 00       	push   0x5d8b80` | 保留 `char[2]`，名字不动；串=`x` | data/annotations/globals.json → type |
| 10 | `asc_5D8C0C` | `0x5d8c0c` | string_head | `4eb52a:	c7 44 24 20 0c 8c 5d 	mov    DWORD PTR [esp+0x20],0x5d8c0c` | 保留 `char[5]`，名字不动；串=`名称` | data/annotations/globals.json → type |
| 11 | `asc_5D8C14` | `0x5d8c14` | string_head | `4eb4c6:	c7 44 24 2c 14 8c 5d 	mov    DWORD PTR [esp+0x2c],0x5d8c14` | 保留 `char[9]`，名字不动；串=`第一组件` | data/annotations/globals.json → type |
| 12 | `asc_5D8E20` | `0x5d8e20` | string_head | `4ed5f0:	c7 85 f4 02 00 00 20 	mov    DWORD PTR [ebp+0x2f4],0x5d8e20` | 保留 `char[14]`，名字不动；串=`??????/??????` | data/annotations/globals.json → type |
| 13 | `asc_5D8E30` | `0x5d8e30` | string_head | `4ed5e4:	c7 85 f4 02 00 00 30 	mov    DWORD PTR [ebp+0x2f4],0x5d8e30` | 保留 `char[12]`，名字不动；串=`?????/?????` | data/annotations/globals.json → type |
| 14 | `asc_5D8E3C` | `0x5d8e3c` | string_head | `4ed5d1:	c7 85 f4 02 00 00 3c 	mov    DWORD PTR [ebp+0x2f4],0x5d8e3c` | 保留 `char[10]`，名字不动；串=`????/????` | data/annotations/globals.json → type |
| 15 | `asc_5D8E48` | `0x5d8e48` | string_head | `4ed5be:	c7 85 f4 02 00 00 48 	mov    DWORD PTR [ebp+0x2f4],0x5d8e48` | 保留 `char[8]`，名字不动；串=`???/???` | data/annotations/globals.json → type |
| 16 | `asc_5DBA0C` | `0x5dba0c` | string_head | `504e9c:	68 0c ba 5d 00       	push   0x5dba0c` | 保留 `char[33]`，名字不动；串=`Couldn't open cb c` | data/annotations/globals.json → type |
| 17 | `asc_5E2A38` | `0x5e2a38` | string_head | `5227e6:	68 38 2a 5e 00       	push   0x5e2a38` | 保留 `char[2]`，名字不动；串=`*` | data/annotations/globals.json → type |
| 18 | `asc_5E2A3C` | `0x5e2a3c` | string_head | `522428:	68 3c 2a 5e 00       	push   0x5e2a3c` | 保留 `char[2]`，名字不动；串=`&` | data/annotations/globals.json → type |
| 19 | `asc_5E9090` | `0x5e9090` | string_head | `52785b:	68 90 90 5e 00       	push   0x5e9090` | 保留 `char[9]`，名字不动；串=`        ` | data/annotations/globals.json → type |
| 20 | `asc_5F9D04` | `0x5f9d04` | string_head | `532563:	68 04 9d 5f 00       	push   0x5f9d04` | 保留 `char[8]`，名字不动；串=`       ` | data/annotations/globals.json → type |
| 21 | `stru_17A7B90` | `0x17a7b90` | parent_object / gbVec3D | `4d1623:	c7 05 90 7b 7a 01 00 	mov    DWORD PTR ds:0x17a7b90,0x0` | `type` 改为父类型（gbVec3D），名字/VA 不动 | data/annotations/globals.json → 该 VA 的 type |
| 22 | `stru_17A7BA0` | `0x17a7ba0` | parent_object / gbVec3D | `4d15e2:	c7 05 a0 7b 7a 01 00 	mov    DWORD PTR ds:0x17a7ba0,0x0` | `type` 改为父类型（gbVec3D），名字/VA 不动 | data/annotations/globals.json → 该 VA 的 type |
| 23 | `stru_17A7BB0` | `0x17a7bb0` | parent_object / gbVec3D | `4d15a1:	c7 05 b0 7b 7a 01 00 	mov    DWORD PTR ds:0x17a7bb0,0x3f800000` | `type` 改为父类型（gbVec3D），名字/VA 不动 | data/annotations/globals.json → 该 VA 的 type |
| 24 | `stru_17AB828` | `0x17ab828` | parent_object / gbMatrix4 | `50a9c5:	b9 28 b8 7a 01       	mov    ecx,0x17ab828` | `type` 改为父类型（gbMatrix4），名字/VA 不动 | data/annotations/globals.json → 该 VA 的 type |
| 25 | `stru_17B3EB0` | `0x17b3eb0` | parent_object / PtrArray | `53d15e:	b9 b0 3e 7b 01       	mov    ecx,0x17b3eb0` | `type` 改为父类型（PtrArray），名字/VA 不动 | data/annotations/globals.json → 该 VA 的 type |
| 26 | `stru_17B3ED8` | `0x17b3ed8` | parent_object / CScreenModeNode | `53dade:	b9 d8 3e 7b 01       	mov    ecx,0x17b3ed8` | `type` 改为父类型（CScreenModeNode），名字/VA 不动 | data/annotations/globals.json → 该 VA 的 type |
| 27 | `stru_56AF80` | `0x56af80` | vtable_or_ptr_table | `446175:	c7 06 80 af 56 00    	mov    DWORD PTR [esi],0x56af80` | 不改名/不改型；表指针序列，留证 | —（只读留证） |
| 28 | `stru_5706CC` | `0x5706cc` | vtable_or_ptr_table | `52543b:	c7 06 cc 06 57 00    	mov    DWORD PTR [esi],0x5706cc` | 不改名/不改型；表指针序列，留证 | —（只读留证） |
| 29 | `stru_60BDC8` | `0x60bdc8` | parent_object / gbVFileSystem | `401c40:	b9 c8 bd 60 00       	mov    ecx,0x60bdc8` | `type` 改为父类型（gbVFileSystem），名字/VA 不动 | data/annotations/globals.json → 该 VA 的 type |
| 30 | `stru_C0A360` | `0xc0a360` | parent_object / RoleSystem | `40e7f0:	b9 60 a3 c0 00       	mov    ecx,0xc0a360` | `type` 改为父类型（RoleSystem），名字/VA 不动 | data/annotations/globals.json → 该 VA 的 type |
| 31 | `stru_D8C338` | `0xd8c338` | unknown | `431d90:	b9 38 c3 d8 00       	mov    ecx,0xd8c338` | 留证不动；缺「谁是父对象」的证据 | —（缺证：无整词访问） |

## 3. 落地工作量

| 类别 | 条数 | 说明 |
|---|---|---|
| 可立即落（只需改注解 type / 补 `char[N]`） | **28** | 20 条 asc_ 串首 + 8 条 stru_ 父对象 |
| 表/虚表留证（不动） | 2 | `stru_56AF80`、`stru_5706C`（`.rdata` 连续指针） |
| 待证（缺证据，不动） | 1 | `stru_D8C338`：decomp 无整词访问，缺父对象证据 |

## 4. 与卡面 25/38 的漂移

- 当前树全部 31 条已逐条覆盖：`asc_` 20 + `stru_` 11。卡面 25/38 是更早的口径（12-12 日间），差额来自 12-12 全天的改名/下沉/迁池批次（例如 `stru_` 多数已并入父对象、`asc_` 部分已迁 `literal_pool` 后不再以全局名出现）。
- 本清册不按卡面凑数：列表 = 当前树 `globals.h` 与 `globals.json` 的全部前缀名（命令见 §5）。若 QA 需要 25/38 的旧名单，请给出当时的快照文件，我按名单补判定。

## 5. 复现命令

```bash
python3 - <<'EOF'
import re,json,collections
h=open('pal3/src/globals.h',encoding='utf-8').read()
names=sorted(set(re.findall(r'\b(?:asc|stru)_[A-Za-z0-9_]+',h)))
print(len(names),collections.Counter(n.split('_')[0] for n in names))
EOF
```
