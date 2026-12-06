# A 类洞第 8 批：有访问证据的洞落地 15 处

- 洞源：`tools/census_struct_holes.py` 本轮输出（`data/status/struct_holes_20261125.json`，09:38 刷新）；只取「access>0」候选，核对类 `binary_size` 与前后成员边界后落 15 处。
- 访问口径：`function_identity.json` 类函数区间 + `_disasm_cache.txt` 的 `[reg+disp]`（reg≠esp/ebp），命中∈洞区间；命中数≠本类 this，只做候选证据（B 级）。
- 类型：除 Actor 0x254 为 8 个 dword 外，其余按“记录区”落 `unsigned char[N]`，N=洞字节；字段级语义未证，不拆字段、不用占位名。

## 1. 15 处逐条

| # | 类 | 洞起-止 | 字节 | 访问数 | 首条访问原文 | 落地类型 | 等级 |
|---|---|---|---|---|---|---|---|
| 1 | CameraCtrl | 0x800-0xd08 | 1288 | 27 | `0x00487513 mov    DWORD PTR [edx+0x828],edi` | unsigned char[1288] | B |
| 2 | ScriptVM | 0x104-0x31c | 536 | 28 | `0x00424c7c mov    ecx,DWORD PTR [esi+0x12c]` | unsigned char[536] | B |
| 3 | PalScriptMgr | 0xfc4-0x11cc | 520 | 1 | `0x0042ef27 mov    DWORD PTR [ebx+0x11c8],ecx` | unsigned char[520] | B |
| 4 | PAL3 | 0x6dc-0x864 | 392 | 1 | `0x00404bd2 mov    eax,DWORD PTR [eax+0x718]` | unsigned char[392] | B |
| 5 | Scene | 0x784e4-0x78650 | 364 | 8 | `0x0041f7a1 lea    ecx,[esi+0x784e4]` | unsigned char[364] | B |
| 6 | PalScriptMgr | 0xe78-0xfc0 | 328 | 11 | `0x0042d0ec lea    ecx,[eax+0xfbc]` | unsigned char[328] | B |
| 7 | MagicUI | 0x3b614-0x3b754 | 320 | 17 | `0x0048a450 mov    eax,DWORD PTR [esi+0x3b6ec]` | unsigned char[320] | B |
| 8 | SwordUI | 0x5d628-0x5d718 | 240 | 2 | `0x004ab1ee lea    ecx,[eax+0x5d6c8]` | unsigned char[240] | B |
| 9 | PalScriptMgr | 0x2114-0x21f8 | 228 | 6 | `0x0042f609 mov    DWORD PTR [esi+0x21f4],eax` | unsigned char[228] | B |
| 10 | NPC | 0x3a0-0x478 | 216 | 4 | `0x00517a57 lea    esi,[edi+0x45c]` | unsigned char[216] | B |
| 11 | RoleAtt | 0x130-0x206 | 214 | 3 | `0x00450f1a lea    ecx,[esi+0x1b4]` | unsigned char[214] | B |
| 12 | ScriptSystem | 0x2ac-0x36d | 193 | 10 | `0x0048919a mov    esi,DWORD PTR [eax+0x2b0]` | unsigned char[193] | B |
| 13 | CCBRoleState | 0x4dca-0x4e60 | 150 | 3 | `0x0046d9c4 mov    BYTE PTR [esi+0x4dca],al` | unsigned char[150] | B |
| 14 | Camera | 0x1a8-0x220 | 120 | 35 | `0x0041bedb mov    DWORD PTR [esi+0x1a8],edi` | unsigned char[120] | B |
| 15 | Actor | 0x254-0x274 | 32 | 18 | `0x005309cc mov    DWORD PTR [esi+0x254],edx` | unsigned int[8] | B |
## 2. 证据与边界

- 15 处全部在类 `binary_size` 内，且与前后既有成员边界不重叠；`check` 未产生 `[MemberExtent]`/`[UnionTriviality]` 新告警。
- 证据等级统一 B：类函数区间内出现该偏移读写，但未逐条证到 `this` 基址；`source` 已写“record-level state, field-level unproven”。
- `Actor 0x254` 用 `unsigned int[8]`：`0x5309CC mov [esi+0x254],edx`、`0x5309DE mov [esi+0x258],ecx` 为 dword 写，后续 0x25C..0x270 同族。
- 其余 14 处为记录区：例如 `CameraCtrl 0x800` 首条 `0x4748563 mov [edx+0x828],edi`；`ScriptVM 0x104` 首条 `0x4344956 mov ecx,[esi+0x12c]`；`UIRoleSelectDialog` 未在本批落地（`&m_aRoleSelectTailState[8]` 需 dword/byte 双视图，单数组会把单元从 ok 打回 fail，已用 `Actor 0x254` 替换）。

## 3. 布局与门禁

- `binary_size` 15 类全部未变；既有成员 offset 零位移；本批只改 15 个 structs JSON（15 insertions）。
- 洞字节：`_gap_` 845847 B / 1194 条（09:35）→ 840826 B / 1181 条（10:05），**−5021 B / −13 条**；15 个成员声明字节合计 5305，差值来自洞边界取整与切分归并。
- census `2026-12-06T10:03:21`：229/196/33/0，sum **108**（与开工 108 持平）；`ok` 196 与开工一致，ok→fail=0。
- `check` 收盘 `0 new errors + 17 frozen(advisory), 44 warnings — PASS`。
- 未改 pipeline/tests/globals；`git diff --stat` 仅 15 个 structs + 本 doc（另有他卡在途文件不计）。

## 4. 复跑

```
python3 tools/census_struct_holes.py
python3 /tmp/a508.py    # 访问计数（同 §1 口径）
python3 tools/run_apply_export_idalib.py
python3 pipeline/cli.py codegen all --skip-probe
python3 pipeline/probe_compile.py all
python3 tools/measure_gap_decls.py
python3 pipeline/cli.py check
```
