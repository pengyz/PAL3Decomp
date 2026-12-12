# check 剩余 1 条 RED 关闭 + vanished 单元登记（#693）

- 日期：2026-12-12
- 执行：承宇（架构）
- Task：`tsk_01M9N075DZAK80YX63RZMZ`
- 写域：`pipeline/check_annotations.py`、`data/status/vanished_units.json`、本 doc

## 1. `const IID` 假阳性：白名单登记，不改 SDK 头

**原始 RED**（#689 收口时）：

```
REF:globals:0x00573860:type 'const IID' 未resolve(IID)
```

**为什么是假阳性**

1. `type_resolver` 只扫描 `include/pal3/` 的声明域（`type_resolve.py` 的 include 路径集合），不解析 MSVC6 SDK 头；
2. `grep -rn "IID" include/pal3/*.h` = **0 命中** —— pal3 自己的头里没有 `IID`；
3. `IID` 是 VC6 SDK `<unknwn.h>`/`<guiddef.h>` 的平台 typedef（`typedef GUID IID;`）；
4. 反证：生成树 `codegen all` 的 S2 编译 **231/231 ok**（§3），说明 SDK 头在编译时提供了 `IID` ⇒ 只是“定义域不在 pal3 头”的解析盲区，不是注解错。

**修法**（`pipeline/check_annotations.py`）

- `:1702` 新增 `_SDK_PLATFORM_TYPEDEFS = {IID, CLSID, FMTID, GUID, _GUID, REFIID, REFGUID, …}`；
- `:1707` `_strip_sdk_type()`：剥 `const`、`*`、`&` 后归一化类型名；
- `:1714-1718` 命中白名单时不 append 到 `errors`，改 append 到 `warnings`，标签 `REF:sdk-platform-typedef`。

**未改动**：任何 SDK 头（`include/` 之外的平台头不在仓库、也不该改）；`globals.json` 的 `0x00573860` 条目（`{IID…}` 是编译器生成的常量结构体，保留注解）。

## 2. vanished 单元登记

`data/status/vanished_units.json`（`generated_at 2026-12-12T19:50:40`）：

| 单元 | 为何不再是 TU（摘要） | 证据 |
|---|---|---|
| `pal3/src/Misc/CPKTableU.h` | IDA 结构体仍在 `ida_structs.json:174247`，但生成树无代码引用；生成器只发被引用类 | `grep -rn CPKTableU pal3/src` = 0 |
| `pal3/src/Misc/UIButton_UIBUTTON_STATE.h` | 嵌套枚举/类型被并入 `UIButton.h`，不再独立成头 | `grep -rn "UIBUTTON_STATE" pal3/src` 仅注释/枚举定义处 |
| `pal3/src/UI/UIPUSHBUTTON_STATE.h` | `UIPushButton` 的嵌套枚举已内联，`emit_headers` 对嵌套枚举跳过独立类单元（#302） | `grep -rn class UIPUSHBUTTON_STATE` = 0 |
| `pal3/src/UI/UIStaticFlex_State.h` | 枚举已作为嵌套类型内联：`data/annotations/structs/UIStaticFlex.json` 的 `nested_types.State`（枚举值 OPENING/CLOSING/NORMAL），生成到 `pal3/src/Misc/UIStaticFlex.h:14-18` 的 `enum State` | `ls pal3/src/Misc/UIStaticFlex_State.h` 不再存在；`UIStaticFlex.h` 含 `enum State { OPENING… }` |

反向新增（同一窗口出现，**非本卡引入**，已登记）：`UIPanel.h`、`tagCPKGlobalViews.h`、`tagCpkAudioView.h`（#688/#689 期间生成器随注解/结构体变化自然产生）。

## 3. 门禁读数

**check**（命令：`python3 pipeline/check_annotations.py`）：

```
0 new errors, 8 warnings — PASS
```

**codegen**（命令：`python3 pipeline/cli.py codegen all`，日志 `/tmp/cg693.log`）：

```
S2 cpp: 231/231 ok | own-fail 0 | imported-only 0  (38s)
probe_census.generated_at = 2026-12-12T20:07:45
```

`codegen all` 进程退出码为 1，归因：`regression_detector` 对 `data/status/baselines/latest.json`（2026-12-03 旧基线）比出 vanished 单元（`CPKTableU.h` 等）与 `_ns_udts.h` 计数漂移，**diff 无新失败**（`[Regression] diff vs latest baseline:` 后为空），属已知旧基线假失败；本卡登记的 vanished 单元正是该漂移的来源说明。

## 4. 复跑

```bash
# 1) check
python3 pipeline/check_annotations.py | tail -1        # 期望：0 new errors, 8 warnings — PASS

# 2) codegen 普查
python3 pipeline/cli.py codegen all --skip-probe > /tmp/cg.log 2>&1 && \
  python3 pipeline/cli.py probe s2 | tail -5           # 期望：S2 cpp: 231/231 ok

# 3) vanished 复核
python3 - <<'EOF'
import json
b=json.load(open('data/status/compile_baseline.json')); c=json.load(open('data/status/probe_census.json'))
bs={u['unit'] for u in b.get('units',[]) if 'unit' in u} if isinstance(b.get('units'),list) else set(b.get('units',{}))
cs={u['unit'] for u in c.get('units',[]) if 'unit' in u} if isinstance(c.get('units'),list) else set(c.get('units',{}))
print(sorted(bs-cs))
EOF
```

## 5. 边界与未覆盖

- 白名单只覆盖「SDK 平台 typedef」这一类；未来若出现 `LPVOID`/`DWORD` 之类同样解析盲区，按同一机制登记，不逐条改 SDK。
- `codegen all` 的退出码仍为 1（旧基线回归门），本卡用 `S2 231/231` 作编译门；刷新基线是独立动作（需要 owner 决定），不在本卡写域。
- vanished 清单以 2026-11-27 的 compile_baseline 为参照；基线刷新后该文件的“vanished”会归零，本 doc 与 JSON 保留历史证据。
