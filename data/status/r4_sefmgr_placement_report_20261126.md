# R4 实施 A：ScreenEffectMgr 洞区落位（首版 T1+T2）交付报告

- 卡：#13 `tsk_01M8C1SQBVVEQ6AWJ98NMY`（PMO 于 22:07 判「作废，改用 #15」，但未释放 owner，导致 #15/#16 无法 claim；本报告按「已完成内容」提交，供 PMO 决定落到 #13 还是 #15）
- 日期：2026-11-26 22:47
- 本批边界（Thread seq1 声明）：T1 `0x454–0x58DC0` ParticleEffect 362,860B；T2 `0xA4/0xA8 + 0xB0–0x454` 940B；合计 **363,800B**。留白（本批不动，证据不足）：`0x90–0x94` 4B、`0x98–0xA4` 12B、`0xAC` 4B = 20B；头区 `0x4–0x90` 归属矛盾（ev_0006）不在本批。

## 1. 落位结果（10 个成员，全部 evidence_level=A）

文件：`data/annotations/structs/ScreenEffectMgr.json`（+60 行，只追加，未重排既有成员）。
脚本（可复跑、幂等、干跑默认）：`data/status/archive/r4_screen_effect_placement_20261126.py`。

| 偏移 | 类型 | 名称 | 关键 A 级证据（地址可 objdump 复现） |
|---|---|---|---|
| 0xa4 | int | m_nGeometryReady | ctor `0x4BEE8C movl $0,0xa4`；LoadResources `0x4BF11B movl $1,0xa4`；CleanupTextures `0x4BF19E` 清 0 |
| 0xa8 | gbRenderEffect * | m_pGeomRenderEffect | ctor `0x4BEF07` 置 0；`0x4BF0ED` 存 NewRenderEffect 返回值；`0x4BF17D/0x4BF189` 取回/释放 |
| 0xb0 | gbGeomQuad[6] | m_ringQuadsLarge | ctor `0x4BEE96 lea 0xb0` + 6×(`call 0x401810` + `add $0x44`)；6×68=0x198 ⇒ 0x248 闭合 |
| 0x248 | gbGeomQuad[6] | m_ringQuadsSmall | ctor `0x4BEEB7 lea 0x248` 同构；⇒ 0x3E0 闭合 |
| 0x3e0 | gbGeomQuad | m_singleQuad | ctor `0x4BEED9 lea 0x3e0` + 4×(`call *0x56a56c` + `add $0xc`) 构造 gbVec3D[4]；color@0x420（Render `0x4BF4C4`）；⇒ 0x424 |
| 0x424 | float | m_fAnimTime | UpdateAnimation `0x4BF519 fadds`/`0x4BF51F fsts`；`0x4BF531` 重置 4.0f（0x40800000） |
| 0x428 | float | m_fAnimSpeed | `0x4BF587 fstps 0x428`；Render `0x4BF3CE lea 0x428` |
| 0x42c | float[6] | m_aAnimCurve | `0x4BF593 lea 0x42c` + `0x4BF610 add $0x8` ×3（cur 0x42C/0x434/0x43C，派生 0x430/0x438/0x440）；GetPageIndex `0x4BF695 rep stos` ecx=8 从 0x424 清 8 dword |
| 0x444 | int[4] | m_aAnimFlags | `0x4BF53B` 写 0x444=1、`0x4BF572` 读比较；`0x4BF58D lea 0x448` + `add $0x4` 三元素；GetPageIndex `0x4BF69A add $0x444` 清 4 dword ⇒ 0x454 |
| 0x454 | ParticleEffect | m_particleEffect | ctor `0x4BEEF2 lea 0x454` + `0x4BEEF8 call 0x4bc760`；0x454+362860=0x58DC0=363968 与工厂 `0x4B7121 push $0x58dc0` 闭合 |

命名说明：初版 `m_ringQuadsA/B` 被 check 的伪语义门禁拦下（「尾部大写单字母 A–E = CachedA/B 族残种形态，禁止新增」），改为 `m_ringQuadsLarge/Small`，source 明确「仅指 GenerateRingMesh 半径对 41.0/28.0 大于 34.0/18.0，不声称外/内环语义」。

## 2. 门禁与读数

| 项 | 结果 | 证据 |
|---|---|---|
| `cli.py check` | **PASS**：0 new errors + 37 frozen(advisory), 110 warnings，EXIT=0 | 22:16 复跑；无 ScreenEffectMgr 相关 WARN；MemberExtent 仍只有既存 scVARIANT_data 越界 1 个（本批成员末端=0x58DC0=binary_size，不越界） |
| apply | rc=0 / 18.5s | `data/status/archive/r4_sefmgr_loop_20261126.log` |
| export | rc=0 / 152.2s | 同上 |
| codegen all | rc=1（已知恒红，非本卡） | 同上 |
| probe all | rc=1 —— **外部原因**：`tools/regression_detector.py --check --report` 显示「新失败 0」，真新增错误全在 `pal3/src/Misc/SaleUI.cpp`（C2107×4 + C2102×2，L755/L756/L9268，属 #9 SaleUI 落位）；同时 `pal3/src/Misc/RoleStatePanel.cpp` 由失败转成功（C2440 −4），S2 157→**158/229** | regression report 22:05 |
| match | rc=0；`matched 1152/1262 | L1 189 | partial 827 | unmatched 245 | unresolved-synth 136`；`[metric] L1 字节 8196 / 重定位覆盖 2308 (28.2%) / 隐藏差异 1646 (20.1% L1 / 71.3% reloc)`；`ScreenEffectMgr.cpp funcs=42 matched=30 L1=2 partial=27`；**无丢失函数、无新增 L1、无 REGRESSION** | `data/status/archive/r4_sefmgr_match_20261126.log`（22:45，RC=0） |
| L1 棘轮 | previous 189 → current 189（未退化）；semantic 12→13；population matched 1152/1259 → 1152/1262（+3 符号，来自外部单元恢复） | 同上 :195–199 |
| 基线 | **未执行 `--rebaseline`**，L1 锚点保持 189；match 按管线默认把 rows 刷新到当前 population（sha 由 f3aa8279… 变为 ab38aba6…），rebaseline 字段仍是 R2@14:17:46 | `git diff --stat data/status/s4_baseline.json` + 文件头 `rebaseline.at` |

## 3. census v3 逐段闭合

重跑：`python3 tools/census_struct_holes.py`（22:15）。产物 `data/status/struct_holes_20261125.json`，本批快照 `data/status/archive/struct_holes_after_sefmgr_20261126.json`。

| 段 | 偏移–长度 | 下降字节 | 闭合 |
|---|---|---|---|
| T1 | 0x454–0x58DC0 362,860B | 362,860 | ✅ |
| T2-a | 0xB0–0x248 408B | 408 | ✅ |
| T2-b | 0x248–0x3E0 408B | 408 | ✅ |
| T2-c | 0x3E0–0x424 68B | 68 | ✅ |
| T2-d | 0x424–0x454 48B | 48 | ✅ |
| T2-e | 0xA4 + 0xA8 = 8B | 8 | ✅ |
| 合计 | | **363,800** | 与批次清单和值精确相等 |

结果：ScreenEffectMgr `members 16→26`，`holes [[0x90,0x94,4],[0x98,0xa4,12],[0xac,0xb0,4]]`，`hole_bytes 363,820 → 20`（**仅剩声明的 20B 留白**）；全库洞字节 `1,239,032 → 875,232`（差 363,800）。`size 363968` 不变。

## 4. 未覆盖 / 后续

- `0x90–0x94`（4B）、`0x98–0xA4`（12B）、`0xAC`（4B）：无读写或唯一零写无消费点，本批留白，不命名（下一步逐案 IDA UDT 取证）。
- 头区 `0x4–0x90` 归属矛盾（ev_0006：ctor 调 PAL3VisNode ctor 与注解 bases 空/vtable base=UIRoleDialog 冲突）：不在本批，需单独裁决。
- `ParticleEffect` 自身仍有 1 洞 4B（0x58950–0x58954，非本批）。
- 外部红：`SaleUI.cpp` 6 条真新增错误（#9 在途）；S2 已 158/229。

## 5. 复现命令

```bash
python3 data/status/archive/r4_screen_effect_placement_20261126.py            # 干跑
python3 data/status/archive/r4_screen_effect_placement_20261126.py --apply    # 写盘（幂等）
python3 pipeline/cli.py check
python3 pipeline/cli.py loop        # 本环境会因 SaleUI 外部红在 probe 早停
python3 pipeline/cli.py match       # 本批实证：L1 189 稳定、ScreenEffectMgr L1=2
python3 tools/census_struct_holes.py
```
