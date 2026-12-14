# 伪名下沉工单：`member_view` / `array_element` 归组到父对象（只读）

## §0 结论

三张表合计 **14** 条（#690 dword 5 + #691 byte 6 + #692 word 3；`member_view` 8 + `array_element` 6），去重后 14。动作分两类：
- `add_member`（真正新增结构体成员）：**5** 条（PalScript 4 + UIManager 1），合计 **20B**；1 条与现有成员冲突。
- `delete_pseudo`（全局数组元素：删伪名、引用改 `父数组+offset`）：**6** 条；不是新增成员。
- `pending_parent`（父对象不在注解/是数组自身）：**3** 条。

> checklist1 的 14 条覆盖只对 11 条可施工行成立；3 条 `UNRESOLVED` 单列待证、不计入工单。

## §1 来源与人口
| 来源 | member_view | array_element | 合计 |
|---|---:|---:|---:|
| `dword_triage.json` | 5 | 0 | 5 |
| `byte_triage.json` | 0 | 6 | 6 |
| `word_flt_unk_triage.json` | 3 | 0 | 3 |
| 合计 | 8 | 6 | 14 |

## §2 按父对象归组
| 父对象 | 类型 | 大小/span | 条数 | add_member | delete_pseudo | 新增字节 | 冲突 |
|---|---|---:|---:|---:|---:|---:|---:|
| `PalScript` | class | 2176 | 4 | 4 | 0 | 16 | 1 |
| `UIManager` | class | 3756 | 1 | 1 | 0 | 4 | 0 |
| `UNRESOLVED` | none | — | 3 | 0 | 0 | 0 | 0 |
| `byte_A00321` | global_array | 2 | 1 | 0 | 1 | 0 | 0 |
| `byte_A00324` | global_array | 220 | 1 | 0 | 1 | 0 | 0 |
| `byte_A01B00` | global_array | 4 | 2 | 0 | 2 | 0 | 0 |
| `g_pszMainEquipUICreateUIValueProcessTree` | global_array | 2 | 1 | 0 | 1 | 0 | 0 |
| `g_pszUpdateState` | global_array | 232392 | 1 | 0 | 1 | 0 | 0 |

## §3a 新增成员（add_member，5 条）
| # | VA | 伪名 | 父对象 | off | 新成员 | 类型 | 字节 | 证据 | 冲突 |
|---:|---|---|---|---:|---|---|---:|---|---|
| 1 | 0x00C10CCC | `dword_C10CCC` | `PalScript` | 0x364 | `待命名（禁地址后缀）` | `unsigned int` | 4 | 0x0040908F: `mov    DWORD PTR ds:0xc10ccc,ebx` | 否 |
| 2 | 0x00C10D50 | `dword_C10D50` | `PalScript` | 0x3E8 | `待命名（禁地址后缀）` | `unsigned int` | 4 | 0x004145CE: `mov    DWORD PTR ds:0xc10d50,ecx` | 否 |
| 3 | 0x00C10D88 | `dword_C10D88` | `PalScript` | 0x420 | `待命名（禁地址后缀）` | `unsigned int` | 4 | 0x00412429: `mov    DWORD PTR ds:0xc10d88,0x0` | 否 |
| 4 | 0x00C1109C | `dword_C1109C` | `PalScript` | 0x734 | `待命名（禁地址后缀）` | `unsigned int` | 4 | 0x00411765: `mov    ds:0xc1109c,eax` | 是: 现有成员 m_fSceneTileSize (float)；同址双姓名 flt_C1109C / alias g_fTileWidth@0x00c1109c，先做视图归一 |
| 5 | 0x00C11760 | `dword_C11760` | `UIManager` | 0x8 | `待命名（禁地址后缀）` | `unsigned int` | 4 | 0x4B6E6A: `mov eax,ds:0xc11760`；0x4B6EEF: `mov edx,DWORD PTR ds:0xc11760`（#690 只给 reads=2，站点本卡补） | 否 |

## §3b 删除伪名 + 引用改父数组（delete_pseudo，6 条）
| # | VA | 伪名 | 父数组 | off | 动作 | 元素类型 | 证据 | 冲突 |
|---:|---|---|---|---:|---|---|---|---|
| 1 | 0x00A00322 | `byte_A00322` | `byte_A00321` | 0x1 | 删伪名；引用改 `byte_A00321+0x1` | `—` | VA 落在 byte_A00321 的 char[2] 内，偏移 0x1 | 否 |
| 2 | 0x00A00603 | `byte_A00603` | `g_pszMainEquipUICreateUIValueProcessTree` | 0x1 | 删伪名；引用改 `g_pszMainEquipUICreateUIValueProcessTree+0x1` | `—` | VA 落在 g_pszMainEquipUICreateUIValueProcessTree 的 char[2] 内，偏移 0x1 | 否 |
| 3 | 0x00A01B25 | `byte_A01B25` | `g_pszUpdateState` | 0x1 | 删伪名；引用改 `g_pszUpdateState+0x1` | `—` | VA 落在 g_pszUpdateState 的 char[232392] 内，偏移 0x1 | 否 |
| 4 | 0x00A01B02 | `unk_A01B02` | `byte_A01B00` | 0x2 | 删伪名；引用改 `byte_A01B00+0x2` | `—` | 无直接绝对访问；父对象 `byte_A01B00+0x2`（4B 区间） | 否 |
| 5 | 0x00A01B03 | `unk_A01B03` | `byte_A01B00` | 0x3 | 删伪名；引用改 `byte_A01B00+0x3` | `—` | 无直接绝对访问；父对象 `byte_A01B00+0x3`（4B 区间） | 否 |
| 6 | 0x00A00336 | `word_A00336` | `byte_A00324` | 0x12 | 删伪名；引用改 `byte_A00324+0x12` | `—` | 无直接绝对访问；父对象 `byte_A00324+0x12`（220B 区间） | 否 |

## §4 父对象待证/基址项（pending_parent，3 条，不施工）
- `byte_A00321` `0x00A00321`：#668 table_base_ref; 被当作表/数组基址，不是独立标量；当前注解无父对象，保留待证，不硬造父类。
- `byte_A00324` `0x00A00324`：#668 table_base_ref; 被当作表/数组基址，不是独立标量；当前注解无父对象，保留待证，不硬造父类。
- `byte_DBA0AC` `0x00DBA0AC`：#668 table_base_ref; 被当作表/数组基址，不是独立标量；当前注解无父对象，保留待证，不硬造父类。

## §5 执行顺序建议
1. 先 `PalScript` 4 条 add_member（4×4B）；`m_unk_0x734` 与 `m_fSceneTileSize` float 同址，先做 `flt_C1109C`/`g_fTileWidth` 视图归一，禁止直接改名覆盖。
2. 再 `UIManager` 1 条 add_member（+8，4B）；父对象 3756B，不越界。
3. 再 5 个 global_array 父对象上的 6 条 delete_pseudo：删伪名，引用统一改 `父数组+offset`；不新增成员。
4. 3 个 pending_parent 不施工（`byte_A00321`/`byte_A00324` 是父数组自身、`byte_DBA0AC` 注解是 `unsigned __int8*`），回退分类待证。

## §6 只读边界
- 本卡只新增 doc+JSON；未改 `data/annotations/**`，未跑 `codegen`/`probe`/`match`。