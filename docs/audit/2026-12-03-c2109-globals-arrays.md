# C2109 落点 A：6 个“数组基”的导出/字面量/下标证据（结论：A 不成立，停手转 C）

Task: #314（`tsk_01M8V9Y8EQW4G1YWY2EBBJ`）
结论：按 lead seq3 的 A 边界逐条校验，**卡在条件 3（下标上界）**：`0x56B77C` 存在下标可达 5 的站点（`v4 > 5` 才钳到 5，随后 `dword_56B77C[Color]`），N=5 不成立。按 lead 指示“立刻停手、按 C 交证据”。另外实测发现即使写 `literal_pool int[5]`，导出层仍把六个地址标回 `skip`，消费链（`export_full.py` 的 rdata 名字前缀规则）才是产品不变化的直接原因。

## 1. 六个地址的真实状态（导出 + 字面量池）

`asm/pal3/ida_structs.json._globals`（export 产物；apply/export 后复核仍同）：

| 地址 | 导出 name | 导出 type | skip_reason |
|---|---|---|---|
| 0x0056B3C8 | dword_56B3C8 | `skip` | rdata:compiler_generated |
| 0x0056B608 | dword_56B608 | `skip` | rdata:compiler_generated |
| 0x0056B6F0 | dword_56B6F0 | `skip` | rdata:compiler_generated |
| 0x0056B77C | dword_56B77C | `skip` | rdata:compiler_generated |
| 0x0056D5F0 | dword_56D5F0 | `skip` | rdata:compiler_generated |
| 0x0056E148 | dword_56E148 | `skip` | rdata:compiler_generated |

`data/annotations/literal_pool.json.entries` 同址原文（只有 type/_binary_evidence，**没有** `ida_name`/`_value_preview`，不是字符串）：

```
0x0056b3c8 {'type': 'DWORD', '_binary_evidence': 'raw=18010000 classified=dword'}
0x0056b608 {'type': 'DWORD', '_binary_evidence': 'raw=18010000 classified=dword'}
0x0056b6f0 {'type': 'DWORD', '_binary_evidence': 'raw=18010000 classified=dword'}
0x0056b77c {'type': 'DWORD', '_binary_evidence': 'raw=28030000 classified=dword'}
0x0056d5f0 {'type': 'DWORD', '_binary_evidence': 'raw=00ab0cab classified=dword'}
0x0056e148 {'type': 'DWORD', '_binary_evidence': 'raw=00ab00ab classified=dword'}
```

## 2. 长度证据（PE 直读，仍成立）

VA−ImageBase 定位，连续读 6 个 dword：

| 地址 | 连续 5 dword | 第 6 dword（换族） | 第 6 dword 地址 |
|---|---|---|---|
| 0x0056B3C8 | 0x118,0x119,0x120,0x121,0x122 | 0x005B7360 | 0x0056B3DC |
| 0x0056B608 | 0x118,0x119,0x120,0x121,0x122 | 0x005B7360 | 0x0056B61C |
| 0x0056B6F0 | 0x118,0x119,0x120,0x121,0x122 | 0x005B7360 | 0x0056B704 |
| 0x0056B77C | 0x328,0x329,0x330,0x331,0x332 | 0x00000000 | 0x0056B790 |
| 0x0056D5F0 | 0xAB0CAB00,0xAB0CAB01,0xAB0CAB02,0xAB0CAB03,0xAB0CAB04 | 0x00A00112 | 0x0056D604 |
| 0x0056E148 | 0xAB00AB00,0xAB00AB01,0xAB00AB02,0xAB00AB03,0xAB00AB04 | 0x00A00112 | 0x0056E15C |

完整 hexdump（前 5 dword + 第 6 dword 起始）：

```
0x56b3c8: 18 01 00 00 19 01 00 00 20 01 00 00 21 01 00 00 22 01 00 00 | 60 73 5b 00
0x56b608: 18 01 00 00 19 01 00 00 20 01 00 00 21 01 00 00 22 01 00 00 | 60 73 5b 00
0x56b6f0: 18 01 00 00 19 01 00 00 20 01 00 00 21 01 00 00 22 01 00 00 | 60 73 5b 00
0x56b77c: 28 03 00 00 29 03 00 00 30 03 00 00 31 03 00 00 32 03 00 00 | 00 00 00 00
0x56d5f0: 00 ab 0c ab 01 ab 0c ab 02 ab 0c ab 03 ab 0c ab 04 ab 0c ab | 12 01 a0 00
0x56e148: 00 ab 00 ab 01 ab 00 ab 02 ab 00 ab 03 ab 00 ab 04 ab 00 ab | 12 01 a0 00
```

`*4+addr` 步长指令：`0x45c1e0 [eax*4+0x56b3c8]`、`0x46e734 [eax*4+0x56b608]`、`0x474a71 [ecx*4+0x56b77c]`、`0x491ecf [ebx*4+0x56d5f0]`、`0x499c6f [edi*4+0x56e148]`；`0x56B6F0` 只有 `decomp dword_56B6F0[v2]` + `0x47174a mov ecx,[ebp+0x56b6f0]`（步长 C 级）。

## 3. 条件 3（下标上界）逐条核对

decomp 站点（`asm/pal3/decomp/*.json`）：

| 表 | 函数 | 行 | 下标表达式 | 上界证据 | 判定 |
|---|---|---|---|---|---|
| 0x56B6F0 | LineupUI::InitListView | 189,201,211,221,231,241 | `v2` | 同函数 `249 ++v2` / `253 while (v2 < 5)` | 0..4，可落 |
| 0x56B608 | PropUI::InitPlayerList | 350 | `this->i` | `199 i=0` / `364 while (v33 < 5)`（另有 339 起第二循环） | 0..4，可落 |
| 0x56D5F0 | MainPropUI::OnMessage | 99 | `m_nSlotLoopIndex` | `95 =0` / `116 while (v10 < 5)` | OnMessage 可落；但 HandleKeyInput 20/27 的 `NextValid/v5` 来自 `FindNextValid/ProcessSlotCounter`，UIBigMap::GetChildCount 96 的 `nVal` 是入参，范围未证 | 未证，不落 |
| 0x56B77C | LineupUI::GetUpdateFlag | 32,44 | `m_wndcolor.Color` | `37 v4 = Color+1` / `39 if (v4 > 5) Color = 5` ⇒ 可达 5 | **i≥5，条件 3 杀手** |
| 0x56B3C8 | SaleUI::InitCombatUI | 455 | `v36` | `450 v36 = *(view+20)`，范围未证 | 未证，不落 |
| 0x56E148 | EquipUI::NavigateSlots / OnMessage / UITitle_XJTM | 23,40 / 326,677 / 96 | `PrevSlot`、`m_unk_0x26c[8]`、`v36/v33`、`nVal` | PrevSlot/v36/nVal 范围未证 | 未证，不落 |

`0x56B77C` 原始站点（decomp）：

```
25:       v3 = this->m_btnPar2[76]._element.m_wndcolor.Color - 1;
27:       if ( v3 < 0 ) ...
32:       dword_56B77C[this->m_btnPar2[76]._element.m_wndcolor.Color],
37:       v4 = this->m_btnPar2[76]._element.m_wndcolor.Color + 1;
39:       if ( v4 > 5 )
40:         this->m_btnPar2[76]._element.m_wndcolor.Color = 5;
44:       dword_56B77C[this->m_btnPar2[76]._element.m_wndcolor.Color],
```

即 Color 可以等于 5，而表只有 5 个 dword（下标 0..4）；第 6 个 dword 是 0。⇒ `0x56B77C` 标 `int[5]` 不成立，按 lead 条件 3 回退该条。

## 4. A 的实测尝试（literal_pool 注入 + apply/export）

为验证消费链，曾在 `literal_pool.json` 把 `0x56B6F0/0x56B608` 两条改 `int[5]` 并补 hexdump，随后：

1. `python3 pipeline/cli.py check`：`0 new errors + 19 frozen(advisory), 111 warnings — PASS`。
2. `python3 tools/run_apply_export_idalib.py`：RC=0（`Types exported: 907 structs, 67 enums`）。
3. 导出后 `ida_structs.json._globals` 这两条**仍是** `type=skip / skip_reason=rdata:compiler_generated`。原因：`pipeline/ida/export_full.py:1329-1344` 对 `.rdata` 中名字以 `dword_/byte_/.../a` 开头的全局**无条件覆盖**为 `skip`，与 IDB 类型无关。
4. 因此 `generate_globals_cpp()` 拿不到 `int[5]`，`stage4_substitution.py:66-105` 继续把 skip 全局内联为初值，生成物仍是 `0x118[...]`；**条件 4 不可能达成**（除非改 export 名字过滤/新全局名，均不在本卡写域）。

按 lead“条件 3 不过立刻停手按 C 交证据”的指示，已把 `literal_pool.json` 两条实验改动全部回退（`/tmp/literal_pool_314_before.json` 恢复，`git status` 中 annotations 只剩他人未提交改动）；`globals.json` 保持开工前状态（六条未落地）。

## 5. 读数

- `python3 pipeline/cli.py check`（回退后）：`0 new errors + 19 frozen(advisory), 111 warnings — PASS`。
- `data/status/probe_census.json`（19:59:30）：`total 229 / ok 169 / fail_own 60 / imported-only 0`，`sum_errors=504`，`C2109=52`。
- 生成树内容哈希（排除 `_manifest.json`，`pal3/src` 全文件）：`0f3f4ceafc5741eecab305f08287821094669315847f3e4a199666580aeabff3`（apply/export 后、未跑 codegen；本卡无产品落地）。
- 卡面要求 `ok≥170` 未达（当前 169，且为并发重建后的现状，不归因本卡）。

## 6. 缺口与后续

- `0x56A898`、`0x56FE98`：只有 3 个 dword（3,3,3），第 4 dword 是否同表不可证；保持缺口。
- 后续正确路线（新卡）：
  1. **export 层**：不要对“被 `*4+addr` 引用的 .rdata 表”按名字前缀覆盖 `skip`，保留真实类型；或
  2. **生成器层**：`_try_literal_replacement()` 遇到被下标访问的 skip 符号不内联，改为保留符号+数组长度（长度源可用本 doc §2 证据）；或
  3. 给这些表一个非 `dword_` 前缀语义名（需正名卡），绕过 export 前缀过滤。
- `0x56B77C` 的 N=5 已证伪；若后续要建表，必须解释下标 5 的语义（第 6 个 dword=0 可能是哨兵），不能直接标 `int[5]`。

## 7. 复跑命令

```
python3 -c "import json;d=json.load(open('asm/pal3/ida_structs.json'))['_globals'];print({k:d[k] for k in d if k in ('0x56b6f0','0x56b608','0x56b3c8','0x56b77c','0x56d5f0','0x56e148')})"
python3 -c "import json;e=json.load(open('data/annotations/literal_pool.json'))['entries'];print({a:e.get(a) for a in ('0x0056b3c8','0x0056b608','0x0056b6f0','0x0056b77c','0x0056d5f0','0x0056e148')})"
python3 pipeline/cli.py check | tail -3
python3 tools/run_apply_export_idalib.py
```
