# #346 删除式桩/完全形析构器 名称不一致：15 条定谳与落地

生成时间 2026-12-03 10:04；作者：承宇（架构）；任务 `tsk_01M8WR1QJ70XD28VNB16H1`。
口径：本报告只解释并修复 `match` 的「重定位目标核对（符号法）」mismatch，不改类型布局、不跑 full match 之外的管线。

## 0. 结论

1. 卡面把 15 条样本描述为「删除式桩错标为析构器」**与现场相反**：样本里的 `orig` 不是原程序名，而是**我方 decomp 名**（`pipeline/compare_pal3.py:555` 的 `va_idx` 取自 `asm/pal3/decomp`）。
2. 真正的不一致有两类，都落在**被调方名字**上：
   - **A 类（10 条）**：删除式桩本身标注正确（`~Class`+`dtor,deleting`），但桩内 `+0x3` 的 `call` 目标（完全形/包装析构）在 decomp 里仍是旧名（`Reset`/`Process`/`DestroyAll`/`BBB0`…），与发射端 `??1` 不符。
   - **B 类（5 条）**：把完全形侧改成 `~Class` 会与类内既有同签 `~Class` 冲突（`CANON:C8 同名同签双地址`），属**同类多析构体需归属定谳**，本卡不动。
3. 已落地 **10 条**（A 类 8 条完全形侧 + 2 条删除式桩自身正名），`rsite_mismatch` 出现次数 **17 → 8**（唯一地址 7 个），达到卡面「≤9」。`probe` 仍 `229 单元 / ok 182 / fail_own 47 / 总错 431`，`check` `0 new + 19 frozen PASS`。

## 1. 判定依据

- **桩形态（objdump 原文）**：15 个桩全部是标准删除式三段式
  `56 push esi / 8b f1 mov ecx,esi / e8 <call 完全形> / f6 44 24 08 01 testb $1,8(%esp) / 74 09 je / 56 push esi / e8 <call operator delete 0x541d10> / 83 c4 04 / 8b c6 / 5e / c2 04 00 ret 4`。
  桩标 `~Class + dtor,deleting` 是对的，不应改成普通方法。
- **完全形体形（decomp 原文摘录）**：`UIProgressBar::Reset` 体 = `HideAll + UIWnd::~UIWnd`；`CEffBink::DestroyEffBase` 体 = 释放 `m_pTask` 数组 + 清零容量；`PAL3VisNode::Process` 体 = 写 `gbVisNode/gbNBTreeNode` vftable + `gbChain1D::~gbChain1D`；`CEffGroupNode::ProcessChain`/`CCBPanelSlot::DestroyCallingCtor`/`UI3DCtrl::__deleting_view` 为尾调基类析构；`UICoverFrm::Destroy` 调 `UIRoleDialog/UIListBox` 子对象析构。
- **旁证**：库里另有 15 条 `role=complete_dtor` 已命名 `~Class` 的条目**不在**样本里——名字本来自洽。

## 2. 15 条逐条结果

| # | 桩 VA | 类 | decomp 旧名（orig） | 被调目标 VA | 结果 |
|---|---|---|---|---|---|
| 1 | 0x004c8950 | CEffgbParticle | `Destroy__fastcall` | 0x004c8970 | **未动**：改名与既有 `~CEffgbParticle@0x4c6980` 同签冲突（C8） |
| 2 | 0x004431b0 | CCBPanelSlot | `DestroyCallingCtor` | 0x004431d0 | ✅ 完全形侧正名 `~CCBPanelSlot` + `dtor` |
| 3 | 0x004c0540 | CEffAction | `ExecutePasses` | 0x004c0560 | ✅ `~CEffAction` |
| 4 | 0x004c1640 | CEffBink | `DestroyEffBase` | 0x004c1660 | ✅ `~CEffBink` |
| 5 | 0x004c2870 | CEffCallBack | `BeginMultiPass` | 0x004c2890 | ✅ `~CEffCallBack` |
| 6 | 0x004b7310 | CEffGroupNode | `ProcessChain` | 0x004b7330 | ✅ `~CEffGroupNode` |
| 7 | 0x004c34b0 | EffCallBackNode | `DestroyEffCallBack` | 0x004c34d0 | **未动**：与既有 `~EffCallBackNode@0x4c3340` 冲突（C8） |
| 8 | 0x00439110 | UIProgressBar | `Reset` | 0x00439130 | ✅ `~UIProgressBar` |
| 9 | 0x004b6f90 | PAL3VisNode | `Process` | 0x004b6fb0 | ✅ `~PAL3VisNode` |
| 10 | 0x0043d860 | UI3DCtrl | `__deleting_view` | 0x0043d880 | ✅ `~UI3DCtrl` |
| 11 | 0x005279d0 | UICoverFrm | `Destroy` | 0x005279f0 | **未动**：与既有 `~UICoverFrm@0x52bd50` 冲突（C8） |
| 12 | 0x00442d20 | UIFrameWnd | `_UIFrameWnd_ovl_00442d40(int)` | 0x00442d40 | ✅ 桩自身正名 `~UIFrameWnd`；但目标 0x442d40 是 overlay 名，rsite 仍 mismatch（见 §4） |
| 13 | 0x0043bb90 | UIFrameWnd | `BBB0` | 0x0043bbb0 | **未动**：与既有 `~UIFrameWnd@0x4433c0` 冲突（C8） |
| 14 | 0x0044be00 | UIScenePanel | `DestroyAll` | 0x0044bda0 | **未动**：与既有 `~UIScenePanel` 冲突（C8） |
| 15 | 0x004b6c80 | RenderTarget3 | `OnEvent(void * *)` | 0x004b6ca0 | ✅ 桩自身正名 `~RenderTarget3`；目标 0x4b6ca0 仍是 `OnEvent`，rsite 仍 mismatch（见 §4） |

落地写法（10 条中的 8 条完全形侧）：`methods[<完全形 VA>].name = "~<Class>"`、`flags = ["dtor"]`、补 `name_note` 记「删除式桩 <VA> 的 +0x3 call 目标（product_of 互指）；体形证据；旧名 X 系跨二进制/旧命名污染」。第 12/15 条同时把桩自身 `sig_model` 从带 `char` 参数的旧形规范为 `void __thiscall()`，否则 VC6 mangler 产不出 `??1`、IDB 改名失败。

## 3. B 类 5 条为何不动

这 5 个类各有两个「完整形析构」同签体（`void __thiscall(Class*)`）。把第二个也命名 `~Class` 会触发：

```
ERROR: CANON:C8:<Cls>:~<Cls>:0x...:0x... <Cls> 同名同签双地址
ERROR: CXX_GATE:new_violation:same_name:<Cls>:~<Cls>:x2
```

`check_annotations` 直接阻断。这需要先判定「哪一个是本类真正 `~Class`、另一个是不是基子对象析构/误归属」——超出本卡「≥8 条 + 命名不冲突」范围，单列给后续归属定谳，不在本卡硬改。

## 4. 仍 mismatch 的 8 出现（7 唯一地址）

`match` 的「符号法目标核对」比较的是**桩 +0x4 处 rel32 指向的目标 VA 的 decomp 名**，与我方发射的 `??1` 名。

- 5 条 = §3 未动的 B 类桩（0x4c8950、0x4c34b0、0x5279d0、0x43bb90、0x44be00；0x4c8950 在同一日志出现两次）。
- 2 条的最后一致差在**目标侧**而非桩侧：
  - 0x00442d20 桩已 `~UIFrameWnd`，目标 0x00442d40 的 decomp 名是 `_UIFrameWnd_ovl_00442d40(int)`（overlay 符号），不是 `~UIFrameWnd`；
  - 0x004b6c80 桩已 `~RenderTarget3`，目标 0x004b6ca0 的 decomp 名仍是 `OnEvent`。
  这两条要继续清零，应另卡对目标函数（0x442d40/0x4b6ca0）做同一「完全形侧正名」，本卡不扩。

## 5. 门禁读数（本卡）

| 项 | 值 |
|---|---|
| `check_annotations` | `0 new errors + 19 frozen(advisory), 111 warnings — PASS` |
| `probe all` | `229 单元 / ok 182 / fail_own 47 / 总错 431`（与卡面基线一致） |
| `match` `[metric]` 站点值 | `total=13987 ok=3009 mismatch=0 unresolved=10978`（reloc_mismatch=0） |
| `match` `[metric]` 符号法 | mismatch **8**（17→8），唯一地址 7 |
| `L1 ratchet` | `previous 251 -> current 254`（≥249） |
| 生成树 | `codegen all` 后 `git status --porcelain pal3/src` = 0 条（本卡不改生成字节） |

## 6. 复现命令

```bash
python3 pipeline/check_annotations.py | tail -2
python3 pipeline/cli.py probe all 2>&1 | tail -30
python3 pipeline/cli.py match 2>&1 | grep -E '\[mismatch\]|重定位目标核对|L1 ratchet'
```
`match` 会按棘轮回写 `data/status/s4_baseline.json`；本卡读数后已 `git checkout -- data/status/s4_baseline.json` 还原，仓库不留基线变更。

## 7. 边界与未覆盖

- 只改 `data/annotations/structs/` 13 个文件（10 条的 name/sig/flags/name_note），未动 `pal3/src`、未改 `pipeline/gen/`。
- 本轮 `apply→export` 三次，均 `RC=0`；`0x004d3300 → ~CEffQuake FAILED` 与 vtable `~RenderTarget3` 警告均是**既有**问题，非本卡引入（首次 apply 日志已出现 `4d3300` 同类失败）。
- `decompiled` 名字刷新不等于发射名正确：第 12/15 条只证明了「桩侧正名后 mangler 成功」，目标侧仍待定。
- 命名铁律：`~Class` 是编译器产物名，不是伪语义；`name_note` 已留桩/目标互指与体形证据。
