# R8-T9：`UITitle_YXXX` 洞区落位（3,832B）

- 卡：`tsk_01M8JQ0669KXXTFGMQFBJ8`（#198，owner 玄策）
- 上游清单：#196 `docs/audit/2026-11-29-r8-batch1-oracle-9.md`（六列执行清单）
- 日期：2026-11-29
- 写面：`data/annotations/structs/UITitle_YXXX.json`、`data/status/bases_adjudications.json`、`data/status/`、`docs/specs/`

## §0 一分钟结论

1. 对象 `UITitle_YXXX`，`binary_size=3832=0xEF8`，与 alloc 立即数 `push 0EF8h`（唯一，`asm:122463`）一致，尺寸无矛盾。
2. 注解布局由「11 员：`rc`+6×`UIStatic`+4×`UIButton/UIStatic` 排到 0x8B8」重建为「6 员：C 段 header 320B + `UITextArea`@0x188 + `UIFrameContainer`@0x248 + 0x2E0 的 5×344B 元素留白 1,720B + `UIRoleDialog`@0x998 + B 段 tail 8B」；均按 ctor `sub_47DCA0` 实测段。0x2E0 元素类**未登记**（元素表 `0x56AC70` ≠ `UIButton` 表 `0x56AD64`），按命名铁律不写 `UIButton`、也不发明类名，留白。
3. census 该类 **7 段 / 1,648B → 0 段 / 0B**（类从含洞清单消失）；旧 11 员名快照进 `data/status/archive/r198_uititle_yxxx_legacy_names_20261129.json`。
4. bases `UIFrameWnd@0` → `UIListBox@0`（ctor 首调 `asm:186169 call sub_43DCD0`），条目已补 `data/status/bases_adjudications.json`。
5. 门禁：`check` = `0 new errors + 34 frozen(advisory), 110 warnings — PASS`（rc0）。
6. 未落的部分（C 段 314B、5 个按钮的逐个语义、B 段 8B 语义）如实留白，见 §2/§9。

## §1 尺寸三证（与 #196 口径一致）

| 证 | 读数 | 来源 |
|---|---|---|
| alloc 立即数 | `push 0EF8h` 全库 **1** 次，行 **122463**；`122471 call sub_47DCA0` | `grep -icE "push +0?EF8h" original/PAL3.exe.asm` |
| ctor 建链求和 | 72+320+192+152+1,720+1,368+8 = **3,832 = 0xEF8** | `sub_47DCA0` 七段，见 §2 |
| 类内写界 | 最大写 `[esi+0EF6h]`；`[esi+0EF7h]`/`[esi+0EF8h]` **0** 命中 | `grep -cE "\[esi\+0?EF7h\]\|\[esi\+0?EF8h\]"` = 0 |

与 #196 对照：三证读数一致，无谁改口径。

## §2 六列执行清单 → 实际落位

| # | 段 | 长度 | #196 类型 | 本卡落的成员（名/类型） | 证据 |
|---:|---|---:|---|---|---|
| 1 | 0x0–0x48 | 72 | A | base `UIListBox`（bases 条目） | ctor `asm:186169 call sub_43DCD0`（UIListBox ctor，`asm:96584 mov [esi],offset off_56AD20`），在写自表之前 |
| 2 | 0x48–0x188 | 320 | C | `m_unk_0x48 unsigned char[320]`，name_note 写明 C 段 | 六个写点：`[48]` 子对象表、`[4C]`、`[60]=800`、`[64]=600`、`[180]`、`[184]`（`asm:186171/186173/186176/186177/186178/186179`）；其余 314B 无逐字段证据 |
| 3 | 0x188–0x248 | 192 | A | `m_prompt UITextArea` | `asm:186180 call sub_444F60`，ecx=`esi+0x188`，间距 192 = `UITextArea.binary_size` |
| 4 | 0x248–0x2E0 | 152 | A | `m_frame UIFrameContainer` | `asm:186183 call sub_4422E0`，ecx=`esi+0x248`，间距 152 = 类尺寸 |
| 5 | 0x2E0–0x998 | 1,720 | A（形）/B（类型） | `m_unk_0x2e0 unsigned char[1720]`，name_note 记录 5×344B 事实 | `asm:186191 ??_L(2E0h,158h,5)` = 5×344B，元素 ctor `sub_43A770`、元素表 `0x56AC70`（**未登记类**，≠ `UIButton` 表 `0x56AD64`）；只证形与步长，类型留白 |
| 6 | 0x998–0xEF0 | 1,368 | A | `m_dialog UIRoleDialog` | `asm:186194 call sub_4A12F0`，ecx=`esi+0x998`，止于 0xEF0，间距 = 类尺寸 |
| 7 | 0xEF0–0xEF8 | 8 | B | `m_unk_0xef0 unsigned char[8]` | 0xEF5/0xEF6 有方法写读（`asm:186592/186593/186719/186720/186872/186906/186934/186935`），语义未证 |

类型纪律：A×5 / B×1 / C×1；B、C 段不给语义类型、不给发明类名（`m_unk_` + name_note）。

## §3 旧 11 员的去向（逐条说明为什么不能保留）

旧布局：`rc tagRECT@0x48`、`m_OutFrameT@0x58`、`m_OutFrameR@0xF8`、`m_OutFrameL@0x198`、`m_OutFrameB@0x238`、`m_background@0x2D8`、`m_title@0x378`、`m_exit@0x418`、`m_ZZRY@0x570`、`m_XGWZ@0x6C8`、`m_WordBk UIStatic@0x820`。

- 这 11 员按「152B `UIStatic` 链 + 344B `UIButton`」等距排布，末尾 0x8B8；ctor 实测在 0x188/0x248 构造 `UITextArea`/`UIFrameContainer`、0x2E0 起 `??_L` 5×344B、0x998 构造 1,368B `UIRoleDialog`——两套布局不是同一结构，旧链把 1,600B 真实对象整段盖掉。
- 旧名在 ctor 中**无对应构造点**（#196 §8.3 同步记录）；保留它们会继续制造 11 条 N13a（本卡首跑 apply 实测 11 条 N13a 后清零）。
- 原名与偏移快照见 `data/status/archive/r198_uititle_yxxx_legacy_names_20261129.json`；本源文本仍引用旧名的地方由 codegen 重新生成（`pal3/src/UI/UITitle_YXXX.cpp` 96 处新成员引用，编译未报该单元错误）。

## §4 census 前后

| | 类洞段 | 洞字节 | 备注 |
|---|---:|---:|---|
| 前 | 7 | 1,648 | 6×8B 占位缝 + 1×1,600B（0x8B8–0xEF8），取自落位前快照 `data/status/struct_holes_20261125.json`（git HEAD 版本，实测 `BEFORE 3832 7 1648`） |
| 后 | 0 | 0 | 类已从含洞清单消失；落位后快照留档 `data/status/archive/r198_census_after_20261129.json` |

全库前后（同两份快照）：含洞类 195→194、洞 892→887、字节 870,516→868,996。**注意**：全库差值不全是本卡贡献——工作树里另有他人未提交的 `UIScenePanel.json`（mtime 12:24，早于本卡 claim）与 #199 `CCBRoleState` 落在同一时段，本卡只对 `UITitle_YXXX` 的 7 段/1,648B 负责。

## §5 门禁串行（逐段 rc）

| 步 | 命令 | rc | 读数 |
|---|---|---:|---|
| 1 | `python3 pipeline/cli.py apply`（首次） | 1 | 11 条 `N13a`（语料仍引用旧 11 员名，自锁） |
| 2 | `APPLY_GATE_OFF=1 python3 pipeline/cli.py apply` | 0 | 破自锁用；`[A]/[B]` PASS，advisory 3 项 |
| 3 | `python3 pipeline/cli.py export` | 0 | 刷新 IDB 视图 |
| 4 | `python3 pipeline/cli.py codegen all` | 1 | 已知恒红；新失败 1 个=`Effect/C2DSpark.cpp L421/422`（既有外部），`UITitle_YXXX` 不在失败清单；真新增 6 条在 `Misc/SaleUI.cpp`（他卡既有族） |
| 5 | `python3 pipeline/cli.py apply` | 0 | **`0 new errors + 34 frozen(advisory), 110 warnings — PASS`** |
| 6 | `python3 pipeline/cli.py export` | 0 | 二次导出 |
| 7 | `python3 pipeline/cli.py check` | 0 | **`0 new errors + 34 frozen(advisory), 110 warnings — PASS`** |
| 8 | `python3 tools/guard/preflight.py` | 0 | 「干净（扫描 296 个进程）」 |
| 9 | `python3 pipeline/cli.py loop --expect-s2 164/229 --expect-errors 1300 --expect-l1 204` | 1 | `apply rc=0/25.3s · export rc=0/185.5s · codegen rc=1/232.4s · probe rc=1/92.8s`；S2 **160/229**（期望 164 ⇒ 差 4）；probe 早停 ⇒ L1=None，改单独 match。**本类不贡献该差异**：`UITitle_YXXX.cpp` 在 11-27 快照（`data/status/archive/probe_census_after_propui_20261127.json`）就是 fail 3 条，错误码/文案与本次完全一致（C2440 int→int* ×2 + C2664 `HandleDllEntryUITitle` 参数1），行号 307/396/400→313/403/407 仅是成员改名后的位移；与 11-27 相比新增失败仅 `C2DSpark.cpp`（#184 既有），反而有 3 个单元转绿 |
| 10 | `python3 pipeline/cli.py match` | 1 | `matched 1165/1279 symbols \| L1 195 \| partial 832 \| oob 0 \| unmatched 253 \| compile-skip 1 \| unresolved-synth 138`；`[metric] L1 字节 8343 \| 重定位覆盖字节 2332 (28.0%) \| 被跳过且双侧不同的隐藏差异字节 1655 (19.8% 的 L1 字节 / 71.0% 的重定位字节)`；站点值核对 total=9194 ok=2103 mismatch=0 unresolved=7091；目标核对 total=9194 ok=108 mismatch=10 unresolved=13 unaligned=8611。棘轮 `previous 204 -> current 195`、population `1232/1348 -> 1165/1279`、LOST 9 个全部是外部单元（C2DSpark ×2、CCBPanelSlot/CCBUIPanel ×4、UICoverFrm ×1、UIPushButton ×2），**无一条是 `UITitle_YXXX`**；未 rebaseline，退化明细留 `data/status/archive/s4_diff_detail_regressed_20261129T133625.json` |

### §5.1 复核整改后的最终重跑（读数以此为准）

上表是首轮（0x2E0 仍写 `UIButton[5]` 时）。按 §10 复核意见整改后整条链重跑一遍，**首轮/次轮门禁 rc 与计数完全一致**（说明改名与留白改动没碰二进制语义）：

| 步 | 命令 | rc | 读数（次轮） | 日志 |
|---|---|---:|---|---|
| 1 | `pipeline/cli.py apply` | 1 | 1 条 `N13a`（语料仍引用 `m_buttons`，自锁） | `r198b_apply1.log` |
| 2 | `APPLY_GATE_OFF=1 … apply` | 0 | 破自锁 | `r198b_apply_gateoff.log` |
| 3 | `pipeline/cli.py export` | 0 | — | `r198b_export1.log` |
| 4 | `pipeline/cli.py codegen all` | 1 | 恒红；新失败 1=`Effect/C2DSpark.cpp`（外部）；`UITitle_YXXX` 不在失败清单 | `r198b_codegen.log` |
| 5 | `pipeline/cli.py apply` | 0 | **`0 new errors + 34 frozen(advisory), 110 warnings — PASS`** | `r198b_apply2.log` |
| 6 | `pipeline/cli.py export` | 0 | — | `r198b_export2.log` |
| 7 | `pipeline/cli.py check` | 0 | **`0 new errors + 34 frozen(advisory), 110 warnings — PASS`** | `r198b_check.log` |
| 8 | `tools/guard/preflight.py` | 0 | 干净 | `r198b_preflight.log` |
| 9 | `pipeline/cli.py loop --expect-s2 160/229 --expect-errors 577 --expect-l1 195` | 1 | `apply rc=0/21.3s · export rc=0/185.5s · codegen rc=1/218.7s · probe rc=1/99.8s`；S2 **160/229**；probe 早停 ⇒ L1=None | `r198b_loop.log` |
| 10 | `pipeline/cli.py match` | 1 | `matched 1165/1279 \| L1 195 \| partial 832 \| oob 0 \| unmatched 253 \| compile-skip 1 \| unresolved-synth 138`；`[metric] L1 字节 8343 \| 重定位覆盖 2332 (28.0%) \| 隐藏差异 1655 (19.8%/71.0%)`；站点值 ok=2103 mismatch=0 unresolved=7091；目标 ok=108 mismatch=10 unresolved=13 unaligned=8611；棘轮 `204→195`、population `1232/1348→1165/1279`、LOST 9 全外部、无 `UITitle_YXXX`；未 rebaseline | `r198b_match.log` |

日志全部归档在 `data/status/archive/r198b_*.log`（10 份；仓库 `.gitignore` 忽略 `data/status/archive/*.log`，故为**本机留存**，复跑命令与读数已完整写入本表，无需依赖日志文件）。

## §6 bases 改动（带写表指令与槽位）

- 改：`UIFrameWnd@0` → `UIListBox@0`。
- 证据：ctor `sub_47DCA0` **首调** `asm:186169 call sub_43DCD0`（UIListBox ctor，`asm:96584 mov [esi],offset off_56AD20`），发生在写自表 `asm:186196 [esi]=off_56B8A4` / `asm:186197 [esi+48h]=off_56B898` 之前；类内写界到 `[esi+0EF6h]`，与 `base_size=72` 不冲突；自表 `0x56B8A4` 槽5=删除式 dtor `0x0047DD70`、槽3=`0x0043DE40`（与 UIListBox 槽3 同值）。
- 条目：`data/status/bases_adjudications.json` → `UITitle_YXXX`（bases/date/ctor_evidence/dtor_evidence/verdict_by）。

## §7 台账

- `ev_0098`（A/open，最终形，取代 `ev_0096` 的 `UIButton[5]` 断言）：3,832B 六员布局；0x2E0 元素类未登记故留白 `uchar[1720]`；census 7 段/1,648B→0。
- `ev_0099`（A/open，取代 `ev_0097` 的写表行号）：bases `UIFrameWnd@0→UIListBox@0`，`asm:186169 call sub_43DCD0` + 自表写 `asm:186196/186197`。

**L1 三限定**（引用 L1 195 时必须同时带）：①编译产物先截到原函数长度再比（多出的尾部不可见）；②每处重定位覆盖的 4 字节计 don't care；③引用只能表述为「字节全同」而非「每字节已验证」。

## §8 复现

```bash
cd /home/peng/workspace/PAL3Decomp
python3 data/status/archive/r198_land.py            # 只打印重建结果（不落盘）
python3 data/status/archive/r198_land.py --apply    # 写注解+裁决条目；旧 11 员快照只在文件缺失时从 git HEAD 生成（不会覆盖已归档快照）
python3 -c "import json;d=json.load(open('data/annotations/structs/UITitle_YXXX.json'));print(d['binary_size'],len(d['known_members']),d['bases'])"
# 3832 6 [{'name':'UIListBox','offset':0}]
```

## §10 独立对抗复核（只读，非本卡作者）与处置

复核 verdict `pass_with_fixes`，三条必须修、已全部修完并重跑门禁：

| # | 复核意见 | 处置 |
|---|---|---|
| 1 | 0x2E0 的元素判 `UIButton` 与实据冲突：元素 ctor `sub_43A770` 写表 `0x56AC70`（`asm:91334/91403`），`UIButton` 表是 `0x56AD64`；既有裁决明令未登记类不得写 `UIButton` | 改为 `m_unk_0x2e0 unsigned char[1720]` 留白 + name_note 记录 5×344B 事实与未登记表；类型不再断言 |
| 2 | 三处证据行号偏差（header 写点、`sub_444F60`、`sub_4422E0`） | 已按 asm 实测改为 `186171/186173/186176/186177/186178/186179`、`186180`、`186183`；annotation source 同步 |
| 3 | 裁决条目把「写自表」指到 `asm:186177/186178`（实为 `[64]=258h`、`[180]=0`） | 改为 `asm:186196 [esi]=off_56B8A4` / `asm:186197 [esi+48h]=off_56B898`；adjudication + 本报告 §6 + `ev_0099` 同步 |
| 4 | 落位脚本重跑会用 6 员覆盖已归档 11 员快照 | 脚本改为：快照只在文件缺失时从 `git HEAD` 注解生成；无 `--apply` 只打印不落盘 |
| 5 | check/首跑日志无留存 | 日志归档到 `data/status/archive/r198b_*.log`（apply 首跑/破锁/两次 export/codegen/check/loop/match 全量） |

复核同时确认成立：六员首尾平铺无越界重叠、三证读数、B/C 留白纪律、census 该类 7 段 1,648B 前后一致、旧 11 员快照含 11 员。

## §9 边界与未覆盖

1. **C 段 0x48–0x188 的 314B**：只证到 6 个写点（`[48]` 子对象表、`[4C]`、`[60]=800`、`[64]=600`、`[180]`、`[184]`），其余逐字段未证，按 C 留白。
2. **5 个按钮的逐个语义**：只证到 5 元素与 344B 步长，未把旧名（`m_exit/m_ZZRY/m_XGWZ/m_WordBk` 等）硬套到具体槽位；另开小卡。
3. **B 段 0xEF0–0xEF8**：0xEF5/0xEF6 两 byte 有写读，语义/类型未证。
4. 工作树里他人未提交的 `UIScenePanel.json`、`tools/r7_check/check_class.py` 等不在本卡提交范围。
