# tools/pdb — MSVC 6 PDB 2.0 自解析

无第三方依赖（仅 Python 标准库）。用于把 `original/PAL3A.pdb`（PDB 2.0，非 PDB7）导出为 JSON。

```bash
# 导出（唯一产物落 data/pdb/）
python tools/pdb/export_pdb2.py --out data/pdb/pdb_v2_export.json
# 六维对账：默认写 /tmp/pdb_diff.json（不碰仓库内文件）
python tools/pdb/build_diff.py
# 复核复跑：一律写到 /tmp
python tools/pdb/build_diff.py --out /tmp/pdb_diff.json
# 确需更新库内派生物才显式写回（sha 随 generated_at 变）
python tools/pdb/build_diff.py --write
```

## 复跑纪律（#94）

- `build_diff.py` **默认写 `/tmp/pdb_diff.json`**（不碰仓库内文件）；`--out PATH` 写指定路径，但目标在仓库内时**一律拒绝**（防止复跑覆盖验收锚点）；写库只用 `--write`，且 `--out` 与 `--write` 互斥。
- `data/status/pdb_real_vs_xml_20261129.json` 是**可再生派生物**（内容可由 `export_pdb2.py` + `build_diff.py` 从 `original/PAL3A.pdb` 重算），sha 随 `generated_at` 变，**不作为证据原件**；原始证据是 `original/PAL3A.pdb`。
- 复核任何“盘上件 sha”前先确认它是不是派生物；被复跑刷新过 `generated_at` 不等于交付被污染。

格式要点（本机实测）：

- 容器：44 字节 signature（`...database2.00\r\n\x1aJG\0\0`），u32 page_size、u16 页数、u32 root_size；root 流 = u16 流数 + 每流 size，再每流 u16 页表。
- TPI 记录帧 `[u16 len][body]`，body 首 u16 为 leaf；PDB2/CV2 编号与 CV4 不同（LF_CLASS=0x1004、LF_MFUNCTION=0x1009…）。
- fieldlist 子记录用 LF_PADn（0xf1/0xf2/0xf3 = 前进 1/2/3 字节）；LF_METHOD 在 attr&0x10（virtual）时多一个 u32。
- 函数符号在模块符号流：8×u32 头 + seg u16 + flags u8 + namelen u8 + name。
- 全局 pub：符号流 type=0x1009，payload = flags u32 / off u32 / seg u16 / namelen u8 / name；流内混入其他符号族，用锚点+重同步扫描。

当前残量：fieldlist unknown 443 条、解析异常 51 次、枚举值差 87、静态成员差 69（均有记录，不静默丢弃）。

## 成员宽度口径（data_members[].size / bitfield）

`size` 由 `type_index` 解析：指针 4；数组 = `LF_ARRAY` 记录的 size；结构/联合取 `LF_CLASS|LF_STRUCTURE|LF_UNION` 的 size；枚举取底层类型宽；`LF_MODIFIER` 透传；基本类型查 `BASE_SIZE`；`LF_PROCEDURE|LF_MFUNCTION` 当数据成员时按指针 4。解析不出写 `null`（不省键），并在 `meta.counts.unresolved_width` 计数、`meta.counts.unresolved_width_sample` 给 20 条样本；顶层 `types` 表（1198 条）给出每个被引用的 `type_index` → `{leaf,width}`，消费方无需再解 TPI。

`bitfield` 统一为 `null`：真 PDB 的 TPI 里 `LF_BITFIELD` 计数为 0（20205 条类型记录里一条都没有），`null` 表示「该成员无位域信息，且全库无 LF_BITFIELD」，不是解析失败。

宽度解析失败类型 top（158 条成员，均为 CV2.0 `0x4xx` 复合基类型编码，当前解析器未覆盖）：

| type_index | 成员数 | 渲染名 |
|---|---:|---|
| 0x403 | 46 | type_0403 |
| 0x470 | 45 | type_0470 |
| 0x422 | 17 | type_0422 |
| 0x420 | 15 | type_0420 |
| 0x474 | 14 | type_0474 |
| 0x421 | 9 | type_0421 |
| 0x440 | 7 | type_0440 |
| 0x412 | 5 | type_0412 |
