# #477 inline union 具名变体的发射与折算（首版·CPK 单点）

日期：2026-12-05/06　执行：承宇　状态：**部分交付（1 条落地 + 1 条验证未达成，已报 lead）**

## 0. 一句话

同一个 union 在注解（`_inline_CPK_m_tableU`）与生成头（`CPKTableU`）里有两个名字；
本版先做到「生成端不再发同名伪类」并给出只读折算函数与单测，`OVERLAP-VIEW`
计数**未下降**（45 条不变），原因与下一步写在第 4 节。

## 1. 根因（实测）

- `data/annotations/structs/CPK.json`：`known_members["0x88"].name="m_tableU"`，type 为
  `{"union":[{"name":"m_CPKTable","type":"CPKTable[32768]"},{"name":"m_audioOvl","type":"tagCpkAudioOvl"}]}`。
- `asm/pal3/ida_structs.json` 同时有两条：`CPKTableU`（917504B，成员 `m_CPKTable`/`m_audioOvl` 同偏移 0）
  与 `_inline_CPK_m_tableU`（同尺寸、同成员名）。
- 生成头 `pal3/src/Misc/CPKTableU.h`（改前）是 `class CPKTableU { union { … }; }`——匿名 union 壳；
  `include/gbengine/gbVFileSystem.h:85` 手写头已有 `union CPKTableU { … }` 与 `class CPK { CPKTableU m_tableU; }`。
  ⇒ 生成端又发了一个同名不同形态的类型：一个类型两个叫法、两种形态。
- 路径算术（可复算）：`g_nSaveDataSize@0x8834c0` 落在 `g_BaseVFileSystem` 内 `+0xb7348`；
  `gbVFileSystem.m_cpk`@0x18 + `CPK.m_tableU`@0x88 + `0xb72a8`；`0xb72a8 = 26794*28 + 16`
  ⇒ `m_CPKTable[26794].dwPackedSize`（`CPKTable` 28B、`dwPackedSize`@0x10）。
  与 `asm/pal3/decomp/CEffMgr_~CEffMgrvoid_004ce2a0.json` 的
  `&g_BaseVFileSystem.m_cpk.m_tableU.m_CPKTable[26794].dwPackedSize` 完全一致。

## 2. 已落地

### 2.1 `emit_headers.py`：不发 SDK 已定义的同名 union 单元

新增 `_sdk_defines_union(name)`（扫 `include/**/*.h` 的 `union <name>` 定义），在主发射循环
跳过该类名。效果：`pal3/src/Misc/CPKTableU.h` **不再生成**（改前存在、改后不存在，`ls` 为 No such file），
`find pal3/src -name '*.cpp' | wc -l` = **229** 不变。

### 2.2 `global_overlap.py`：只读折算函数

新增 `union_member_path(store, owner_type, member, offset, variant=None)`：按注解 union 变体
（数组元素/嵌套 struct）下钻，**只在被显式调用时使用**，不接入 `member_at_offset`
的共享改写路径（stage4/5 的 `resolve_named_global`/`rewrite_global_member_access` 行为不变）。

单测 `tests/test_inline_union_variant.py` **3 passed**：
- `_inline_CPK_m_tableU @0xb72a8` → `.m_CPKTable[26794].dwPackedSize`（unsigned int）
- 同 union `@0x290, variant='m_audioOvl'` → `.m_audioOvl.m_pAudioMgr`（gbAudioManager *）
- 未知名 → None

## 3. 两态读数（同一窗口）

| 项 | 改前 | 改后 |
|---|---|---|
| `find pal3/src -name '*.cpp'` | 229 | 229 |
| `probe_census s2` | `2026-12-06T00:30:38` 229/193/36 | `2026-12-06T00:35:19` 229/193/36 |
| `check_annotations` | `0 new +17 frozen,56w` PASS | `0 new +17 frozen,56w` PASS |
| `OVERLAP-VIEW` | 45 | **45（未降）** |
| `CPKTableU.h` | class 匿名壳 | 不再生成 |

`codegen all` 退出码为 1，来自 `regression_detector` 对旧 baseline 的既有差异（改前同树同错），
不是本次改动引入：census 的 ok/fail 与改前一致。

## 4. 为什么 OVERLAP 没降（阻断点，需写域）

`OVERLAP-VIEW` 由 `pipeline/check_annotations.py::_member_at_or_nested` 产出，它**不调用**
`global_overlap`。它的 `_member_offset_map` 虽递归 inline union（#434），但 `_emit()` 对同偏移
成员去重（`if off not in out`）：`CPK.m_tableU@0x88` 先占位，两个变体（同 offset=0）被丢弃
⇒ 0x88 之后仍无成员可下钻。

实测（直接调 check 的内部函数）：
- `_member_at_or_nested(all_structs,'CPK',0x88)` = True
- `_member_at_or_nested(all_structs,'CPK',0xb7330)` = **False**
- `_member_at_or_nested(all_structs,'gbVFileSystem',0xb7348)` = **False**

要降到 lead 说的「CPK 桶 ≤5」，需改 `check_annotations.py` 让同偏移 union 变体并存
（例如把变体按 `_N` 视图键登记、或 `_member_at_or_nested` 直接调用
`global_overlap.union_member_path`）。该文件不在 #477 写域，未改。

## 5. 复现

```bash
python3 -m pytest tests/test_inline_union_variant.py -q
python3 pipeline/check_annotations.py 2>&1 | grep -c 'OVERLAP-VIEW'
ls pal3/src/Misc/CPKTableU.h
python3 - <<'PY'
import json; d=json.load(open('data/status/probe_census.json'))['s2']
print(d['total'], d['ok'], d['fail_own'])
PY
```

## 6. 边界

- 未动 `data/annotations/**`、未动 decomp、未写 probe/match 基线。
- `global_overlap` 只增函数，未改共享解析路径；`emit_headers` 只删一个伪类单元，未改其它文件集。
- 期间与 #479 的 apply→export 撞窗一次：我的 codegen 清树后 probe 读到 219 单元（残树），
  待对方进程退出后重跑，恢复 229/193/36；本 doc 只引恢复后的读数。

## 7. 可达上限实测（2026-12-06 01:05，只读、未落盘）

用途：回答「如果批 `check_annotations.py` 写域，OVERLAP 能降到多少」。做法：进程内 monkeypatch
`check_annotations._member_at_or_nested`（dict union/struct 变体按相对 offset 递归、`byte` 基数组
区间内任意偏移视为已建模），直接调 `check()`；仓库文件未改。

结果：`OVERLAP-VIEW` **45→33**（`EXT_OVERLAP 33`，RC=0，`0 new errors + 17 frozen(advisory), 56 warnings — PASS`）。

余 33 条分布：`g_BaseVFileSystem` 8（`byte_80AB19@0x3e9a1`、`byte_80AC0x@0x3ea8x` 等 CPK 头子偏移）、
`g_ScreenMode` 11（gbBinkVideo 内部 union 未建）、`g_RoleSystemCombat` 5、`g_effectLogger` 2、
`g_palScript` 2、其余零散。

结论：**本卡写域（CPK 单点 + 唯一名字）的上限就是 45→33、CPK 桶 12→8**；RD 的 `45→≤20 / CPK 桶≤5`
需要第二批把 CPKHeader、gbBinkVideo、RoleSystem 的 union 视图建出来。按 lead seq4 第 4 条
「未落地就按已定位+未落地提交」，本卡以「伪类删除 + 只读折算 + 负结果 45→45（可达 45→33，需第二批）」
交付；`check_annotations.py` 补丁文本见 `/tmp/t477_patch_note.md`，待批写域后落。

## 8. 落盘后的实测（lead seq12 改判 RD 后）

lead seq12 书面把 RD 改为「CPK 桶 31→≤15、OVERLAP 45→≤33、check 0 new+17 frozen、ok 193 不降、sum 161 不增，
且 monkeypatch 不能当落地」。据此把 `pipeline/check_annotations.py::_member_at_or_nested` 补丁**落盘**
（新增 dict 型 `union`/`struct` 变体下钻 + byte 基数组区间覆盖；`emit_headers.py`/`global_overlap.py` 不变）。

实测（2026-12-06 01:51，全量 `python3 pipeline/check_annotations.py`）：

- `OVERLAP-VIEW` **45→33**；其中 `g_BaseVFileSystem`（CPK 桶）**12→8**（≤15）；
- `0 new errors + 17 frozen(advisory), 44 warnings — PASS`；
- 余 33 条分布：`g_ScreenMode` 11、`g_BaseVFileSystem` 8、`g_RoleSystemCombat` 5、`g_effectLogger` 2、`g_palScript` 2、其余零散；
- codegen/probe 未重跑：本次只改 check 解析，不触发生成端；census 仍 `2026-12-06T01:02:30` 229/193/36、sum167
  （与开工基线相同；lead 写的 sum161 是 #476 ON 读数，本卡基线是 167）。

## 9. RD 第3条字面改判（lead seq16/17，2026-12-06 02:0x）

第 3 条由「`ok 193` 不降、`sum 161` 不增」改为「`ok` 不低于本卡开工基线（193）、`sum` 不高于开工基线（167），两数都带 `generated_at`」。
依据：本卡开工基线 `2026-12-06T01:02:30` = ok 193 / sum 167；161/160 是 #476 另一棵树的读数，不是本卡树。
本卡当前读数（同树、未改生成码）：ok 193 / sum 167，满足改判后的第 3 条。
