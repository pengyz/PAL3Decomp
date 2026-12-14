# L3 签名批一：12 条 `ret N` 与 `sig_model.params` 对账（#748）

判据：`ret 0xN` 的 N = 被调方清栈字节数；对 `__thiscall` 即「栈参数字节数（this 走 ecx，不计）」。
每条再取至少一个调用点（`call` 前 push 数）交叉验证。**只改 `sig_model.params`，未改偏移/`binary_size`。**

## 1. 逐条对账

| # | VA | 函数 | `ret N` | 原 params（字节） | 调用点 push | 结论 |
|---|---|---|---|---|---|---|
| 1 | 0x00515df0 | CCBSystem::Cleanup | ret 4 | void* + char（8） | 1（0x512caa `push 0x1`） | **改 [char]**：差一个 4B 参数 |
| 2 | 0x004d5f20 | C2DSpark::CreateTrack | ret 4 | int + int（8） | 1（0x4f7de6 `push 0x1`；0x512e57 `push ebx`） | **改 [int]** |
| 3 | 0x0042fdc0 | Config::FormatSectionPath | ret 4 | char* + char*（8） | 1（0x406408/0x40685a/0x406927 均 `push 0x5839a0`） | **改 [char*]** |
| 4 | 0x00421f20 | RoleSystem::GetFontColor | ret 4 | FILE（4） | 1（0x538bbc） | 不改：字节相等；mangled `I_iobuf@@@Z` 即 by-value `_iobuf`，与 `FILE` 一致 |
| 5 | 0x0040cbd0 | ScriptSystem::PassThrough | ret（无操作数） | ushort+int+int（10/12） | 3（0x43579e/0x435821） | 不改：无 `ret N` 证据；3 参一致 |
| 6 | 0x00512d40 | CCBSystem::ProcCoAttack | ret 4 | void* + char（8） | 1（0x512d23 `push 0x1`） | **改 [char]** |
| 7 | 0x0042fda0 | Config::ReadINIInt | ret（无操作数） | char* + char*（8） | 1（0x4063f3 `push ecx`） | 不改：无 `ret N`；函数体只 `rep stos`（0x41 dword） |
| 8 | 0x00532960 | RoleSystem::ScaleValue | ret（无操作数） | int+int*+int*（12） | 3（0x532914 `push edi/ebp/edx`） | 不改：体读 `[esp+4]/[esp+8]/[esp+c]` 三参 |
| 9 | 0x0047cb70 | Object3D::Object3D | ret（无操作数） | [] | 构造调用 `call 0x47cb70` | 不改 |
| 10 | 0x00479040 | PAL_GDB::GDB_LoadFile | ret（无操作数） | [] | `mov ecx,0x975ed8; call 0x479040` | 不改：体 `mov eax,[ecx+0x84]; ret` |
| 11 | 0x00414e30 | RoleSystem::GetActionByIndex | ret 8 | int + int（8） | 2（0x4256b9 `push 1; push 8`） | 不改：`#744` 已补 `int`，当前已对齐 |
| 12 | 0x004f39f0 | CCBRoleState::GetRoleExp | ret 8 | int（4） | 2（0x518891 `push 3; push ebx`） | **改 [int,int]** |

## 2. 改动（before → after）

| VA | before | after |
|---|---|---|
| 0x00515df0 | `[void*, char]` | `[char]` |
| 0x004d5f20 | `[int nx, int ny]` | `[int nx]` |
| 0x0042fdc0 | `[char* param_1, char* param_2]` | `[char* param_1]` |
| 0x00512d40 | `[void*, char]` | `[char]` |
| 0x004f39f0 | `[int roleIdx]` | `[int roleIdx, int nVal2]` |

最小文本补丁（未整体重排）；备份 `/tmp/t748_bak/`。

## 3. 门禁与逐条 `n_diff`

同窗口（2026-12-14 15:55–16:04）全链 `apply→export→codegen→link_probe→check→match`：

- `probe_census.generated_at 2026-12-14T16:04:45`，`S2 cpp: 231/231 ok | own-fail 0`（`/tmp/cg748.log:324`）
- `check --no-write`：`0 new errors, 8 warnings — PASS`（`/tmp/check748.log:91`）
- `match`：`matched 3490/3866 | L1 543→548`（+5，`/tmp/match748.log:269`）、semantic 41→36、population 不变（3490/3866）、partial 2713→2708
- `[LayoutDiff]`：layout=69 array=8 stack=184 const=789 non_layout=1651（items 2701，`/tmp/match748.log:265`）

| 函数 | 改动前 n_diff | 改动后 n_diff | 说明 |
|---|---|---|---|
| CCBSystem::Cleanup | 1 | **0（退出 partial）** | 本次改 |
| C2DSpark::CreateTrack | 1 | **0** | 本次改 |
| Config::FormatSectionPath | 1 | **0** | 本次改 |
| CCBSystem::ProcCoAttack | 1 | **0** | 本次改 |
| CCBRoleState::GetRoleExp | 2 | **0** | 本次改 |
| RoleSystem::GetFontColor | 1 | 1 | 不改（字节相等） |
| ScriptSystem::PassThrough | 1 | 1 | 不改（无 ret N） |
| Config::ReadINIInt | 1 | 1 | 不改（无 ret N） |
| RoleSystem::ScaleValue | 1 | 1 | 不改（无 ret N） |
| Object3D::Object3D | 2 | 2 | 不改（构造器无参） |
| PAL_GDB::GDB_LoadFile | 2 | 2 | 不改（无 ret N） |
| RoleSystem::GetActionByIndex | 2 | 0（不在 partial） | #744 已修，本卡未改；before 取自 13:53 的 census 快照 |

净效应：+5 L1，全部来自 5 条改动；无任何函数 n_diff 上升。
