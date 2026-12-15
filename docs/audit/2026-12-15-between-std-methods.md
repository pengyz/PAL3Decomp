# `between_std_methods` 87 条分类与先导候选

> 生成时间：`2026-12-15T05:05:00+08:00`；只读，未改 plan/annotations/pipeline。

## §0 结论

- 人口：`data/status/sub_no_decomp_triage.json` 的 `plan.reason == between_std_methods` **87** 条（不含 crt_init 6 / crt_runtime 3）。
- `game_logic` **82** / `compiler_glue` **5** / `unknown` **0**。
- 风险：L **41** / M **41** / H **5**；本表 L=低风险（唯一非平凡体、无未知 callee、无胶水形态），M=中风险（有 indirect callee 或未知 callee 或 total call≥4），H=高风险（纯 setter/调用壳/静态 guard）。
- 87 条均有 PE 首 16 字节；`this` 形 `8bf1/568bf1` 共 **26**，其余用 `ecx` 直接访问。
- 纯跳板（首条 `jmp`）**0**；重复体 **0**。`compiler_glue` 5 条均不是纯跳板，而是 vtable setter、static guard、调用壳。
- 建议先导出的 20 条在 §4，均 `game_logic`、风险 L，体内无未知 callee。

## §1 判据

- 人口=plan.reason=between_std_methods；每条按 VA 读 PE 16 字节，`size_estimate` 来自 `function_identity` 中下一个起点差（不是精确 size，故只作量级）。
- `this` 形只查首 16 字节是否含 `8b f1` 或 `56 8b f1`；没有该形态不等于不是 thiscall（很多函数直接用 ecx），分类不只看这一项。
- 调用统计窗口是 `min(size_estimate,256)` 字节，按 capstone 指令边界解码，遇 ret/jmp/无效即停；`direct` 只认 `.text` 内 `call imm32`，`indirect` 是 `call reg/[mem]`，其余 `.rdata`/下一函数地址不计。
- `game_logic`=有实现语义、被≥1游戏函数调用；`compiler_glue`=vtable setter/static guard/调用壳/纯跳板/__chkesp/atexit/ICF 共享体；`unknown`=证据不足。
- 风险只看导出动作本身：这些地址都在现有 `.text`，导出不新增 cpp 单元，故不直接改变 `231/231`；若体内直接 call 的目标不在 identity，增大 unresolved 风险。

## §2 87 条逐条

|#|name|VA|size_est|ref|calls(d+i)|this|pure|body16|class|risk|
|---:|---|---:|---:|---:|---:|---|---|---|---|---|
|1|`sub_4CE5C0`|0x004CE5C0|48|3|1|N|N|`56 57 8d b1 2c 09 00 00 bf 00 08 00 00 8a 46 fc`|game_logic|M|
|2|`sub_4B70B0`|0x004B70B0|432|2|0|N|N|`c7 01 b8 f3 56 00 c3 90 90 90 90 90 90 90 90 90`|compiler_glue|H|
|3|`sub_4D4EA0`|0x004D4EA0|64|2|0|N|N|`8b c1 83 ca ff 33 c9 89 48 04 88 48 08 89 48 10`|game_logic|L|
|4|`sub_511630`|0x00511630|352|2|3|Y|N|`56 8b f1 8b 8e 5c 02 00 00 85 c9 74 10 8b 01 6a`|game_logic|M|
|5|`sub_51A400`|0x0051A400|48|2|0|N|N|`8b d1 57 b9 06 00 00 00 33 c0 8d 7a 4c f3 ab 89`|game_logic|L|
|6|`sub_51B6E0`|0x0051B6E0|48|2|0|N|N|`8d 51 60 33 c0 83 c1 48 89 02 89 42 04 89 42 08`|game_logic|L|
|7|`sub_408010`|0x00408010|928|1|1|Y|N|`83 ec 0c 55 56 8b f1 bd 01 00 00 00 c7 44 24 10`|game_logic|M|
|8|`sub_4080F0`|0x004080F0|704|1|0|N|N|`83 ec 0c ba 01 00 00 00 d9 44 24 10 56 57 8b b9`|game_logic|L|
|9|`sub_41F8C0`|0x0041F8C0|304|1|8|Y|N|`55 56 8b f1 33 ed 8b 8e 84 00 00 00 89 ae 60 86`|game_logic|M|
|10|`sub_41FA90`|0x0041FA90|1552|1|7|N|N|`6a ff 68 9b f5 55 00 64 a1 00 00 00 00 50 64 89`|game_logic|M|
|11|`sub_420200`|0x00420200|112|1|0|N|N|`53 56 8b b1 e0 e0 00 00 33 c0 85 f6 57 7e 1f 66`|game_logic|L|
|12|`sub_420250`|0x00420250|32|1|0|N|N|`8b c1 33 c9 c7 00 d8 aa 56 00 89 48 0c 89 48 08`|compiler_glue|H|
|13|`sub_420380`|0x00420380|64|1|0|N|N|`8b 44 24 04 83 38 00 7d 06 c7 00 00 00 00 00 8b`|game_logic|L|
|14|`sub_4204B0`|0x004204B0|800|1|5|N|N|`8a 44 24 14 83 ec 3c 84 c0 53 55 56 57 8b f9 75`|game_logic|M|
|15|`sub_4206F0`|0x004206F0|224|1|1|Y|N|`53 56 33 d2 57 52 8b f1 83 ec 10 33 c9 8b 86 00`|game_logic|M|
|16|`sub_420730`|0x00420730|160|1|3|Y|N|`53 8b 1d ec 16 c1 00 55 56 85 db 57 8b f1 74 7d`|game_logic|M|
|17|`sub_426EB0`|0x00426EB0|11328|1|3|N|N|`64 a1 00 00 00 00 6a ff 68 89 f7 55 00 50 64 89`|game_logic|M|
|18|`sub_429A90`|0x00429A90|96|1|3|Y|N|`83 ec 4c 56 8b f1 8a 86 f4 00 00 00 3c 14 74 30`|game_logic|M|
|19|`sub_434760`|0x00434760|384|1|0|Y|N|`51 53 56 8b f1 57 8b 4c 24 14 33 db 8b 46 08 85`|game_logic|L|
|20|`sub_4947E0`|0x004947E0|1424|1|0|Y|N|`8b 44 24 04 83 ec 18 56 8b f1 3b 86 fc 55 03 00`|game_logic|L|
|21|`sub_494880`|0x00494880|1264|1|2|N|N|`83 ec 64 53 55 56 8b 74 24 74 57 8b f9 83 fe 05`|game_logic|L|
|22|`sub_495CA0`|0x00495CA0|4864|1|5|Y|N|`83 ec 74 53 55 8b ac 24 80 00 00 00 56 8b f1 8b`|game_logic|M|
|23|`sub_4B7020`|0x004B7020|16|1|0|N|N|`8b 41 58 c3 90 90 90 90 90 90 90 90 90 90 90 90`|game_logic|L|
|24|`sub_4B70C0`|0x004B70C0|416|1|0|N|N|`64 a1 00 00 00 00 8b 4c 24 04 6a ff 68 87 63 56`|game_logic|L|
|25|`sub_4B7220`|0x004B7220|64|1|2|N|N|`8a 0d 74 6f de 00 b0 01 84 c8 75 21 8a d1 b9 70`|compiler_glue|H|
|26|`sub_4B8290`|0x004B8290|1536|1|1|N|N|`e8 63 bf 09 00 25 01 00 00 80 79 05 48 83 c8 fe`|game_logic|M|
|27|`sub_4B8300`|0x004B8300|1424|1|3|N|N|`6a ff 68 48 64 56 00 64 a1 00 00 00 00 50 64 89`|game_logic|M|
|28|`sub_4B8570`|0x004B8570|800|1|2|N|N|`83 ec 10 56 57 8b f9 8b 77 08 4e e8 78 bc 09 00`|game_logic|M|
|29|`sub_4B9E50`|0x004B9E50|992|1|1|N|N|`83 ec 0c 8d 54 24 00 33 c0 52 50 c7 44 24 08 00`|game_logic|M|
|30|`sub_4BA150`|0x004BA150|224|1|3|N|N|`51 d9 44 24 08 53 55 56 8b 44 24 14 57 8b f9 d8`|game_logic|M|
|31|`sub_4BA270`|0x004BA270|672|1|3|Y|N|`53 56 8b f1 57 bb 04 00 00 00 8d be 18 01 00 00`|game_logic|M|
|32|`sub_4BA3D0`|0x004BA3D0|320|1|1|Y|N|`53 56 8b f1 57 b9 10 00 00 00 33 c0 8b fe bb 04`|game_logic|M|
|33|`sub_4BA770`|0x004BA770|144|1|2|Y|N|`83 ec 0c 8b 44 24 10 56 8b f1 c7 44 24 04 00 00`|game_logic|M|
|34|`sub_4BACA0`|0x004BACA0|448|1|13|N|N|`a1 98 a5 56 00 53 8b 1d 40 a5 56 00 56 57 8b 7c`|game_logic|M|
|35|`sub_4C55F0`|0x004C55F0|336|1|0|N|N|`53 8b d9 55 56 8b 4b 20 33 f6 85 c9 7e 23 8b 44`|game_logic|L|
|36|`sub_4C5910`|0x004C5910|576|1|2|N|N|`56 57 8b f9 33 f6 8b 87 14 01 00 00 85 c0 7e 13`|game_logic|M|
|37|`sub_4C5940`|0x004C5940|528|1|1|Y|N|`56 57 8b 7c 24 0c 8b f1 57 e8 02 02 00 00 84 c0`|game_logic|L|
|38|`sub_4C5980`|0x004C5980|464|1|2|N|N|`64 a1 00 00 00 00 6a ff 68 ab 66 56 00 50 64 89`|game_logic|M|
|39|`sub_4C5CD0`|0x004C5CD0|128|1|1|N|N|`53 8b d9 56 57 33 f6 8d 7b 10 6a 40 56 57 8b cb`|game_logic|M|
|40|`sub_4C5D00`|0x004C5D00|80|1|2|N|N|`53 8b d9 56 57 8d b3 20 80 01 00 bf 00 08 00 00`|game_logic|M|
|41|`sub_4C5FA0`|0x004C5FA0|144|1|0|N|N|`8b d1 53 81 ba 1c 80 01 00 ff 07 00 00 7d 15 33`|game_logic|L|
|42|`sub_4C60E0`|0x004C60E0|144|1|0|N|N|`53 55 8b 6c 24 0c 8b c1 56 8b 90 1c 80 01 00 8d`|game_logic|L|
|43|`sub_4C90C0`|0x004C90C0|416|1|4|Y|N|`83 ec 64 55 56 8b f1 57 8b 46 1c 8d 0c c0 8d 14`|game_logic|M|
|44|`sub_4C9320`|0x004C9320|528|1|0|N|N|`53 8b d9 55 56 8b 4b 20 33 f6 85 c9 7e 23 8b 44`|game_logic|L|
|45|`sub_4CAB30`|0x004CAB30|2160|1|0|N|N|`83 ec 08 53 55 8b 6c 24 18 33 db 85 ed 89 5c 24`|game_logic|L|
|46|`sub_4CABE0`|0x004CABE0|1984|1|3|Y|N|`81 ec 00 08 00 00 56 8b f1 8b 46 04 8b 08 8b 84`|game_logic|M|
|47|`sub_4CAC70`|0x004CAC70|1840|1|1|N|N|`83 ec 08 8b 41 70 8b 51 74 89 44 24 00 53 db 44`|game_logic|M|
|48|`sub_4CAD10`|0x004CAD10|1680|1|0|N|N|`83 ec 08 8b 41 74 53 55 56 57 33 ff 3b c7 89 7c`|game_logic|L|
|49|`sub_4CB000`|0x004CB000|928|1|0|N|N|`83 ec 08 8b 41 74 53 57 33 ff 33 db 40 85 c0 89`|game_logic|L|
|50|`sub_4CB0C0`|0x004CB0C0|736|1|0|N|N|`51 8b 41 74 53 57 33 ff 33 db 40 85 c0 7e 52 56`|game_logic|L|
|51|`sub_4CB130`|0x004CB130|624|1|0|N|N|`53 8b d9 55 56 8b 4b 20 33 f6 85 c9 7e 23 8b 44`|game_logic|L|
|52|`sub_4CCC60`|0x004CCC60|656|1|0|N|N|`83 ec 08 53 55 8b 6c 24 18 33 db 85 ed 89 5c 24`|game_logic|L|
|53|`sub_4CCD10`|0x004CCD10|480|1|3|Y|N|`81 ec 00 08 00 00 56 8b f1 8b 46 04 8b 08 8b 84`|game_logic|M|
|54|`sub_4CCDA0`|0x004CCDA0|336|1|1|Y|N|`83 ec 10 53 56 8b f1 33 db 89 5c 24 08 8b 46 74`|game_logic|M|
|55|`sub_4CD340`|0x004CD340|1184|1|0|N|N|`8b 41 18 56 8b 50 1c 89 51 18 8b 70 1c 33 d2 89`|game_logic|L|
|56|`sub_4CD3A0`|0x004CD3A0|1088|1|0|N|N|`8b 41 14 33 c9 3b c1 74 1b 88 48 18 89 48 0c 89`|game_logic|L|
|57|`sub_4CD3D0`|0x004CD3D0|1040|1|0|N|N|`83 ec 08 8b 54 24 0c 8b 41 1c 56 89 51 1c 8b 51`|game_logic|L|
|58|`sub_4CD500`|0x004CD500|736|1|1|N|N|`83 ec 78 55 56 57 8b f9 6a 15 8b 07 8b 08 8b 89`|game_logic|M|
|59|`sub_4CE030`|0x004CE030|160|1|1|N|N|`56 8b 74 24 08 8b 06 50 e8 93 ff ff ff 83 f8 ff`|game_logic|L|
|60|`sub_4CE7F0`|0x004CE7F0|656|1|0|N|N|`8b 44 24 04 55 8b c8 c1 e1 05 2b c8 8d 2c c8 8b`|game_logic|L|
|61|`sub_4CE8A0`|0x004CE8A0|480|1|0|N|N|`8b 44 24 04 57 8b c8 c1 e1 05 2b c8 8d 14 c8 c1`|game_logic|L|
|62|`sub_4CE970`|0x004CE970|272|1|0|N|N|`8b 4c 24 04 81 ec e0 03 00 00 8b c1 c1 e0 05 2b`|game_logic|L|
|63|`sub_4CEA40`|0x004CEA40|64|1|0|N|N|`8b 54 24 0c 56 8b 74 24 0c 57 b9 1f 00 00 00 33`|game_logic|L|
|64|`sub_4D1FD0`|0x004D1FD0|176|1|0|N|N|`83 ec 08 53 55 8b 6c 24 18 33 db 85 ed 89 5c 24`|game_logic|L|
|65|`sub_4D3010`|0x004D3010|336|1|0|N|N|`53 8b d9 55 56 8b 4b 20 33 f6 85 c9 7e 23 8b 44`|game_logic|L|
|66|`sub_4D35E0`|0x004D35E0|128|1|0|N|N|`8b 41 1c 56 8d 14 c0 8d 04 50 8b 51 18 8b 34 c2`|game_logic|L|
|67|`sub_4D36C0`|0x004D36C0|416|1|0|N|N|`53 8b d9 55 56 8b 4b 20 33 f6 85 c9 7e 23 8b 44`|game_logic|L|
|68|`sub_4D48B0`|0x004D48B0|320|1|0|N|N|`83 ec 10 d9 81 a0 10 00 00 d8 0d 0c aa 56 00 8b`|game_logic|L|
|69|`sub_4D4AB0`|0x004D4AB0|160|1|3|Y|N|`81 ec 00 08 00 00 56 8b f1 8b 46 04 8b 08 8b 84`|game_logic|M|
|70|`sub_4D5A00`|0x004D5A00|176|1|0|N|N|`56 33 d2 8b c2 be 08 00 00 00 c1 e0 18 a9 00 00`|game_logic|L|
|71|`sub_5057B0`|0x005057B0|80|1|1|Y|N|`53 56 57 8b 7c 24 10 8b f1 57 e8 d1 fa ff ff 8b`|game_logic|L|
|72|`sub_508460`|0x00508460|544|1|2|N|N|`6a ff 68 fc 6d 56 00 64 a1 00 00 00 00 50 64 89`|game_logic|M|
|73|`sub_511E20`|0x00511E20|96|1|2|N|N|`53 8b d9 56 57 8d 73 10 bf 0b 00 00 00 a1 6c a5`|game_logic|M|
|74|`sub_515C90`|0x00515C90|80|1|0|N|N|`8b 54 24 04 53 8b 5c 24 0c 55 8b 6c 24 14 56 57`|game_logic|L|
|75|`sub_516170`|0x00516170|864|1|0|N|N|`8b d1 53 56 57 33 f6 b9 68 01 00 00 33 c0 8d ba`|game_logic|L|
|76|`sub_5163D0`|0x005163D0|256|1|2|Y|N|`53 56 8b f1 57 33 c9 33 c0 51 ba 20 03 00 00 83`|game_logic|L|
|77|`sub_519180`|0x00519180|128|1|1|Y|N|`53 55 56 8b f1 33 c0 33 c9 8d ae 30 0a 00 00 33`|game_logic|M|
|78|`sub_51D5C0`|0x0051D5C0|48|1|1|N|N|`a1 ac 05 57 00 56 50 68 74 4a 89 01 68 60 05 59`|game_logic|M|
|79|`sub_523CD0`|0x00523CD0|400|1|3|Y|N|`56 8b f1 e8 d8 ff ff ff 83 f8 05 7c 1e 8b 8e d4`|game_logic|M|
|80|`sub_523D20`|0x00523D20|320|1|3|Y|N|`56 8b f1 e8 88 ff ff ff 83 f8 05 7c 1e 8b 8e d4`|game_logic|M|
|81|`sub_523D70`|0x00523D70|240|1|3|Y|N|`56 8b f1 e8 38 ff ff ff 83 f8 05 7c 1e 8b 8e d4`|game_logic|M|
|82|`sub_523DC0`|0x00523DC0|160|1|3|Y|N|`56 8b f1 e8 e8 fe ff ff 83 f8 05 7c 1e 8b 8e d4`|game_logic|M|
|83|`sub_523E10`|0x00523E10|80|1|3|Y|N|`56 8b f1 e8 98 fe ff ff 83 f8 05 7c 1e 8b 8e d4`|game_logic|M|
|84|`sub_53D1D0`|0x0053D1D0|16|1|1|N|N|`6a ff 6a 00 e8 c7 54 ef ff c3 90 90 90 90 90 90`|compiler_glue|H|
|85|`sub_53D2F0`|0x0053D2F0|160|1|0|N|N|`56 8b 71 14 33 c0 57 85 f6 7e 20 8b 7c 24 0c 85`|game_logic|L|
|86|`sub_53D460`|0x0053D460|288|1|7|N|N|`6a ff 68 cb 8d 56 00 64 a1 00 00 00 00 50 64 89`|game_logic|M|
|87|`sub_53DAD0`|0x0053DAD0|64|1|2|N|N|`8a 0d 58 3f 7b 01 b0 01 84 c8 75 21 8a d1 b9 d8`|compiler_glue|H|

## §3 编译器胶水 5 条

|name|VA|kind|body16|判据|
|---|---:|---|---|---|
|`sub_4B70B0`|0x004B70B0|vtable_setter_only|`c7 01 b8 f3 56 00 c3 90 90 90 90 90 90 90 90 90`|mov dword ptr [ecx], 0x56f3b8; ret |
|`sub_420250`|0x00420250|vtable_setter_plus_zero_ctor|`8b c1 33 c9 c7 00 d8 aa 56 00 89 48 0c 89 48 08`|mov eax, ecx; xor ecx, ecx; mov dword ptr [eax], 0x56aad8; mov dword ptr [eax + 0xc], ecx; mov dword ptr [eax + 8], ecx|
|`sub_4B7220`|0x004B7220|static_guard|`8a 0d 74 6f de 00 b0 01 84 c8 75 21 8a d1 b9 70`|mov cl, byte ptr [0xde6f74]; mov al, 1; test al, cl; jne 0x4b724d; mov dl, cl|
|`sub_53D1D0`|0x0053D1D0|call_only_wrapper|`6a ff 6a 00 e8 c7 54 ef ff c3 90 90 90 90 90 90`|push -1; push 0; call 0x4326a0; ret |
|`sub_53DAD0`|0x0053DAD0|static_guard|`8a 0d 58 3f 7b 01 b0 01 84 c8 75 21 8a d1 b9 d8`|mov cl, byte ptr [0x17b3f58]; mov al, 1; test al, cl; jne 0x53dafd; mov dl, cl|

## §4 建议先导出的前 20 条

|#|name|VA|ref|size_est|body_calls|unknown_callees|风险|首条指令|
|---:|---|---:|---:|---:|---:|---:|---|---|---|
|1|`sub_4D4EA0`|0x004D4EA0|2|64|0|0|L|`mov eax, ecx; or edx, 0xffffffff; xor ecx, ecx; mov dword ptr [eax + 4], ecx; mov byte ptr [eax + 8], cl`|
|2|`sub_51A400`|0x0051A400|2|48|0|0|L|`mov edx, ecx; push edi; mov ecx, 6; xor eax, eax; lea edi, [edx + 0x4c]`|
|3|`sub_51B6E0`|0x0051B6E0|2|48|0|0|L|`lea edx, [ecx + 0x60]; xor eax, eax; add ecx, 0x48; mov dword ptr [edx], eax; mov dword ptr [edx + 4], eax`|
|4|`sub_4CAB30`|0x004CAB30|1|2160|0|0|L|`sub esp, 8; push ebx; push ebp; mov ebp, dword ptr [esp + 0x18]; xor ebx, ebx`|
|5|`sub_4CAD10`|0x004CAD10|1|1680|0|0|L|`sub esp, 8; mov eax, dword ptr [ecx + 0x74]; push ebx; push ebp; push esi`|
|6|`sub_4947E0`|0x004947E0|1|1424|0|0|L|`mov eax, dword ptr [esp + 4]; sub esp, 0x18; push esi; mov esi, ecx; cmp eax, dword ptr [esi + 0x355fc]`|
|7|`sub_494880`|0x00494880|1|1264|2|0|L|`sub esp, 0x64; push ebx; push ebp; push esi; mov esi, dword ptr [esp + 0x74]`|
|8|`sub_4CD340`|0x004CD340|1|1184|0|0|L|`mov eax, dword ptr [ecx + 0x18]; push esi; mov edx, dword ptr [eax + 0x1c]; mov dword ptr [ecx + 0x18], edx; mov esi, dword ptr [eax + 0x1c]`|
|9|`sub_4CD3A0`|0x004CD3A0|1|1088|0|0|L|`mov eax, dword ptr [ecx + 0x14]; xor ecx, ecx; cmp eax, ecx; je 0x4cd3c4; mov byte ptr [eax + 0x18], cl`|
|10|`sub_4CD3D0`|0x004CD3D0|1|1040|0|0|L|`sub esp, 8; mov edx, dword ptr [esp + 0xc]; mov eax, dword ptr [ecx + 0x1c]; push esi; mov dword ptr [ecx + 0x1c], edx`|
|11|`sub_4CB000`|0x004CB000|1|928|0|0|L|`sub esp, 8; mov eax, dword ptr [ecx + 0x74]; push ebx; push edi; xor edi, edi`|
|12|`sub_516170`|0x00516170|1|864|0|0|L|`mov edx, ecx; push ebx; push esi; push edi; xor esi, esi`|
|13|`sub_4CB0C0`|0x004CB0C0|1|736|0|0|L|`push ecx; mov eax, dword ptr [ecx + 0x74]; push ebx; push edi; xor edi, edi`|
|14|`sub_4080F0`|0x004080F0|1|704|0|0|L|`sub esp, 0xc; mov edx, 1; fld dword ptr [esp + 0x10]; push esi; push edi`|
|15|`sub_4CCC60`|0x004CCC60|1|656|0|0|L|`sub esp, 8; push ebx; push ebp; mov ebp, dword ptr [esp + 0x18]; xor ebx, ebx`|
|16|`sub_4CE7F0`|0x004CE7F0|1|656|0|0|L|`mov eax, dword ptr [esp + 4]; push ebp; mov ecx, eax; shl ecx, 5; sub ecx, eax`|
|17|`sub_4CB130`|0x004CB130|1|624|0|0|L|`push ebx; mov ebx, ecx; push ebp; push esi; mov ecx, dword ptr [ebx + 0x20]`|
|18|`sub_4C5940`|0x004C5940|1|528|1|0|L|`push esi; push edi; mov edi, dword ptr [esp + 0xc]; mov esi, ecx; push edi`|
|19|`sub_4C9320`|0x004C9320|1|528|0|0|L|`push ebx; mov ebx, ecx; push ebp; push esi; mov ecx, dword ptr [ebx + 0x20]`|
|20|`sub_4CE8A0`|0x004CE8A0|1|480|0|0|L|`mov eax, dword ptr [esp + 4]; push edi; mov ecx, eax; shl ecx, 5; sub ecx, eax`|

**unknown=0 的说明**：87 条都有 ≥16 字节和可判入口形态，未出现“证据不足”样本。

**理由**：这 20 条均有唯一非平凡体、非 setter/guard/调用壳，且 `callee_not_in_identity` 为空；外部调用点数 1–3，导出收益/风险比最好。`sub_4CE5C0` 有 ref3 但体内 callee 0x34 不在 identity，归 M，不列入首批。
**unresolved/231 说明**：导出这些函数只是把已有 `.text` 地址补进导出面，不新增 `.cpp` 单元，故不会自行改变 `231/231`；直接 callee 均在 identity，**预计新增 unresolved=0**，但生产导出后仍应跑 `link_probe` 验证；不得把本条当已实测结论。

## §5 未列入 Top20 的 game_logic
- 其余 `game_logic` 含 M/H：体内有 identity 外 callee、call≥4 或风险不满足；按 §2 表逐个核，不批量导出。
