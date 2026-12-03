# CCBStage 671,952B 未覆盖区段：区域图、三分类与数组成员落地

日期：2026-12-03　卡：#355（owner 洞渊）　执行：拆骨
写域：`data/annotations/structs/CCBStage.json`、本文件。未改 `binary_size`。

## §0 对象与基线

- `CCBStage` 注解：`binary_size = 672040`（0xA4228），`bases = [{UIListBox,0}]`，19 个成员，最大已有成员 `0xA4`；未覆盖区 `0xA8..0xA4228` 共 **671,952B**。
- 生成头 `pal3/src/Combat/CCBStage.h:25` `char _gap_050[8]; // +0x50`、`:43` `char _tail_0A8[671872]; // +0xA8`。
- 扫描面：`asm/pal3/function_identity.json` 中 `ann_class=CCBStage` 的 **230 个函数、78,179B 代码**；逐条扫 `data/status/_disasm_cache.txt` 的 `[reg+disp]`，排除 `[esp+...]` 栈访问，只保留 disp ≥ 0xA8。
- 结果：**2,901 次访问 / 400 个不同偏移**。

## §1 区域图（≥4 档位/窗口）

| 窗口 | 访问次数 | 不同偏移 | 分类 |
|---|---:|---:|---|
| `0xA8–0x1000` | 1,530 | 191 | array（任务记录头部密集字段） |
| `0x1000–0x10000` | 1,166 | 121 | array（同一任务数组的延续） |
| `0x10000–0x40000` | **0** | **0** | unreached（全类 identity 函数 0 命中） |
| `0x40000–0xA4228` | 170 | 69 | array（任务数组尾部记录；非独立 arena） |

高频偏移：`0x11C` 216 次、`0x18C` 114、`0x19E8` 64、`0xAB8` 57、`0x19B8` 51、`0xB8` 49、`0x19A8` 48、`0x1FA` 46、`0x1F9` 46、`0x19D0` 43、`0x19D4/0x19D8` 各 40、`0x124/0xAC8/0x19C0` 各 38。

### 代表指令（均为 `[reg+disp32]` 形态）

```
0x4dfa21: 8d b7 1c 01 00 00    lea    esi,[edi+0x11c]
0x4dfaef: d9 9c ca 1c 01 00 00 fstp   DWORD PTR [edx+ecx*8+0x11c]
0x4fc77d: 89 87 b8 0a 00 00    mov    DWORD PTR [edi+0xab8],eax
0x5094ae: 89 ba 8c 01 00 00    mov    DWORD PTR [edx+0x18c],edi
0x50aeb5: 88 9c 29 fa 01 00 00 mov    BYTE PTR [ecx+ebp*1+0x1fa],bl
```

## §2 三分类判定与二值证据

### 2.1 array（主体）

`0xA8..0xA3E60` 是**同一种定长记录数组**，记录大小 **2632B（0xA48）**。步长证据：

```
0x4fc725: 8d 83 ec 0a 00 00    lea    eax,[ebx+0xaec]      ; 元素基址0xA8 + bValid偏移0xA44
0x4fc731: 05 48 0a 00 00       add    eax,0xa48            ; 每次 +2632 扫下一个元素
0x4fc736: 81 fd 00 01 00 00    cmp    ebp,0x100            ; 最多 256 个
0x4fc758: 8d 3c d3             lea    edi,[ebx+edx*8]      ; edx=329*ebp ⇒ edi=ebx+2632*ebp
0x4fc75b: c7 87 ac 00 00 00 02 mov    DWORD PTR [edi+0xac],0x2   ; eStats
0x4fc765: c6 87 ec 0a 00 00 01 mov    BYTE PTR [edi+0xaec],0x1   ; bValid
0x4fc77d: 89 87 b8 0a 00 00    mov    DWORD PTR [edi+0xab8],eax  ; dwID
0x4fc789: 89 8f a8 00 00 00    mov    DWORD PTR [edi+0xa8],ecx   ; eTask
```

`0x4fc700` = `CCBStage::GetRoleIndex(int,void const *,char)`，反编译 `v8=(char*)this+2632*v5`，字段 `+0xAC/+0xAEC/+0xAB8/+0xA8` 与 PDB `tagStageTask` 的 `eStats/bValid/dwID/eTask` 逐一对齐；元素基址 = `0xA8`。

数组元素对应 PDB `tagStageTask`（size 2632）：`0x0 eTask`、`0x4 eStats`、`0x8 nSubTask`、`0x10 SubTask[32]`、`0xA10 dwID`、`0xA14 dwReturn`、`0xA18 cmd`、`0xA44 bValid`、`0xA45 bAutoDel`。

### 2.2 unreached

窗口 `0x10000–0x40000`：全类 230 函数、2,901 次访问中 **0 次**落入。扫描命令与输出：

```bash
python3 - <<'PY'
# identity: ann_class=CCBStage 区间 ∩ _disasm_cache [reg+disp>=0xA8]
# 输出：0x10000 <= off < 0x40000 -> hits=0, offsets=0
PY
```

⇒ 判定 unreached，不硬塞成员。

### 2.3 arena

未发现需要独立 arena 的区段：0xA8 以上所有有访问窗口都能由同一 2632B 记录数组解释；`0x40000–0xA4228` 的 170 次访问落在数组第 249–255 个元素内，不是另一种布局。因此本类 **arena=0**；不把剩余空洞伪装成 arena。

## §3 落地成员（1 项，符合 1–3）

| 偏移 | 名字 | 类型 | 步长证据 | 等级 |
|---|---|---|---|---|
| `0xA8` | `m_aTask` | `tagStageTask[255]` | `0x4FC731 add eax,0xA48`；`0x4FC758 lea edi,[ebx+edx*8]`（2632×index） | B |

JSON 关键字段：

```json
"0xa8": {
  "name": "m_aTask",
  "type": "tagStageTask[255]",
  "source": "binary:stride_0xA48_base_0xA8",
  "evidence_level": "B",
  "name_note": "GetRoleIndex(0x004fc700): v8=(char*)this+2632*v5 ..."
}
```

`binary_size` 前后均为 **672040**，未改。

## §4 读数

- `python3 pipeline/cli.py check` 尾部：`0 new errors + 19 frozen(advisory), 111 warnings — PASS`。
- 开工前同窗口基线：临时移除 `0xa8` 成员后同命令复测 = `0 new errors + 19 frozen(advisory), 111 warnings — PASS`；恢复后仍 111，warning 不高于开工前。
- 未跑 codegen/probe：本卡只要求 check；数组类型 `tagStageTask` 已在 `data/annotations/structs/tagStageTask.json` 定义（2632B）。
- 本卡改动文件：`CCBStage.json`（新增 `0xa8` 一个成员）+ 本文档；`git status` 里其余 M 文件是 #350/#353 遗留，不是本卡改动。

## §5 size 是否可疑 / 未落地区段及原因

1. **size 可疑**：PDB `CCBStage` size = **673,992**（0xA48C8），注解 `binary_size=672040`（0xA4228），短 **1,696B**。按 256 个 2632B 元素，从 0xA8 起末端为 `0xA48A8`，加 PDB 尾部 `m_dwAniFlagOver@0xA48C0` 正好到 0xA48C8；即 PDB 布局自洽，而注解 size 无法容纳 256 个元素（差 56B 才到第 256 个末端）。
2. 因卡片要求 **binary_size 不变**，本卡只声明能装进当前 size 的 **255** 个元素；第 256 个元素及 PDB 尾部字段未落地，留给后续“size 修正卡”，不在本卡硬改尺寸。
3. `0x10000–0x40000` 为 unreached，无落地。
4. 未发现 arena，故不落 arena 成员。
5. 未落地：任务数组第 256 个元素、PDB `m_dwAniFlagOver`、`0xA3E60–0xA4228` 尾部（当前 size 内的剩余空洞）。

## §6 复跑命令

```bash
cd /home/peng/workspace/PAL3Decomp
python3 pipeline/cli.py check | tail -3
# 访问直方图/步长扫描脚本见本卡 thread（identity ann_class=CCBStage + _disasm_cache）
```
