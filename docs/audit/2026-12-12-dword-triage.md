# `dword_*` 719 条三分类（只读）

## §0 结论

扫描时 `globals.h` 唯一 `dword_*` 符号 **662** 条（任务卡面 719；`globals.h` 在 14:31 被并发改写，当前树只剩 662，详见 §1.1）。分类：
- `const_candidate`（有读、无任何直接写）：**8**
- `true_mutable`（存在直接写）：**408**
- `member_view`（落在已知全局对象/数组内）：**5**
- `unreferenced`（全库无直接读写；不能冒充 const）：**241**

三档之外的 `unreferenced` 是本次新增的诚实兜底：任务只给三档，但 241 条没有任何直接读，不能按「有读无写」写成 const；单列而不凑数。**无直接引用 ≠ 可删**：这些地址可能被 `asm`、函数指针表、IAT 或跨单元指针间接访问；后续 const 化一律不碰这一档。

## §1 人口与扫描口径

### §1.1 人口漂移

开工时 `grep -oE "\bdword_[A-Za-z0-9_]+" pal3/src/globals.h | sort -u | wc -l` = **719**，与卡面一致；14:31 共享树被他人 codegen 重写后 = **662**（57 个名字被改成语义名/移除）。JSON 以当前树 662 条为全量，并保留 719→662 的事实；不把已不存在的旧名硬塞回来。**719 与 662 不可比**：719 是开工时「导出合成机制仍在」的人口，662 是提交时「合成退役、globals 改由注解条目生成」的人口；57 条是在窗口期内被新注解改名或随合成入口移除，不是本卡漏扫。

### §1.2 读写判定

全库扫描 `data/status/_disasm_cache.txt`（471K 行）所有指令。只把 `ds:0xVA`、`[0xVA]`、`[0xVA+index]` 当直接访问；`[reg+0xVA]` 是结构内偏移，不计全局。`lea`/`mov reg,0xVA` 只记 address-taken，不记读。写判定看目的操作数：`mov [VA],…`、`add/sub/and/or/inc/dec`、`fstp/fst/fistp/fist [VA]`、`pop [VA]`；`cmp/test/push/call/fld` 只读。

### §1.3 复跑
```bash
python3 - <<'PY'
import re,json,subprocess
# 人口
print(subprocess.check_output("grep -oE '\\bdword_[A-Za-z0-9_]+' pal3/src/globals.h | sort -u | wc -l",shell=True,text=True))
PY
```
完整分类逻辑见 `data/status/dword_triage.json` 的 `_meta.scan_scope`；读/写/取址三条判据在上节写死，未用启发式函数名。

## §2 三档与未引用计数

| 分类 | 条数 | 判据 |
|---|---:|---|

| const_candidate | 8 | 有直接读；直接写=0；不排除 address-taken（单列风险） |
| true_mutable | 408 | 至少一条直接写指令 |
| member_view | 5 | VA 落在已知全局对象/数组区间内 |
| unreferenced | 241 | 全库无直接读/写；不是 const 证据 |

## §3 前 100 条明细

| # | VA | name | class | reads | writes | evidence |
|---:|---|---|---|---:|---:|---|

| 1 | 0x01000000 | `dword_1000000` | `unreferenced` | 0 | 0 | no direct refs; address_taken=0 |
| 2 | 0x017A89C8 | `dword_17A89C8` | `true_mutable` | 0 | 1 | write 0x4d7004 `mov    ds:0x17a89c8,eax`; reads=0 |
| 3 | 0x017A89CC | `dword_17A89CC` | `true_mutable` | 0 | 1 | write 0x4d7017 `mov    DWORD PTR ds:0x17a89cc,ecx`; reads=0 |
| 4 | 0x017A89D0 | `dword_17A89D0` | `true_mutable` | 0 | 1 | write 0x4d701d `mov    DWORD PTR ds:0x17a89d0,edx`; reads=0 |
| 5 | 0x017A89D4 | `dword_17A89D4` | `true_mutable` | 0 | 1 | write 0x4d7023 `mov    ds:0x17a89d4,eax`; reads=0 |
| 6 | 0x017A89D8 | `dword_17A89D8` | `true_mutable` | 0 | 1 | write 0x4d7054 `mov    ds:0x17a89d8,eax`; reads=0 |
| 7 | 0x017A89DC | `dword_17A89DC` | `true_mutable` | 0 | 1 | write 0x4d7067 `mov    DWORD PTR ds:0x17a89dc,ecx`; reads=0 |
| 8 | 0x017A89E0 | `dword_17A89E0` | `true_mutable` | 0 | 1 | write 0x4d706d `mov    DWORD PTR ds:0x17a89e0,edx`; reads=0 |
| 9 | 0x017A89E4 | `dword_17A89E4` | `true_mutable` | 0 | 1 | write 0x4d7073 `mov    ds:0x17a89e4,eax`; reads=0 |
| 10 | 0x017A8E6C | `dword_17A8E6C` | `true_mutable` | 0 | 1 | write 0x4db285 `mov    ds:0x17a8e6c,eax`; reads=0 |
| 11 | 0x017A8E74 | `dword_17A8E74` | `true_mutable` | 0 | 1 | write 0x4db2d4 `mov    ds:0x17a8e74,eax`; reads=0 |
| 12 | 0x017A8E78 | `dword_17A8E78` | `true_mutable` | 0 | 1 | write 0x4db2e7 `mov    DWORD PTR ds:0x17a8e78,ecx`; reads=0 |
| 13 | 0x017A8E7C | `dword_17A8E7C` | `true_mutable` | 0 | 1 | write 0x4db2ed `mov    DWORD PTR ds:0x17a8e7c,edx`; reads=0 |
| 14 | 0x017A8E80 | `dword_17A8E80` | `true_mutable` | 0 | 1 | write 0x4db2f3 `mov    ds:0x17a8e80,eax`; reads=0 |
| 15 | 0x017A8E84 | `dword_17A8E84` | `true_mutable` | 0 | 1 | write 0x4db324 `mov    ds:0x17a8e84,eax`; reads=0 |
| 16 | 0x017A8E88 | `dword_17A8E88` | `true_mutable` | 0 | 1 | write 0x4db337 `mov    DWORD PTR ds:0x17a8e88,ecx`; reads=0 |
| 17 | 0x017A8E8C | `dword_17A8E8C` | `true_mutable` | 0 | 1 | write 0x4db33d `mov    DWORD PTR ds:0x17a8e8c,edx`; reads=0 |
| 18 | 0x017A8E90 | `dword_17A8E90` | `true_mutable` | 0 | 1 | write 0x4db343 `mov    ds:0x17a8e90,eax`; reads=0 |
| 19 | 0x017A8E94 | `dword_17A8E94` | `true_mutable` | 0 | 1 | write 0x4db376 `mov    ds:0x17a8e94,eax`; reads=0 |
| 20 | 0x017A8E98 | `dword_17A8E98` | `true_mutable` | 0 | 1 | write 0x4db389 `mov    DWORD PTR ds:0x17a8e98,ecx`; reads=0 |
| 21 | 0x017A8E9C | `dword_17A8E9C` | `true_mutable` | 0 | 1 | write 0x4db38f `mov    DWORD PTR ds:0x17a8e9c,edx`; reads=0 |
| 22 | 0x017A8EA0 | `dword_17A8EA0` | `true_mutable` | 0 | 1 | write 0x4db395 `mov    ds:0x17a8ea0,eax`; reads=0 |
| 23 | 0x017A8EA4 | `dword_17A8EA4` | `true_mutable` | 0 | 1 | write 0x4db3c4 `mov    ds:0x17a8ea4,eax`; reads=0 |
| 24 | 0x017A8EA8 | `dword_17A8EA8` | `true_mutable` | 0 | 1 | write 0x4db3d7 `mov    DWORD PTR ds:0x17a8ea8,ecx`; reads=0 |
| 25 | 0x017A8EAC | `dword_17A8EAC` | `true_mutable` | 0 | 1 | write 0x4db3dd `mov    DWORD PTR ds:0x17a8eac,edx`; reads=0 |
| 26 | 0x017A8EB0 | `dword_17A8EB0` | `true_mutable` | 0 | 1 | write 0x4db3e3 `mov    ds:0x17a8eb0,eax`; reads=0 |
| 27 | 0x017A8EB4 | `dword_17A8EB4` | `true_mutable` | 0 | 1 | write 0x4db414 `mov    ds:0x17a8eb4,eax`; reads=0 |
| 28 | 0x017A8EB8 | `dword_17A8EB8` | `true_mutable` | 0 | 1 | write 0x4db427 `mov    DWORD PTR ds:0x17a8eb8,ecx`; reads=0 |
| 29 | 0x017A8EBC | `dword_17A8EBC` | `true_mutable` | 0 | 1 | write 0x4db42d `mov    DWORD PTR ds:0x17a8ebc,edx`; reads=0 |
| 30 | 0x017A8EC0 | `dword_17A8EC0` | `true_mutable` | 0 | 1 | write 0x4db433 `mov    ds:0x17a8ec0,eax`; reads=0 |
| 31 | 0x017A8EC4 | `dword_17A8EC4` | `true_mutable` | 0 | 1 | write 0x4db464 `mov    ds:0x17a8ec4,eax`; reads=0 |
| 32 | 0x017A8EC8 | `dword_17A8EC8` | `true_mutable` | 0 | 1 | write 0x4db477 `mov    DWORD PTR ds:0x17a8ec8,ecx`; reads=0 |
| 33 | 0x017A8ECC | `dword_17A8ECC` | `true_mutable` | 0 | 1 | write 0x4db47d `mov    DWORD PTR ds:0x17a8ecc,edx`; reads=0 |
| 34 | 0x017A8ED0 | `dword_17A8ED0` | `true_mutable` | 0 | 1 | write 0x4db483 `mov    ds:0x17a8ed0,eax`; reads=0 |
| 35 | 0x017A8EDC | `dword_17A8EDC` | `true_mutable` | 1 | 1 | write 0x4de4b3 `mov    ds:0x17a8edc,eax`; reads=1 |
| 36 | 0x017AA808 | `dword_17AA808` | `true_mutable` | 0 | 1 | write 0x4ec4c4 `mov    ds:0x17aa808,eax`; reads=0 |
| 37 | 0x017AA818 | `dword_17AA818` | `true_mutable` | 0 | 1 | write 0x4ec514 `mov    ds:0x17aa818,eax`; reads=0 |
| 38 | 0x017AA828 | `dword_17AA828` | `true_mutable` | 0 | 1 | write 0x4ec566 `mov    ds:0x17aa828,eax`; reads=0 |
| 39 | 0x017AA838 | `dword_17AA838` | `true_mutable` | 0 | 1 | write 0x4ec5b4 `mov    ds:0x17aa838,eax`; reads=0 |
| 40 | 0x017AA848 | `dword_17AA848` | `true_mutable` | 0 | 1 | write 0x4ec604 `mov    ds:0x17aa848,eax`; reads=0 |
| 41 | 0x017AA858 | `dword_17AA858` | `true_mutable` | 0 | 1 | write 0x4ec654 `mov    ds:0x17aa858,eax`; reads=0 |
| 42 | 0x017AA914 | `dword_17AA914` | `true_mutable` | 0 | 2 | write 0x4fed0c `mov    DWORD PTR ds:0x17aa914,0x0`; reads=0 |
| 43 | 0x017AA918 | `dword_17AA918` | `true_mutable` | 0 | 1 | write 0x4fed16 `mov    DWORD PTR ds:0x17aa918,0x0`; reads=0 |
| 44 | 0x017AAA20 | `dword_17AAA20` | `true_mutable` | 0 | 1 | write 0x4fd3ec `mov    DWORD PTR ds:0x17aaa20,0x0`; reads=0 |
| 45 | 0x017AAA24 | `dword_17AAA24` | `true_mutable` | 0 | 1 | write 0x4fd3fc `mov    DWORD PTR ds:0x17aaa24,0x0`; reads=0 |
| 46 | 0x017AAA28 | `dword_17AAA28` | `true_mutable` | 0 | 1 | write 0x4fd406 `mov    DWORD PTR ds:0x17aaa28,0x0`; reads=0 |
| 47 | 0x017AB9B8 | `dword_17AB9B8` | `true_mutable` | 0 | 1 | write 0x509bac `mov    DWORD PTR ds:0x17ab9b8,0x0`; reads=0 |
| 48 | 0x017AB9BC | `dword_17AB9BC` | `true_mutable` | 0 | 1 | write 0x509bbc `mov    DWORD PTR ds:0x17ab9bc,0x3f800000`; reads=0 |
| 49 | 0x017AB9C0 | `dword_17AB9C0` | `true_mutable` | 0 | 1 | write 0x509bc6 `mov    DWORD PTR ds:0x17ab9c0,0x0`; reads=0 |
| 50 | 0x017AB9C8 | `dword_17AB9C8` | `const_candidate` | 1 | 0 | read 0x509b07 `cmp    DWORD PTR ds:0x17ab9c8,0x1`; writes=0; address_taken=1 |
| 51 | 0x017AB9CC | `dword_17AB9CC` | `const_candidate` | 1 | 0 | read 0x509b10 `mov    edx,DWORD PTR ds:0x17ab9cc`; writes=0; address_taken=0 |
| 52 | 0x017AD59C | `dword_17AD59C` | `true_mutable` | 0 | 1 | write 0x51d6e5 `mov    ds:0x17ad59c,eax`; reads=0 |
| 53 | 0x017AD5C8 | `dword_17AD5C8` | `unreferenced` | 0 | 0 | no direct refs; address_taken=4 |
| 54 | 0x017AD5CC | `dword_17AD5CC` | `unreferenced` | 0 | 0 | no direct refs; address_taken=4 |
| 55 | 0x017AF5A8 | `dword_17AF5A8` | `true_mutable` | 1 | 1 | write 0x5300f7 `mov    DWORD PTR ds:0x17af5a8,0x0`; reads=1 |
| 56 | 0x017AF5AC | `dword_17AF5AC` | `true_mutable` | 1 | 1 | write 0x530107 `mov    DWORD PTR ds:0x17af5ac,0x3f800000`; reads=1 |
| 57 | 0x017AF5B0 | `dword_17AF5B0` | `true_mutable` | 1 | 1 | write 0x530111 `mov    DWORD PTR ds:0x17af5b0,0x0`; reads=1 |
| 58 | 0x017AF5B8 | `dword_17AF5B8` | `true_mutable` | 1 | 1 | write 0x530056 `mov    DWORD PTR ds:0x17af5b8,0x0`; reads=1 |
| 59 | 0x017AF5BC | `dword_17AF5BC` | `true_mutable` | 1 | 1 | write 0x530066 `mov    DWORD PTR ds:0x17af5bc,0x0`; reads=1 |
| 60 | 0x017AF5C0 | `dword_17AF5C0` | `true_mutable` | 1 | 1 | write 0x530070 `mov    DWORD PTR ds:0x17af5c0,0x3f800000`; reads=1 |
| 61 | 0x017AFAE8 | `dword_17AFAE8` | `true_mutable` | 1 | 1 | write 0x531587 `mov    DWORD PTR ds:0x17afae8,0x0`; reads=1 |
| 62 | 0x017AFAEC | `dword_17AFAEC` | `true_mutable` | 1 | 1 | write 0x531597 `mov    DWORD PTR ds:0x17afaec,0x3f800000`; reads=1 |
| 63 | 0x017AFAF0 | `dword_17AFAF0` | `true_mutable` | 1 | 1 | write 0x5315a1 `mov    DWORD PTR ds:0x17afaf0,0x0`; reads=1 |
| 64 | 0x017AFAF8 | `dword_17AFAF8` | `true_mutable` | 1 | 1 | write 0x5314e8 `mov    DWORD PTR ds:0x17afaf8,0x0`; reads=1 |
| 65 | 0x017AFAFC | `dword_17AFAFC` | `true_mutable` | 1 | 1 | write 0x5314f8 `mov    DWORD PTR ds:0x17afafc,0x0`; reads=1 |
| 66 | 0x017AFB00 | `dword_17AFB00` | `true_mutable` | 1 | 1 | write 0x531502 `mov    DWORD PTR ds:0x17afb00,0x3f800000`; reads=1 |
| 67 | 0x01895040 | `dword_1895040` | `true_mutable` | 0 | 1 | write 0x53fed7 `mov    ds:0x1895040,eax`; reads=0 |
| 68 | 0x01895044 | `dword_1895044` | `true_mutable` | 0 | 1 | write 0x53feed `mov    ds:0x1895044,eax`; reads=0 |
| 69 | 0x01895328 | `dword_1895328` | `const_candidate` | 3 | 0 | read 0x552f29 `cmp    DWORD PTR ds:0x1895328,0x0`; writes=0; address_taken=0 |
| 70 | 0x018953B8 | `dword_18953B8` | `const_candidate` | 6 | 0 | read 0x5585a0 `mov    eax,ds:0x18953b8`; writes=0; address_taken=0 |
| 71 | 0x0189555C | `dword_189555C` | `true_mutable` | 1 | 1 | write 0x4c5ebe `fistp  DWORD PTR ds:0x189555c`; read 0x4c5ec4 `mov ecx,DWORD PTR ds:0x189555c` |
| 72 | 0x005D88C8 | `dword_5D88C8` | `unreferenced` | 0 | 0 | no direct refs; address_taken=2 |
| 73 | 0x005D88D4 | `dword_5D88D4` | `unreferenced` | 0 | 0 | no direct refs; address_taken=2 |
| 74 | 0x005D88E0 | `dword_5D88E0` | `unreferenced` | 0 | 0 | no direct refs; address_taken=2 |
| 75 | 0x005D8950 | `dword_5D8950` | `unreferenced` | 0 | 0 | no direct refs; address_taken=1 |
| 76 | 0x005D8954 | `dword_5D8954` | `unreferenced` | 0 | 0 | no direct refs; address_taken=1 |
| 77 | 0x005D8958 | `dword_5D8958` | `unreferenced` | 0 | 0 | no direct refs; address_taken=1 |
| 78 | 0x005D895C | `dword_5D895C` | `unreferenced` | 0 | 0 | no direct refs; address_taken=1 |
| 79 | 0x005D8960 | `dword_5D8960` | `unreferenced` | 0 | 0 | no direct refs; address_taken=1 |
| 80 | 0x005D8964 | `dword_5D8964` | `unreferenced` | 0 | 0 | no direct refs; address_taken=1 |
| 81 | 0x005D8A40 | `dword_5D8A40` | `unreferenced` | 0 | 0 | no direct refs; address_taken=1 |
| 82 | 0x005D8A48 | `dword_5D8A48` | `unreferenced` | 0 | 0 | no direct refs; address_taken=1 |
| 83 | 0x005D8A50 | `dword_5D8A50` | `unreferenced` | 0 | 0 | no direct refs; address_taken=1 |
| 84 | 0x005D8A5C | `dword_5D8A5C` | `unreferenced` | 0 | 0 | no direct refs; address_taken=1 |
| 85 | 0x005D8A64 | `dword_5D8A64` | `unreferenced` | 0 | 0 | no direct refs; address_taken=1 |
| 86 | 0x005D8B00 | `dword_5D8B00` | `unreferenced` | 0 | 0 | no direct refs; address_taken=1 |
| 87 | 0x005D8B0C | `dword_5D8B0C` | `unreferenced` | 0 | 0 | no direct refs; address_taken=3 |
| 88 | 0x005D8C04 | `dword_5D8C04` | `unreferenced` | 0 | 0 | no direct refs; address_taken=1 |
| 89 | 0x005D8C08 | `dword_5D8C08` | `unreferenced` | 0 | 0 | no direct refs; address_taken=1 |
| 90 | 0x00800000 | `dword_800000` | `unreferenced` | 0 | 0 | no direct refs; address_taken=3 |
| 91 | 0x00A00234 | `dword_A00234` | `unreferenced` | 0 | 0 | no direct refs; address_taken=1 |
| 92 | 0x00A00500 | `dword_A00500` | `unreferenced` | 0 | 0 | no direct refs; address_taken=4 |
| 93 | 0x00A00510 | `dword_A00510` | `unreferenced` | 0 | 0 | no direct refs; address_taken=3 |
| 94 | 0x00A00710 | `dword_A00710` | `unreferenced` | 0 | 0 | no direct refs; address_taken=1 |
| 95 | 0x00A00B08 | `dword_A00B08` | `unreferenced` | 0 | 0 | no direct refs; address_taken=1 |
| 96 | 0x00A01B01 | `dword_A01B01` | `unreferenced` | 0 | 0 | no direct refs; address_taken=1 |
| 97 | 0x00A01B05 | `dword_A01B05` | `unreferenced` | 0 | 0 | no direct refs; address_taken=1 |
| 98 | 0x00A01B09 | `dword_A01B09` | `unreferenced` | 0 | 0 | no direct refs; address_taken=1 |
| 99 | 0x00A01B10 | `dword_A01B10` | `unreferenced` | 0 | 0 | no direct refs; address_taken=1 |
| 100 | 0x00A01B14 | `dword_A01B14` | `unreferenced` | 0 | 0 | no direct refs; address_taken=1 |

## §4 每档样例（地址+字节+函数）

### const 候选

- `dword_17AB9C8` `0x017AB9C8`：0x00509B07: `83 3d c8 b9 7a 01 01` `cmp    DWORD PTR ds:0x17ab9c8,0x1` — CCBStage (unnamed) @0x005099A0；另有 `0x509AF4 push 0x17ab9c8`，地址已外传，标 const 前须看 callee。

- `dword_17AB9CC` `0x017AB9CC`：0x00509B10: `8b 15 cc b9 7a 01` `mov    edx,DWORD PTR ds:0x17ab9cc` — CCBStage (unnamed) @0x005099A0

- `dword_1895328` `0x01895328`：0x00552F29: `83 3d 28 53 89 01 00` `cmp    DWORD PTR ds:0x1895328,0x0` — unattributed (no function_identity row)

### 真可变

- `dword_17A89C8` `0x017A89C8`：0x004D7004: `a3 c8 89 7a 01` `mov    ds:0x17a89c8,eax` — CCBAI (unnamed) @0x004D6FF0

- `dword_17A89CC` `0x017A89CC`：0x004D7017: `89 0d cc 89 7a 01` `mov    DWORD PTR ds:0x17a89cc,ecx` — CCBAI (unnamed) @0x004D6FF0

- `dword_17A89D0` `0x017A89D0`：0x004D701D: `89 15 d0 89 7a 01` `mov    DWORD PTR ds:0x17a89d0,edx` — CCBAI (unnamed) @0x004D6FF0

### 成员视图

- `dword_C10CCC` `0x00C10CCC`：0x0040908F: `89 1d cc 0c c1 00` `mov    DWORD PTR ds:0xc10ccc,ebx` — PAL3 (unnamed) @0x00408FD0

- `dword_C10D50` `0x00C10D50`：0x004145CE: `89 0d 50 0d c1 00` `mov    DWORD PTR ds:0xc10d50,ecx` — RoleSystem (unnamed) @0x00414350

- `dword_C10D88` `0x00C10D88`：0x00412429: `c7 05 88 0d c1 00 00` `mov    DWORD PTR ds:0xc10d88,0x0` — RoleSystem (unnamed) @0x00412400

- `dword_C1109C` `0x00C1109C`：0x00411765: `a3 9c 10 c1 00` `mov    ds:0xc1109c,eax` — unattributed (no function_identity row)

- `dword_C11760` `0x00C11760`：in `UIManager(0x95C ctor 槽循环)` (reality.in_obj); reads=2 writes=0

### 未引用（补充档）

- `dword_1000000` `0x01000000`：无直接引用；见 §1.2 扫描范围

- `dword_17AD5C8` `0x017AD5C8`：无直接引用；见 §1.2 扫描范围

- `dword_17AD5CC` `0x017AD5CC`：无直接引用；见 §1.2 扫描范围

## §5 `dword_` 三类真实归属：两个反例

`dword_` 名字只说明符号落在 4 字节对齐地址，不保证是独立全局。真实归属至少有三类：独立全局 / 结构体成员 / 数组元素。下面两条都是「看起来像 const 全局、实际不能按独立全局标 const」的实例，也是 A-3 后续判据样例。

### §5.1 `dword_C10D88`：对象内部成员，且有直接写

`global_reality_report` 标 `in_obj=g_palScript(2176=PalScript.binary_size)`；不是独立 dword。写指令原文：`0x00412429: c7 05 88 0d c1 00 00 00 00 00` = `mov DWORD PTR ds:0xc10d88,0x0`，所在函数 `RoleSystem`（identity；见 §4）。另有 `0x004124A5 push 0xc10d88` 把地址交给指针写路径。⇒ 看起来是全局变量，实际是 `g_palScript` 的成员，不能标 const。

### §5.2 `dword_C057EC`：数组元素，读写都通过数组基址

`global_reality_report` 标 `in_obj=g_RoleSlotBuf(1408x5 序列化闭合)`。读：`0x0052D3EA: da 05 ec 57 c0 00` = `fiadd DWORD PTR ds:0xc057ec`；写：`0x0052D417: a3 ec 57 c0 00` = `mov ds:0xc057ec,eax`。它属于 `RoleSlot` 数组元素，不是独立全局；标 const 会破坏数组语义。

## §6 未覆盖/限制
- `member_view` 中 `dword_C11760` 的成员归属来自 `global_reality_report.in_obj = "UIManager(0x95C ctor 槽循环)"`；同时可对照 `g_UIManager.va=0xC11758`、但其 size 未闭合，故本卡只把 `reality.in_obj` 作为成员证据，不拿它反推 size。
- `data/annotations/globals.json` 的 mtime 15:23:43 晚于本卡 claim 15:17:22，是并发卡写入；本卡未写 `annotations/`，`git status` 的 `M globals.json` 不归本卡。

- 只覆盖直接绝对寻址；寄存器基址 + disp、结构体内偏移和跨函数指针写不在“直接写”计数内，`const_candidate` 的 evidence 已额外记 `address_taken`，标 const 前必须看。
- `member_view` 依赖 `globals_census.size_bytes` 与 `global_reality_report.in_obj`；没有已知对象区间的条目不会硬判成员。
- 本卡只读：未改 `data/annotations/`、未跑 codegen/probe；所有读数是当前 `globals.h` 与 `_disasm_cache.txt` 的时点快照。
