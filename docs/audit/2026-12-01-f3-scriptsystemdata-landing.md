# F3 族落地：ScriptSystemData 0x100c 类型修正

## 0. 结论

- `ScriptSystemData::m_bScriptFlag` 由 `unsigned char` 改为 `unsigned char[4]`，其余零改动。
- F3 的 9 条错误（C2109×6 + C2106×3）全部消失：`free_functions.cpp` 67→**58**（−9），C2109/C2106 归零。
- `check_annotations` 保持 `0 new errors + 34 frozen(advisory), 110 warnings — PASS`。
- `match`：L1 206→**206**、semantic 12、population 1249/1364、coverage 103，`rebaseline: null`，LOST 0。
- 读数受 #154（codegen headers 枚举回归修复）同树影响：本卡只证明 F3 单元错误数变化；match 的绝对数字属于同树合流后的现场。

## 1. 落地前现场（留证）

```text
$ git status --porcelain data/annotations/structs
 M data/annotations/structs/UIButton.json          # #123 遗留，非本卡
$ sha256sum data/annotations/structs/ScriptSystemData.json
454ce7fa75511244756f05e7a0f3597dc406267f843fb411324d47395967e804
```

`0x100c` 原文：

```json
{ "name": "m_bScriptFlag", "type": "unsigned char",
  "source": "binary:10x abs refs, byte access 8A/88 (0x100C)",
  "evidence_level": "unverified" }
```

`ps` 在落地窗口前无管线进程（等待 #154 的 match 退出后才动手；见 §6 并发说明）。

## 2. 类型判据：为什么是 `unsigned char[4]`

1. **跨度 4B**：下一成员 `0x1010`（`m_CmdObjArray0`，PtrArray16B）− `0x100c` = 4；注解 `binary_size=4128(0x1020)` 与该尾界一致。
2. **访问形态是 byte 下标**：`pal3/src/free_functions.cpp:2264-2288` 全部形如
   `if ((g_ScriptSystemData.m_bScriptFlag[0] & 4) == 0) ... |= 4u;`（8/0x10 同形），即 **1 字节读/写 + `[0]` 下标**。
3. **排除另两种**：
   - `unsigned char`（标量）⇒ 下标非法，正是 C2109×6/C2106×3 的来源；
   - `int`/`unsigned int` ⇒ 生成码会按 4 字节整数读写、源码的 `[0]` 会变成 `*(&m_bScriptFlag)` 形态，与 byte 访问和 `8A/88` 指令形态不符。
4. 因此取 `unsigned char[4]`：既满足 `[0]` 的数组形态，又保持每字节独立读写，尺寸 4B 不变（布局零影响）。

## 3. 单字段 diff（`git diff` 原文）

```diff
diff --git a/data/annotations/structs/ScriptSystemData.json b/data/annotations/structs/ScriptSystemData.json
index 7722b4020..94b2732e2 100644
--- a/data/annotations/structs/ScriptSystemData.json
+++ b/data/annotations/structs/ScriptSystemData.json
@@ -753,9 +753,10 @@
   },
   "0x100c": {
    "name": "m_bScriptFlag",
-   "type": "unsigned char",
+   "type": "unsigned char[4]",
    "source": "binary:10x abs refs, byte access 8A/88 (0x100C)",
-   "evidence_level": "unverified"
+   "evidence_level": "unverified",
+   "name_note": "F3(#146/#155): 下一成员0x1010跨度4B；访问形态为 byte 读/写 m_bScriptFlag[0]&4|8|0x10 (free_functions.cpp:2264-2288)；原标量 unsigned char 导致 C2109×6+C2106×3"
   },
```

- 只有 `0x100c` 一处 type + 一条 name_note；`binary_size`、其它成员、`methods` 等零改动；文件保持原「无尾换行」格式。
- 落地后 sha256：`01ca733f70764d5d77ce34b9872beac7392657716bac16e85de462c65f1521a6`。

## 4. 生成码与三段门禁（原样读数）

### 4.1 生成头

```text
$ grep -n "m_bScriptFlag" pal3/src/Misc/ScriptSystemData.h
168:    _BYTE m_bScriptFlag[4]; // +0x100C
```

（先用 `python3 tools/run_apply_export_idalib.py` 完成 apply+export：906 structs/67 enums；再 `python3 pipeline/cli.py codegen all --skip-probe`。）

### 4.2 scoped probe（落地前 → 落地后，同二单元）

落地前（03:07，census `2026-11-30T02:59:14`）：

```text
pal3/src/Script/ScriptSystem.cpp  fail errors=13
pal3/src/free_functions.cpp       fail errors=67
  C2109 ×6 / C2106 ×3（全部落在 2264/2266/2274/2276/2286/2288）
```

落地后（03:18，census `2026-11-30T03:11:48` 之后新跑）：

```text
$ python3 tools/gates/card_gate.py probe --only pal3/src/free_functions.cpp,pal3/src/Script/ScriptSystem.cpp --expect-units 2
probe units=2 total_errors=71
pal3/src/Script/ScriptSystem.cpp  fail errors=13
pal3/src/free_functions.cpp       fail errors=58
```

`free_functions.cpp` 落地后错误码分布：`C2446 4/C2040 4/C2440 4/C2065 8/C2059 2/C2653 2/C2784 18/C2676 3/C2166 1/C2664 9/C2297 1/C2113 1/C2373 1`；**C2109=0、C2106=0**，总数 67→58（−9），与 #146 F3 的 9 条逐条对上。

### 4.3 check

```text
$ python3 tools/gates/card_gate.py check
FROZEN: CANON:C10:RoleCamera:m_nStackSize:a RoleCamera.m_nStackSize@+32 落入基类gbCamera子对象区[0,376) — 布局冲突
0 new errors + 34 frozen(advisory), 110 warnings — PASS
```

### 4.4 match（同树，含 #154 修复）

```text
$ python3 tools/gates/card_gate.py match
RC=0
[L1 ratchet] previous 206 -> current 206
[L1 ratchet] semantic: previous 12 -> current 12 (L1+sem: 218 -> 218)
[L1 ratchet] population: previous matched=1249/1364 -> current matched=1249/1364
[L1 ratchet] coverage: previous carrier.paired=103 -> current 103
rebaseline: null
LOST (0)
```

达线：L1 206 不低于当前 187（卡面阈值）；population 未缩；`rebaseline: null`；无 LOST。

## 5. 回滚预案（本次未触发）

```bash
cp /tmp/p156_before_ScriptSystemData.json data/annotations/structs/ScriptSystemData.json
python3 tools/run_apply_export_idalib.py && python3 pipeline/cli.py codegen all --skip-probe
```

触发条件：free_functions 未降到 58、或 check 出现 new errors、或 L1/ population 变差、或 rebaseline 非 null。本次四项均未触发。

## 6. 并发与污染声明（#154）

- 本卡开始时 `pipeline/cli.py match`（pid 835986）在跑，等其退出（约2分钟）后才动手；`codegen all` 自带 probe 报 `ccctdata.cpp` 蒸发回归、census 165/229，这是 #154 的既有回归，不是本卡造成。
- 03:15 完成 apply/export；03:17 `codegen all --skip-probe`；03:18 scoped probe；03:20 match 时段另有 `pipeline/cli.py match`（pid 872261）在跑，且现场 population 已由 1232/1348 回到 1249/1364，说明 #154 的 include 修复已在同一棵树合流。
- 因此：§4.2 的 67→58、C2109/C2106 归零是本卡的直接证据；§4.4 的 L1 206 是「同树合流后」的绝对值，不能单独归因给本卡。

## 7. 复现命令

```bash
git diff data/annotations/structs/ScriptSystemData.json
python3 tools/run_apply_export_idalib.py
python3 pipeline/cli.py codegen all --skip-probe
python3 tools/gates/card_gate.py probe --only pal3/src/free_functions.cpp,pal3/src/Script/ScriptSystem.cpp --expect-units 2
python3 tools/gates/card_gate.py check
python3 tools/gates/card_gate.py match
```

## 8. 边界

- 改动面：`ScriptSystemData.json` 单字段；`pal3/src` 为 codegen 产物（含 #154 同批重生成）；未改其它注解。
- 未跑：无（apply/export/codegen/probe/match 均按流程跑过，见 §4/§7）。
- 未覆盖：F3 之外 8 条同单元 C2446/C2040（`void*` vs `int`）不在本卡。
