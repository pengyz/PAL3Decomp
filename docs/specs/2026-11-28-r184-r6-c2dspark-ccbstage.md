# #184 R6 挂账落地：C2DSpark sizeof 修正 + CCBStage 三数字定档

日期：2026-11-28 · 卡：`tsk_01M8FCZXTDHV4309FF2SPP`（#182 替代）· 写面：`structs/C2DSpark.json`、`structs/CCBStage.json`

## 0 结论

| 项 | 改前 | 改后 | 依据 |
|---|---|---|---|
| `C2DSpark.binary_size` | 24,688 (0x6070) | **22,640 (0x5870)** | `push 5870h` 全库唯一（asm:413627，`operator new`）；ctor `rep stosd 0x161C`(=5,660 dword=22,640B) 清零；元素 44B×512=22,528=0x5800 |
| `C2DSpark` 尾部 19 员 | 0x6000–0x6048 | **−0x800 整体平移**（0x5800–0x5848） | 原二进制位移实测：`5848h`/`5868h`/`586Ch` 各 2 处、`5800h` 2 处；`6048h`/`6000h` **0 处** ⇒ 旧注解尾部偏移整体多算 0x800 |
| `C2DSpark_tagSpark.binary_size` | 48 | **44** | `rep movsd` 11×dword=44B；`0x2c pRenderEffect` 是「48B 反推」多出的第 12 个 dword，删除 |
| `CCBStage.binary_size` | 673,988 (0xA48C4) | **672,040 (0xA4128)** | `push 0A4128h` 全库唯一（asm:438657）；ctor `sub_51D710`；写表 `0x5705D0` ⇒ 672,040 才是类本体 |

`CCBStage` 三数字定档（按 #78）：
- **672,040 = 本类**（写表 `0x5705D0`，ctor `sub_51D710`）⇒ 已落 `binary_size`。
- **673,968 = 任务组存储块**（`push 0A48B0h` asm:413390，`sub_4FB9A0` 零填、写 owner、**不写表**）⇒ 不是类，本卡不立类；指针留给后续「任务组 arena」卡。
- **673,988 = 注解算术产物**（0xA8 + 256×0xA48 + 4 + 20）⇒ 作废。

**因此 `m_TaskGroups@0xa8 (CCBTaskGroup[256])`、`m_nTodo_A48A8@0xa48a8`、`m_dwAniFlagOver@0xa48c0` 必须移出本类**：`0xA8+256×0xA48 = 0xA48A8`，越出 0xA4128 达 **0x780=1,920B**——它们描述的是 673,968 的 arena，不是 CCBStage 的成员。移除后 CCBStage 剩 17 员；`0xa8–0xa4128` 与 `0x48–0x58` 成为本类未建模区（见 §3）。

## 1 改后 sizeof/布局断言（实跑）

### 1.1 sizeof 断言输出（注解 `binary_size` ↔ export 后 IDA UDT size）

```
$ python3 - <<'PY'   # 读 data/annotations/structs/*.json 与 asm/pal3/ida_structs.json
sizeof(C2DSpark) annotation_binary_size=22640 ida_udt_size=22640 -> PASS
sizeof(C2DSpark_tagSpark) annotation_binary_size=44 ida_udt_size=44 -> PASS
sizeof(CCBStage) annotation_binary_size=672040 ida_udt_size=672040 -> PASS
EXIT_SIZE=0
```

`g++ -fsyntax-only -static_assert` 路线不可行：`include/pal3/ida_types.h:8` 需要 `<windows.h>`，本机无 Win SDK 头。故采用「注解 `binary_size` 与 export 后 IDA UDT `size` 两侧相等」作为等价断言（两者同源于 IDB 类型库，若注解与 IDB 不一致则 export 失败或尺寸不同）。

### 1.2 布局审计：`rc=1`，且唯一冲突是工具的伪阳（如实记录）

`python3 tools/audit_type_layout.py --only C2DSpark|C2DSpark_tagSpark|CCBStage` 三个类**均 rc=1**，每类输出形如：

```
  C2DSpark               成员=21   ✗ 冲突 1/21
       __tail_drift__             声明 +0x0      但**实际不是**
⇒ 冲突合计: 1 个成员（涉及 1 个类）
```

即：编译器裁判的**真实成员**全部通过（21 员里除了 `__tail_drift__` 无冲突），唯一“冲突”是该工具自己合成的哨兵名。原因是 `tools/audit_type_layout.py:294` 的键解析：

```python
_td = tail_drift_conflict(_bsize, [(int(k), m.get('type','int'))
                                   for k, m in _km.items()
                                   if str(k).lstrip('-').isdigit() ...])
```

本仓成员键是 `"0x0"`/`"0x5848"` 这类十六进制串，`str(k).lstrip('-').isdigit()` 恒 False ⇒ **成员列表恒为空** ⇒ `tail_drift_conflict` 拿空列表算，恒报 “+0x0 但实际不是”。实测复现（直接调用该工具自己的函数）：

```
[C2DSpark] keys_sample=['0x0', '0x5800'] hex_parsed=20  old_filter_kept=0
[C2DSpark_tagSpark] keys_sample=['0x0', '0x4'] hex_parsed=11  old_filter_kept=0
[CCBStage] keys_sample=['0x58', '0x5c'] hex_parsed=17  old_filter_kept=0
```

`old_filter_kept=0` 三个类都一样 ⇒ 该哨兵与数据无关。

**归类**：工具缺陷（键解析未处理 `0x` 前缀），位于 `tools/`，不在本卡写面（`structs/C2DSpark.json`、`structs/CCBStage.json`、`functions/`、`data/status`、`docs/specs`），故本卡只登记、不改工具；建议修法一行：`if isinstance(k,str) and k.startswith('0x'): int(k,16)`。本卡布局正确性由 §1.1 的 sizeof 断言 + §2 的 `check`/`probe` 读数支撑。

## 2 门禁（逐段 rc）

| 段 | rc | 读数 |
|---|---|---|
| apply（首次） | **1** | `2 new errors`：`N13a CCBStage::m_TaskGroups 字段契约断(语料引用2603次)`、`N13a CCBStage::m_nTodo_A48A8(1次)`——语料仍引用已移出成员（自锁） |
| apply（gate-off，报备一次） | 0 | `APPLY_GATE_OFF=1`，唯一拦截项=上述自锁 |
| export | 0 | — |
| codegen all | 1 | 已知恒红（`probe s2 exited 1`），`[ret-N] 3148/285/6` |
| apply（语料重建后，正常） | **0** | 无 new |
| check | **0** | `0 new errors + 34 frozen(advisory), 110 warnings — PASS`（`/tmp/r184/check.log:148`） |
| loop | 1 | apply 0/18.2s · export 0/154.9s · codegen 1/201.0s · probe 1/90.6s；**S2 160/229** |
| match | 1 | `matched 1165/1279 | L1 195 | partial 832 | compile-skip 1`；`[metric] L1 字节 8343 / reloc 2332(28.0%) / hidden 1655(19.8%,71.0%)`；站点 ok=2103/mismatch=0；目标 ok=108/mismatch=10；population `1232/1348→1165/1279`、coverage `101→96` ⇒ 工具自报**可比总体已变化** |

未 rebaseline（日志原文：`L1 ratchet ... ⚠️ 可比总体已变化 ⇒ 两次 L1 不可直接比较`）。

### 2.1 L1 204→195 逐条归因

9 条 LOST：
- 外部/改名 7 条：`CCBPanelSlot::??_G`、`CCBUIPanel::FocusCurrentRole`、`CCBUIPanel::SetUserData`、`CCBUIPanel::??_G`、`UIPushButton::IsHidden`、`UIPushButton::??_G`、`UICoverFrm::SetCoverTexture`（#177 已重挂到 UIScenePanel，按名配对丢身份）。均不在本卡写面。
- **本卡触及类 2 条（open）**：`C2DSpark::CreateStars`(28B)、`C2DSpark::~C2DSpark`(250B)。同轮 `codegen all` 重建了全树（本卡 struct 变更进入头文件），两条函数的编译字节随 `sizeof(C2DSpark)`/`C2DSpark_tagSpark` 变化，但本轮 `s4_diff_detail` 未含这两条（detail 只记 regressed 抽样）。**归因未完成，登记 ev_0085 open**，下一轮 match detail 复算后再定「真退化 / 仅身份配对」。

probe 段：新失败 0；收缩 `SaleUI 35↓33`、`StateUI 6↓4`、`CCBStageCam 5↓1`；`[vanished] CCCTData.cpp`（外部会话）；无失败单元新增。

## 3 census（前后）

| 类 | 改前 | 改后 | 说明 |
|---|---|---|---|
| C2DSpark | 24,688 / 20 员 / 0B 洞 | 22,640 / 20 员 / **0B** | 平移后闭合，洞面不变 |
| C2DSpark_tagSpark | 48 / 12 员 / 0B | 44 / 11 员 / **0B** | 闭合 |
| CCBStage | 673,988 / 20 员 / **36B** / 2 段 | 672,040 / 17 员 / **671,888B** / 2 段 | 洞面上升 = 移出 3 个「借自 arena」的成员：`0xa8–0xa4128`(671,872B) + `0x48–0x58`(16B) |

其余类逐字节未动（census 只对上述三类发生变化）。

## 4 命名自检

本卡新增/修改不含数字后缀、`slot_`、`sub_`、`_todo_`；移除的 `m_nTodo_A48A8` 属存量伪名，随成员一并移出（其语义属 arena）。

## 5 复现

```
python3 /tmp/r184/land.py           # DRY-RUN
python3 /tmp/r184/land.py --apply
APPLY_GATE_OFF=1 python3 pipeline/cli.py apply
python3 pipeline/cli.py export && python3 pipeline/cli.py codegen all
python3 pipeline/cli.py apply && python3 pipeline/cli.py check
python3 pipeline/cli.py loop  && python3 pipeline/cli.py match
python3 tools/audit_type_layout.py --only C2DSpark
```

日志：`/tmp/r184/{apply,apply_gateoff,export,codegen,apply2,check,loop,match}.log`（已归档 `data/status/archive/r184_*`）。
