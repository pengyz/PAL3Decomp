# MUIDialog 1384 取证结论：摘除尺寸队列，转 IDA UDT 回读

- 卡片：#190（Task `tsk_01M8NBGFTGPK89M346Y4ZC`），**零落地**（无 `structs/` 写域，未跑 apply/export/codegen/probe/match）。
- 结论：**「MUIDialog = 1384」从尺寸修正队列摘除**——三种 A 级取证全空，5 处间距冲突使 1384 连 B 级都不牢；转为「IDA UDT 回读」open 项。
- 数据：`data/status/muidialog_1384_verdict_20261202.json`；本文数字由它生成。

## 1. 三种 A 级取证：全空（命令 + 命中数 + 范围）

搜索范围：data/status/_disasm_cache.txt 全量 468K+ 行（PAL3.exe 全反汇编），2026-11-30 当天快照。所有正则均对全文件，命中 0 也写清范围。

| 形态 | 命令 | 命中 | 说明 |
|---|---|---:|---|
| 数组步长 | `grep -cE 'add +(e[a-z]{2}|[a-z]{3}),0x568' data/status/_disasm_cache.txt` | **0** | 全库 468K 行反汇编；0 命中；`imul.*0x568` 也 0 |
| 分配点 | `grep -cE 'push +(0x)?568\b' data/status/_disasm_cache.txt` | **0** | 0 命中。MUIDialog 三个已知方法（0x49cec0/0x4a1620/0x527130）的调用点 5/3/3 个，附近 push 尺寸为 0x40/0x48/0x54 等，未见 0x568；未发现写 MUIDialog vptr 的 ctor |
| 拷贝/清零长度 | `grep -cE 'mov +ecx,0x568' data/status/_disasm_cache.txt` | **0** | 0 命中；`0x568` 作为内存位移出现 5 处（0x411ab8、0x4175e2、0x4d9779、0x4f8c13、0x4f97ae），均为别类成员偏移，不是长度 |
| 反向（1288 的对象级证据） | `grep -cE 'push +(0x)?508\b' data/status/_disasm_cache.txt` | **0** | 0 命中；`lea ecx,[esi+0x508]` 3 处（0x4a1ef0/0x4a2637/0x4a2819）属一个含 0x3d8/0x470/0x508/0x660/0x7b8 多个子对象的类（偏移超过 1288），不是 MUIDialog |

`0x568` 作为**内存位移**出现 5 处，全部不属于 MUIDialog 的长度/步长：

| VA | 指令 | 判定 |
|---|---|---|
| `0x411ab8` | `mov [esi+0x568],edi` | 非长度，成员偏移 |
| `0x4175e2` | `mov [esi+0x568],ecx` | 非长度，成员偏移 |
| `0x4d9779` | `mov dl,[edi+ecx*1+0x568]` | 索引位移 |
| `0x4f8c13` | `mov byte [ebp+0x568],1` | 成员偏移 |
| `0x4f97ae` | `mov dl,[ecx+edx*4+0x568]` | 索引位移 |

补充：MUIDialog 三个已知方法（`0x49cec0`/`0x4a1620`/`0x527130`）的调用点为 5/3/3 个，附近 `push` 是 `0x40/0x48/0x54`；未找到写 MUIDialog vptr 的 `UIDialog` 派生 ctor。

## 2. 5 处间距冲突（判据，不是脚注）

| 类 | 成员 | offset | 下一成员 | 间距 | 与 1384 的差 |
|---|---|---:|---:|---:|---:|
| PropUI | `m_Msg` | 0x5088 | 0x559c | 1300 = 0x514 | 间距 0x514=1300；1384−1300=84 |
| UIChatRest | `m_answerDlg` | 0x780 | 0xcac | 1324 = 0x52C | 下一成员 `0xcac m_bAnswer(BYTE)`；`0xcc4` 才是 `m_noenoughmsg`；1384−1324=60 |
| UIChatRest | `m_noenoughmsg` | 0xcc4 | 0x11f0 | 1324 = 0x52C | 0x52C=1324 |
| UIChatRest | `m_enough` | 0x11f0 | 0x171c | 1324 = 0x52C | 0x52C=1324 |
| UIChatRest | `m_restover` | 0x171c | 0x1c48 | 1324 = 0x52C | 0x52C=1324 |

- `UIChatRest`：`0x780→0xcac`、`0xcc4→0x11f0→0x171c→0x1c48` 恒 `0x52C=1324`（`m_answerDlg` 下一成员是 `0xcac m_bAnswer(BYTE)`，`0xcc4` 才是 `m_noenoughmsg`）。
- `PropUI.m_Msg@0x5088` 到下一成员 `0x559c` = `0x514=1300`。
- 算术：`1384−1324=60`、`1384−1300=84`——**都不是「注解少写 96B」能解释的**（96 补进去会覆盖下一成员）。
- 另：`UIBigMap.m_Answer` 是末成员，`0x2808` 是类尾 `binary_size`（不是下一成员），改 1384 不越界也不闭合。

## 3. 结论（三态落一档）

- 全库 22 处按值 MUIDialog：**16 处下一成员恰在 `offset+1384`**、**5 处冲突**、**1 处额外间隙**。
- 支持 1384 的唯一形态是「16 处对 + 5 处注解另有错」，但 5 处拿不出「下一成员偏移写错」的二进制证据；同时 1384 没有对象级直证。
- 因此：**1384 连 B 级都不牢 ⇒ 从尺寸修正队列摘除**，转 IDA UDT 回读 open 项；`MagicUI` 的 288B 仍记「MUIDialog 尾部差额」，但**不写 1384**。
- 若将来 IDA 回读支持 1384，**仍需先解释这 5 处**（1324/1300 两族间距），否则不能全局顺延。

## 4. 复跑与现场

```bash
cd /home/peng/workspace/PAL3Decomp
grep -cE 'add +(e[a-z]{2}|[a-z]{3}),0x568' data/status/_disasm_cache.txt   # 0
grep -cE 'imul.*0x568' data/status/_disasm_cache.txt                          # 0
grep -cE 'push +(0x)?568\b' data/status/_disasm_cache.txt                    # 0
grep -cE 'mov +ecx,0x568' data/status/_disasm_cache.txt                       # 0
grep -cE 'push +(0x)?508\b' data/status/_disasm_cache.txt                    # 0
```

```bash
python3 pipeline/check_annotations.py 2>&1 | tail -3
```

现场快照（2026-11-30 12:37，当前树）：

```
FROZEN: CANON:C10:RoleCamera:m_nStackSize:a RoleCamera.m_nStackSize@+32 落入基类gbCamera子对象区[0,376) — 布局冲突
0 new errors + 22 frozen(advisory), 114 warnings — PASS
```

0 new + 22 frozen 未变；warnings 114（claim 时 113，12:34:54 `globals.json` 的改动来自 commit `7987cce40` = #173 已验收的 `overlaps_with` 数组化，非本卡引入）。

本卡不改任何注解；`data/annotations/` 无本人改动。

### 4.1 `data/annotations/` 9 行 M 的来源（均非本卡）

本卡 claim 于 2026-11-30 12:30；下表文件的 mtime 全部早于 12:30，且 diff 内容为 `declaration_only`/`name_note` 等他人卡编辑（#185 等），非本卡写入：

| 文件 | mtime | diff |
|---|---|---|
| `globals.json` | 09:33:55 | 2+/2− |
| `CEffGroupNode.json` | 10:47:40 | 2+/1− |
| `CEffObj.json` | 10:55:34 | 3+/2− |
| `EffBinkNode.json` | 10:47:40 | 3+/2− |
| `MagicUI.json` | 10:47:40 | 3+/2− |
| `ParticleVisNode.json` | 10:47:41 | 3+/2− |
| `RenderTargetNode.json` | 10:47:41 | 5+/3− |
| `UI3DModelNode.json` | 10:47:41 | 2+/1− |
| `UICursor.json` | 10:47:41 | 3+/2− |

### 4.2 现状补充

§4.1 的 9 行 `M` 已由 `7987cce40` 提交，当前 `git status --porcelain data/annotations/` 为 **0 行**；本卡据此可双向对账（提交前 9 行、提交后 0 行，均非本卡写入）。

## 5. 复盘（口径教训）

算成员间距时，**必须从 `known_members` 按偏移排序取相邻项**，不能先按「同类型成员」筛再取下一个（本卡 `m_answerDlg → 0xcc4` 就是这么看错的；正确相邻是 `0xcac m_bAnswer`）。
