# 物件类型回填：199→245 条「指向对象」伪名目标类型定谳（#675）

> 只读分析。产出 `data/status/object_type_backfill.json` 与本文件；未改 annotations / pipeline / pal3/src。

## 0 结论（先看）

- 卡面 **199 已由洞渊 seq4 书面撤回**：199 是旧 A-3 计划 `SMV22+疑似177` 手加，不是可复算谓词；本卡按 seq4 的 **245** 立人口（`off_/dword_/unk_` + 首4字节合法 VA + 目标落 `.data`）。
- 首 60 条（VA 升序）逐条：**58 条字符串指针 + 2 条表/数据基址；对象 0、函数 0、vtable 0；能挂既有类/UDT 的 0/60**。
- 全 245 条：141 string + 94 table_base_ref + 9 unverifiable + 1 variable；目标全部落 `.data`；**能挂既有类/UDT 的 0/245**；没有一条目标首4字节等于已登记 vtable 地址。注解源：`globals.json` 101 条、IDB-only 144 条。
- 若把首4字节合法 VA 的 **266** 条全量算，另有 20 条目标落 `.text`（函数指针）、1 条落 `.rdata`；本卡 §2 分开列，不混进“对象”桶。
- 结论：这 245 条不是“指向 UDT 对象的未定类型指针”，绝大多数是**被误声明为 char[] 的字符串/文件路径指针**或表基址；物件类型回填在这批上的天花板是 **0%**。要回填，下一批应先改字符串指针类型（`char[]→char*`）或补表 stride，而不是造类名。

## 1 人口与谓词

- 245 谓词：`data/status/pseudo_globals_evidence.json`（#664 的 1,907 行全量）中名字以 `off_`/`dword_`/`unk_` 开头；首4字节是合法 VA；目标落 `.data`（0x580000–0x1897000）。**不是**直接在 `globals.json` 上筛：其中 101 条有 `globals.json` 注解键，144 条只在 IDB `_globals`（3792 条）里，故两处直接筛都跑不出 245。
- 卡面 199 撤回；`199 vs 245` 的差是早期手加口径，不是当前树丢条目。
- 首60=按 VA 升序前60；剩余185条分批见 §5。
- 证据等级：有 decomp 引用=b（首60中4条），无引用=c（首60中56条）；无引用时只以首4字节+目标内容为证据，不据此改类型。
- 复跑（实际数据源）：执行 §7 脚本，实际输出 `266 245 20 1`，并输出 `annotations_globals 101 / idb_only 144`；命令与输出均在 §7，可直接粘贴复跑。

## 2 全量 245 / 266 分布

| 桶 | 245（目标 .data） | 说明 |
|---|---:|---|
| string_or_blob_slice | 141 | 指向可打印串/文件路径；候选 `char*` |
| table_base_ref | 94 | 指向 .data 表/数组基址；stride 未证 |
| unverifiable | 9 | 无引用或目标不可归类 |
| variable | 1 | 唯一可作标量/指针候选 |
| **合计** | **245** | 目标全部 `.data` |

| 全266桶 | 数量 | 处理 |
|---|---:|---|
| 目标 `.data` | 245 | 本卡245 |
| 目标 `.text` | 20 | 函数指针，§6 列出，不计对象 |
| 目标 `.rdata` | 1 | 非 vtable/非对象，§6 列出 |

- 已登记 vtable 目标：**0**；`off_*→vtable` 假设不成立，后续不要再按这个方向筛。
- 已知类/UDT：按“目标首址精确等于已注解类对象全局起始”=**0**；目标落大对象 range 的条目因目标值不指对象起点，不计入 class_mapping（JSON `class_mapping=[]`）。

## 3 首60条逐条（VA 升序）

| # | VA | 旧名 | 首4字节 | 指向 | 区 | 注解源 | 代码区 | 定谳桶 | 类 | 缺什么/动作 | 访问证据 |
|---:|---|---|---|---|---|---|---:|---|---|---|---|
| 1 | 0x0056ABA4 | off_56ABA4 | 0x00592E84 | string_data | .data | globals.json | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象 | PalScript_Op_CameraSetvoid_00437550.json:26 `(char *)(&off_56ABA4)[*((_DWORD *)String + 1)]);` |
| 2 | 0x0056AFF4 | off_56AFF4 | 0x00583754 | string_data | .data | ida_globals | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象；IDB-only，缺注解键/owner 证据 | 无 decomp 引用（0）；仅首4字节=目标地址 |
| 3 | 0x0056B24C | off_56B24C | 0x005B0A6C | string_data | .data | globals.json | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象 | TaskBookUI_SaveDatavoid_00455f20.json:65 `UIPushButton::CreateFromTemplate((UIPushButton *)v12, (&off_56B24C)[v11], v13) |
| 4 | 0x0056B390 | off_56B390 | 0x0058357C | string_data | .data | ida_globals | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象；IDB-only，缺注解键/owner 证据 | 无 decomp 引用（0）；仅首4字节=目标地址 |
| 5 | 0x0056B3B4 | off_56B3B4 | 0x005B7424 | string_data | .data | ida_globals | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象；IDB-only，缺注解键/owner 证据 | 无 decomp 引用（0）；仅首4字节=目标地址 |
| 6 | 0x0056B3C4 | off_56B3C4 | 0x005B7378 | string_data | .data | ida_globals | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象；IDB-only，缺注解键/owner 证据 | 无 decomp 引用（0）；仅首4字节=目标地址 |
| 7 | 0x0056B3DC | off_56B3DC | 0x005B7360 | string_data | .data | ida_globals | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象；IDB-only，缺注解键/owner 证据 | 无 decomp 引用（0）；仅首4字节=目标地址 |
| 8 | 0x0056B3E0 | off_56B3E0 | 0x005B7338 | string_data | .data | ida_globals | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象；IDB-only，缺注解键/owner 证据 | 无 decomp 引用（0）；仅首4字节=目标地址 |
| 9 | 0x0056B3F4 | off_56B3F4 | 0x005B7270 | string_data | .data | ida_globals | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象；IDB-only，缺注解键/owner 证据 | 无 decomp 引用（0）；仅首4字节=目标地址 |
| 10 | 0x0056B3F8 | off_56B3F8 | 0x005B724C | string_data | .data | ida_globals | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象；IDB-only，缺注解键/owner 证据 | 无 decomp 引用（0）；仅首4字节=目标地址 |
| 11 | 0x0056B3FC | off_56B3FC | 0x005B7224 | string_data | .data | ida_globals | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象；IDB-only，缺注解键/owner 证据 | 无 decomp 引用（0）；仅首4字节=目标地址 |
| 12 | 0x0056B410 | off_56B410 | 0x005B716C | string_data | .data | ida_globals | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象；IDB-only，缺注解键/owner 证据 | 无 decomp 引用（0）；仅首4字节=目标地址 |
| 13 | 0x0056B414 | off_56B414 | 0x005B7148 | string_data | .data | ida_globals | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象；IDB-only，缺注解键/owner 证据 | 无 decomp 引用（0）；仅首4字节=目标地址 |
| 14 | 0x0056B418 | off_56B418 | 0x005B7124 | string_data | .data | ida_globals | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象；IDB-only，缺注解键/owner 证据 | 无 decomp 引用（0）；仅首4字节=目标地址 |
| 15 | 0x0056B42C | off_56B42C | 0x005B707C | string_data | .data | ida_globals | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象；IDB-only，缺注解键/owner 证据 | 无 decomp 引用（0）；仅首4字节=目标地址 |
| 16 | 0x0056B430 | off_56B430 | 0x005B7060 | string_data | .data | ida_globals | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象；IDB-only，缺注解键/owner 证据 | 无 decomp 引用（0）；仅首4字节=目标地址 |
| 17 | 0x0056B434 | off_56B434 | 0x005B7040 | string_data | .data | ida_globals | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象；IDB-only，缺注解键/owner 证据 | 无 decomp 引用（0）；仅首4字节=目标地址 |
| 18 | 0x0056B438 | off_56B438 | 0x005B7020 | string_data | .data | ida_globals | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象；IDB-only，缺注解键/owner 证据 | 无 decomp 引用（0）；仅首4字节=目标地址 |
| 19 | 0x0056B450 | off_56B450 | 0x005B6F24 | string_data | .data | ida_globals | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象；IDB-only，缺注解键/owner 证据 | 无 decomp 引用（0）；仅首4字节=目标地址 |
| 20 | 0x0056B454 | off_56B454 | 0x005B6F24 | string_data | .data | ida_globals | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象；IDB-only，缺注解键/owner 证据 | 无 decomp 引用（0）；仅首4字节=目标地址 |
| 21 | 0x0056B470 | off_56B470 | 0x005B6E78 | string_data | .data | ida_globals | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象；IDB-only，缺注解键/owner 证据 | 无 decomp 引用（0）；仅首4字节=目标地址 |
| 22 | 0x0056B474 | off_56B474 | 0x005B6E5C | string_data | .data | ida_globals | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象；IDB-only，缺注解键/owner 证据 | 无 decomp 引用（0）；仅首4字节=目标地址 |
| 23 | 0x0056B478 | off_56B478 | 0x005B6E5C | string_data | .data | ida_globals | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象；IDB-only，缺注解键/owner 证据 | 无 decomp 引用（0）；仅首4字节=目标地址 |
| 24 | 0x0056B47C | off_56B47C | 0x005B6E38 | string_data | .data | ida_globals | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象；IDB-only，缺注解键/owner 证据 | 无 decomp 引用（0）；仅首4字节=目标地址 |
| 25 | 0x0056B49C | off_56B49C | 0x005B6D64 | string_data | .data | ida_globals | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象；IDB-only，缺注解键/owner 证据 | 无 decomp 引用（0）；仅首4字节=目标地址 |
| 26 | 0x0056B4A0 | off_56B4A0 | 0x005B6D44 | string_data | .data | ida_globals | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象；IDB-only，缺注解键/owner 证据 | 无 decomp 引用（0）；仅首4字节=目标地址 |
| 27 | 0x0056B4A4 | off_56B4A4 | 0x005B6D24 | string_data | .data | ida_globals | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象；IDB-only，缺注解键/owner 证据 | 无 decomp 引用（0）；仅首4字节=目标地址 |
| 28 | 0x0056B4C0 | off_56B4C0 | 0x005B6C68 | string_data | .data | ida_globals | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象；IDB-only，缺注解键/owner 证据 | 无 decomp 引用（0）；仅首4字节=目标地址 |
| 29 | 0x0056B4C4 | off_56B4C4 | 0x005B6C50 | string_data | .data | ida_globals | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象；IDB-only，缺注解键/owner 证据 | 无 decomp 引用（0）；仅首4字节=目标地址 |
| 30 | 0x0056B4C8 | off_56B4C8 | 0x005B6C30 | string_data | .data | ida_globals | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象；IDB-only，缺注解键/owner 证据 | 无 decomp 引用（0）；仅首4字节=目标地址 |
| 31 | 0x0056B504 | off_56B504 | 0x00A00144 | data_table | .data | globals.json | 否 | table_or_object_data | — | 无既有类可挂；未证明 stride/limit | SaleUI_InitCombatUIint_0045b990.json:603 `(&off_56B504)[this->m_unk_0x150_view.dword[5]],` |
| 32 | 0x0056B518 | off_56B518 | 0x00A00149 | data_table | .data | globals.json | 否 | table_or_object_data | — | 无既有类可挂；未证明 stride/limit | SaleUI_InitCombatUIint_0045b990.json:539 `(&off_56B518)[this->m_unk_0x150_view.dword[5]],` |
| 33 | 0x0056B5F4 | off_56B5F4 | 0x005B7424 | string_data | .data | ida_globals | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象；IDB-only，缺注解键/owner 证据 | 无 decomp 引用（0）；仅首4字节=目标地址 |
| 34 | 0x0056B604 | off_56B604 | 0x005B7378 | string_data | .data | ida_globals | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象；IDB-only，缺注解键/owner 证据 | 无 decomp 引用（0）；仅首4字节=目标地址 |
| 35 | 0x0056B61C | off_56B61C | 0x005B7360 | string_data | .data | ida_globals | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象；IDB-only，缺注解键/owner 证据 | 无 decomp 引用（0）；仅首4字节=目标地址 |
| 36 | 0x0056B620 | off_56B620 | 0x005B7338 | string_data | .data | ida_globals | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象；IDB-only，缺注解键/owner 证据 | 无 decomp 引用（0）；仅首4字节=目标地址 |
| 37 | 0x0056B62C | off_56B62C | 0x005B724C | string_data | .data | ida_globals | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象；IDB-only，缺注解键/owner 证据 | 无 decomp 引用（0）；仅首4字节=目标地址 |
| 38 | 0x0056B630 | off_56B630 | 0x005B7224 | string_data | .data | ida_globals | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象；IDB-only，缺注解键/owner 证据 | 无 decomp 引用（0）；仅首4字节=目标地址 |
| 39 | 0x0056B664 | off_56B664 | 0x005B707C | string_data | .data | ida_globals | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象；IDB-only，缺注解键/owner 证据 | 无 decomp 引用（0）；仅首4字节=目标地址 |
| 40 | 0x0056B668 | off_56B668 | 0x005B7060 | string_data | .data | ida_globals | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象；IDB-only，缺注解键/owner 证据 | 无 decomp 引用（0）；仅首4字节=目标地址 |
| 41 | 0x0056B66C | off_56B66C | 0x005B7040 | string_data | .data | ida_globals | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象；IDB-only，缺注解键/owner 证据 | 无 decomp 引用（0）；仅首4字节=目标地址 |
| 42 | 0x0056B670 | off_56B670 | 0x005B7020 | string_data | .data | ida_globals | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象；IDB-only，缺注解键/owner 证据 | 无 decomp 引用（0）；仅首4字节=目标地址 |
| 43 | 0x0056B6AC | off_56B6AC | 0x005B7424 | string_data | .data | ida_globals | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象；IDB-only，缺注解键/owner 证据 | 无 decomp 引用（0）；仅首4字节=目标地址 |
| 44 | 0x0056B6BC | off_56B6BC | 0x005B7378 | string_data | .data | ida_globals | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象；IDB-only，缺注解键/owner 证据 | 无 decomp 引用（0）；仅首4字节=目标地址 |
| 45 | 0x0056B704 | off_56B704 | 0x005B7360 | string_data | .data | ida_globals | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象；IDB-only，缺注解键/owner 证据 | 无 decomp 引用（0）；仅首4字节=目标地址 |
| 46 | 0x0056B708 | off_56B708 | 0x005B7338 | string_data | .data | ida_globals | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象；IDB-only，缺注解键/owner 证据 | 无 decomp 引用（0）；仅首4字节=目标地址 |
| 47 | 0x0056B714 | off_56B714 | 0x005B724C | string_data | .data | ida_globals | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象；IDB-only，缺注解键/owner 证据 | 无 decomp 引用（0）；仅首4字节=目标地址 |
| 48 | 0x0056B718 | off_56B718 | 0x005B7224 | string_data | .data | ida_globals | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象；IDB-only，缺注解键/owner 证据 | 无 decomp 引用（0）；仅首4字节=目标地址 |
| 49 | 0x0056B744 | off_56B744 | 0x005B707C | string_data | .data | ida_globals | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象；IDB-only，缺注解键/owner 证据 | 无 decomp 引用（0）；仅首4字节=目标地址 |
| 50 | 0x0056B748 | off_56B748 | 0x005B7060 | string_data | .data | ida_globals | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象；IDB-only，缺注解键/owner 证据 | 无 decomp 引用（0）；仅首4字节=目标地址 |
| 51 | 0x0056B74C | off_56B74C | 0x005B7040 | string_data | .data | ida_globals | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象；IDB-only，缺注解键/owner 证据 | 无 decomp 引用（0）；仅首4字节=目标地址 |
| 52 | 0x0056B750 | off_56B750 | 0x005B7020 | string_data | .data | ida_globals | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象；IDB-only，缺注解键/owner 证据 | 无 decomp 引用（0）；仅首4字节=目标地址 |
| 53 | 0x0056B768 | off_56B768 | 0x005B6F24 | string_data | .data | ida_globals | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象；IDB-only，缺注解键/owner 证据 | 无 decomp 引用（0）；仅首4字节=目标地址 |
| 54 | 0x0056B774 | off_56B774 | 0x005B6E5C | string_data | .data | ida_globals | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象；IDB-only，缺注解键/owner 证据 | 无 decomp 引用（0）；仅首4字节=目标地址 |
| 55 | 0x0056B7DC | off_56B7DC | 0x005B7424 | string_data | .data | ida_globals | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象；IDB-only，缺注解键/owner 证据 | 无 decomp 引用（0）；仅首4字节=目标地址 |
| 56 | 0x0056B7FC | off_56B7FC | 0x005B7338 | string_data | .data | ida_globals | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象；IDB-only，缺注解键/owner 证据 | 无 decomp 引用（0）；仅首4字节=目标地址 |
| 57 | 0x0056B804 | off_56B804 | 0x005B724C | string_data | .data | ida_globals | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象；IDB-only，缺注解键/owner 证据 | 无 decomp 引用（0）；仅首4字节=目标地址 |
| 58 | 0x0056B80C | off_56B80C | 0x005B7360 | string_data | .data | ida_globals | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象；IDB-only，缺注解键/owner 证据 | 无 decomp 引用（0）；仅首4字节=目标地址 |
| 59 | 0x0056B818 | off_56B818 | 0x005B7270 | string_data | .data | ida_globals | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象；IDB-only，缺注解键/owner 证据 | 无 decomp 引用（0）；仅首4字节=目标地址 |
| 60 | 0x0056B84C | off_56B84C | 0x0058357C | string_data | .data | ida_globals | 否 | string_pointer | — | 无既有类可挂；目标字节是可打印串，不是 UDT 对象；IDB-only，缺注解键/owner 证据 | 无 decomp 引用（0）；仅首4字节=目标地址 |

## 4 首60的字符串样本（证明不是对象）

| 全局 | 目标 | 前24字节 |
|---|---|---|
| off_56ABA4 | 0x00592E84 | `Jingtian` |
| off_56AFF4 | 0x00583754 | `V1.04` |
| off_56B24C | 0x005B0A6C | `UI\GameMainUI\System\jt.` |
| off_56B390 | 0x0058357C | `SubGame\HockShop\Control` |
| off_56B3B4 | 0x005B7424 | `UI\GameMainUI\Communal\E` |
| off_56B3C4 | 0x005B7378 | `UI\GameMainUI\Equip\List` |
| off_56B3DC | 0x005B7360 | `UI\Flex\framebar.tga` |
| off_56B3E0 | 0x005B7338 | `UI\GameMainUI\Communal\S` |
| off_56B3F4 | 0x005B7270 | `UI\GameMainUI\Communal\S` |
| off_56B3F8 | 0x005B724C | `UI\GameMainUI\Communal\S` |
| off_56B3FC | 0x005B7224 | `UI\Assistant\Communal\Li` |
| off_56B410 | 0x005B716C | `UI\GameMainUI\Communal\A` |
| off_56B414 | 0x005B7148 | `UI\GameMainUI\Communal\w` |
| off_56B418 | 0x005B7124 | `UI\GameMainUI\Communal\f` |
| off_56B42C | 0x005B707C | `UI\Assistant\Communal\Ad` |
| off_56B430 | 0x005B7060 | `UI\Assistant\Communal\Su` |
| off_56B434 | 0x005B7040 | `UI\Assistant\Communal\Un` |
| off_56B438 | 0x005B7020 | `UI\Assistant\Communal\Un` |
| off_56B450 | 0x005B6F24 | `UI\Assistant\Equip\Cloth` |
| off_56B454 | 0x005B6F24 | `UI\Assistant\Equip\Cloth` |
| off_56B470 | 0x005B6E78 | `UI\Assistant\Equip\Adorn` |
| off_56B474 | 0x005B6E5C | `UI\Assistant\Equip\Hat.t` |
| off_56B478 | 0x005B6E5C | `UI\Assistant\Equip\Hat.t` |
| off_56B47C | 0x005B6E38 | `UI\Assistant\Equip\Hat_s` |
| off_56B49C | 0x005B6D64 | `UI\Assistant\Equip\W_dow` |
| off_56B4A0 | 0x005B6D44 | `UI\Assistant\Equip\S_dow` |
| off_56B4A4 | 0x005B6D24 | `UI\Assistant\Equip\F_dow` |
| off_56B4C0 | 0x005B6C68 | `UI\Assistant\Equip\bDK8` |
| off_56B4C4 | 0x005B6C50 | `UI\Assistant\Equip\bDK9` |
| off_56B4C8 | 0x005B6C30 | `UI\Assistant\Equip\UnDK5` |
| off_56B5F4 | 0x005B7424 | `UI\GameMainUI\Communal\E` |
| off_56B604 | 0x005B7378 | `UI\GameMainUI\Equip\List` |
| off_56B61C | 0x005B7360 | `UI\Flex\framebar.tga` |
| off_56B620 | 0x005B7338 | `UI\GameMainUI\Communal\S` |
| off_56B62C | 0x005B724C | `UI\GameMainUI\Communal\S` |
| off_56B630 | 0x005B7224 | `UI\Assistant\Communal\Li` |
| off_56B664 | 0x005B707C | `UI\Assistant\Communal\Ad` |
| off_56B668 | 0x005B7060 | `UI\Assistant\Communal\Su` |
| off_56B66C | 0x005B7040 | `UI\Assistant\Communal\Un` |
| off_56B670 | 0x005B7020 | `UI\Assistant\Communal\Un` |
| off_56B6AC | 0x005B7424 | `UI\GameMainUI\Communal\E` |
| off_56B6BC | 0x005B7378 | `UI\GameMainUI\Equip\List` |
| off_56B704 | 0x005B7360 | `UI\Flex\framebar.tga` |
| off_56B708 | 0x005B7338 | `UI\GameMainUI\Communal\S` |
| off_56B714 | 0x005B724C | `UI\GameMainUI\Communal\S` |
| off_56B718 | 0x005B7224 | `UI\Assistant\Communal\Li` |
| off_56B744 | 0x005B707C | `UI\Assistant\Communal\Ad` |
| off_56B748 | 0x005B7060 | `UI\Assistant\Communal\Su` |
| off_56B74C | 0x005B7040 | `UI\Assistant\Communal\Un` |
| off_56B750 | 0x005B7020 | `UI\Assistant\Communal\Un` |
| off_56B768 | 0x005B6F24 | `UI\Assistant\Equip\Cloth` |
| off_56B774 | 0x005B6E5C | `UI\Assistant\Equip\Hat.t` |
| off_56B7DC | 0x005B7424 | `UI\GameMainUI\Communal\E` |
| off_56B7FC | 0x005B7338 | `UI\GameMainUI\Communal\S` |
| off_56B804 | 0x005B724C | `UI\GameMainUI\Communal\S` |
| off_56B80C | 0x005B7360 | `UI\Flex\framebar.tga` |
| off_56B818 | 0x005B7270 | `UI\GameMainUI\Communal\S` |
| off_56B84C | 0x0058357C | `SubGame\HockShop\Control` |

## 5 剩余185条分批清单（不欠账）

| 批 | 条数 | VA 首 | VA 尾 | kind 分布 |
|---:|---:|---|---|---|
| 1 | 31 | 0x0056B8CC | 0x0056C5CC | {'string_or_blob_slice': 28, 'table_base_ref': 3} |
| 2 | 31 | 0x0056C5E0 | 0x0056F080 | {'string_or_blob_slice': 28, 'table_base_ref': 3} |
| 3 | 31 | 0x0056F094 | 0x0057068C | {'string_or_blob_slice': 24, 'table_base_ref': 7} |
| 4 | 31 | 0x00570690 | 0x0059DDDC | {'string_or_blob_slice': 3, 'unverifiable': 2, 'variable': 1, 'table_base_ref': 25} |
| 5 | 31 | 0x005A6234 | 0x005C5EC4 | {'unverifiable': 6, 'table_base_ref': 24, 'string_or_blob_slice': 1} |
| 6 | 30 | 0x005C5EC8 | 0x006088D8 | {'table_base_ref': 28, 'unverifiable': 1, 'string_or_blob_slice': 1} |

总计：首60 + 剩余185 = 245。剩余185本卡未逐条展开，按批交给后续卡。

## 6 全266中的20函数 +1 rdata（与对象桶分开）

| 全局 | 首4字节 | 目标函数/数据 | 名字来源 | 注解源 | 桶 |
|---|---|---|---|---|---|
| off_56A66C | 0x00404D40 | WeatherEffectNode::~WeatherEffectNode | methods | ida_globals | function_pointer |
| off_56ABB8 | 0x00434D50 | PalScriptBlendTimer::~PalScriptBlendTimer | methods | ida_globals | function_pointer |
| off_56AC70 | 0x00445E70 | UIWnd::ShowClipped | methods | ida_globals | function_pointer |
| off_56AC90 | 0x00445E70 | UIWnd::ShowClipped | methods | ida_globals | function_pointer |
| off_56AD40 | 0x00445E70 | UIWnd::ShowClipped | methods | ida_globals | function_pointer |
| off_56ADF0 | 0x00442D50 | UIPushButton::SetVisible | methods | ida_globals | function_pointer |
| off_56AE48 | 0x00445E70 | UIWnd::ShowClipped | methods | ida_globals | function_pointer |
| off_56AE64 | 0x00445E70 | UIWnd::ShowClipped | methods | ida_globals | function_pointer |
| off_56AFB0 | 0x00445E70 | UIWnd::ShowClipped | methods | ida_globals | function_pointer |
| off_56AFFC | 0x00445E70 | UIWnd::ShowClipped | methods | ida_globals | function_pointer |
| off_56B0E0 | 0x00445E70 | UIWnd::ShowClipped | methods | ida_globals | function_pointer |
| off_56B1BC | 0x00445E70 | UIWnd::ShowClipped | methods | ida_globals | function_pointer |
| off_56B22C | 0x00445E70 | UIWnd::ShowClipped | methods | globals.json | function_pointer |
| off_56B794 | 0x00445E70 | UIWnd::ShowClipped | methods | ida_globals | function_pointer |
| off_56F6BC | 0x004C2030 | EffMultiPassNode::_adjustor_c | methods | ida_globals | function_pointer |
| off_56F768 | 0x004C3C70 | RenderTarget2::Render | methods | ida_globals | function_pointer |
| off_56F844 | 0x004C6260 | *_todo_ | none | ida_globals | function_pointer |
| off_5705F4 | 0x00445E70 | UIWnd::ShowClipped | methods | ida_globals | function_pointer |
| off_570890 | 0x00445E70 | UIWnd::ShowClipped | methods | ida_globals | function_pointer |
| off_5708E8 | 0x00445E70 | UIWnd::ShowClipped | methods | ida_globals | function_pointer |
| off_60ACD0 | 0x00573304 | — | — | globals.json | rdata_pointer |

## 7 复跑

```bash
python3 - <<'PY'
import json,struct
d=open("original/PAL3.exe","rb").read(); pe=struct.unpack_from("<I",d,0x3c)[0]
n=struct.unpack_from("<H",d,pe+6)[0]; opt=struct.unpack_from("<H",d,pe+20)[0]; base=struct.unpack_from("<I",d,pe+24+28)[0]; so=pe+24+opt; secs=[]
for i in range(n):
 s=so+i*40; nm=d[s:s+8].rstrip(b"\0").decode(); vs,va,rs,rp=struct.unpack_from("<IIII",d,s+8); secs.append((nm,base+va,base+va+max(vs,rs)))
rows=json.load(open("data/status/pseudo_globals_evidence.json"))["rows"]; c=[]
for r in rows:
 if not r["name"].startswith(("off_","dword_","unk_")): continue
 b=bytes.fromhex(r["evidence"]["bytes_hex"]) if r["evidence"].get("bytes_hex") else b""
 if len(b)>=4:
  v=int.from_bytes(b[:4],"little"); sec=next((nm for nm,a,z in secs if a<=v<z),None)
  if sec: c.append((r,v,sec))
data=[x for x in c if x[2]==".data"]; gkeys={int(k,16) for k in json.load(open("data/annotations/globals.json"))}; ikeys={int(k,16) for k in json.load(open("asm/pal3/ida_structs.json"))["_globals"]}
print(len(c), sum(1 for _,_,s in c if s==".data"), sum(1 for _,_,s in c if s==".text"), sum(1 for _,_,s in c if s==".rdata"))
print("annotations_globals",sum(1 for r,_,_ in data if int(r["va"],16) in gkeys),"idb_only",sum(1 for r,_,_ in data if int(r["va"],16) not in gkeys))
PY
```

（截至生成时：266 / 245 / 20 / 1；annotations_globals 101 / idb_only 144。）
