# CCBStage 672KB 大洞第 2 批：首记录 10 字段视图（union）+ 数组保留

日期：2026-12-03　卡：#361　执行：拆骨
写域：`data/annotations/structs/CCBStage.json`、本文件。`binary_size` 保持 **672040（0xA41E8）** 不变。

## §0 结构事实与建模方式

`0xA8..0xA3E60` 是 **255 个 2632B（0xA48）的 `tagStageTask` 记录**，不是 10 个独立顶层对象。为了同时保留数组索引与暴露首记录字段，本卡在 `0xA8` 使用 union：

- `tagStageTask m_aTask[255]`：保留原数组，索引代码不受影响；
- `struct m_task0 { ... }`：首记录按 `tagStageTask` PDB 布局拆成 **10 个具名字段**。

这是同一存储的首记录视图；不新增、不重叠顶层存储，也不改 `binary_size`。若要求 10 个独立顶层键，与本二进制单数组事实冲突。

## §1 10 个字段（绝对偏移 / 类型 / 证据）

| 绝对偏移 | 字段 | 类型 | 证据（指令原文 / 区间算术） |
|---|---|---|---|
| 0xA8 | m_task0_eTask | ECBStageTask | `0x4FC789 89 8F A8 00 00 00 mov [edi+0xa8],ecx` |
| 0xAC | m_task0_eStats | ECBStageTaskState | `0x4FC75B C7 87 AC 00 00 00 02 mov DWORD [edi+0xac],2` |
| 0xB0 | m_task0_nSubTask | int | `0x4FC783 89 B7 B0 00 00 00 mov [edi+0xb0],esi` |
| 0xB4 | m_task0_nReserved | int | PDB tagStageTask+0xC；无直接访问（reserved）；上界=SubTask@0xB8，4B |
| 0xB8 | m_task0_SubTask | tagStageSubTask[32] | 32×80B=0xA00；0xB8+0xA00=0xAB8=dwID 起点（PDB 布局与区间算术闭合） |
| 0xAB8 | m_task0_dwID | unsigned int | `0x4FC77D 89 87 B8 0A 00 00 mov [edi+0xab8],eax` |
| 0xABC | m_task0_dwReturn | unsigned int | `0x4FC78F 89 B7 BC 0A 00 00 mov [edi+0xabc],esi` |
| 0xAC0 | m_task0_cmd | tagCmdData | `0x4FC79D 81 C7 C0 0A 00 00 add edi,0xac0`；`qmemcpy(v8+2752,pData,0x2C)`（0xAC0/44B） |
| 0xAEC | m_task0_bValid | BYTE | `0x4FC765 C6 87 EC 0A 00 00 01 mov BYTE [edi+0xaec],1` |
| 0xAED | m_task0_bAutoDel | BYTE | `0x4FC76C 88 87 ED 0A 00 00 mov BYTE [edi+0xaed],al` |

数组步长/上界：

```
0x4FC725 8D 83 EC 0A 00 00 lea eax,[ebx+0xaec]   ; bValid = base+0xA44
0x4FC731 05 48 0A 00 00    add eax,0xa48          ; 每元素 +2632
0x4FC736 81 FD 00 01 00 00 cmp ebp,0x100          ; 上界 256
0x4FC758 8D 3C D3          lea edi,[ebx+edx*8]    ; edx=329*ebp ⇒ 2632*ebp
```

## §2 check

`python3 pipeline/cli.py check` 尾部原文：`0 new errors + 19 frozen(advisory), 492 warnings — PASS`。
加入 union 前后同窗口各跑一次均为 **492**（warning 不增）；`binary_size` 前后均 **672040**。

## §3 未描述字节演算

- `binary_size = 0xA41E8 = 672,040B`。
- 已描述：头部 `0xA8` + `255 × 2632 = 671,160B`，末端 `0xA8 + 671,160 = 0xA3E60`。
- 剩余：`0xA41E8 − 0xA3E60 = 0x2C8 = **712B**`，即第 256 个记录（`tagStageTask[255]`，绝对偏移 `0xA3E60` 起）的头部。
- PDB 的 CCBStage size 为 `0xA48C8 = 673,992B`，比当前注解多 `1,696B`；完整第 256 个记录需要 2632B，当前 size 只能容纳前 712B。该差额留给后续 size 修正卡，本卡不硬改。

## §4 复跑

```bash
cd /home/peng/workspace/PAL3Decomp
python3 pipeline/cli.py check | grep -E 'new errors.*frozen' | tail -1
python3 - <<'PY'
import json
d=json.load(open('data/annotations/structs/CCBStage.json'))
u=d['known_members']['0xa8']['type']['union']
print(d['binary_size'], u[0]['type'], len(u[1]['type']['struct']))
PY
# 预期：672040 tagStageTask[255] 10
```
