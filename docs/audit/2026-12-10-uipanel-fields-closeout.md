# #635 UIPanel 半归属收口：UIFrameContainer::HideAll + 5 个字段

日期：2026-12-10
任务：`tsk_01M9E8XTNZ40HK9R97E2GD`（#635，rev2）
写域：`data/annotations/structs/`、本文件。

## 0. 结论

1. `UIFrameContainer::HideAll` 的二进制入口是 **0x00442420**，UIFrameContainer 表 `0x56ADD0` slot3 指向它，基 UIFrameWnd 表 `0x56ACB8` slot3 是 `0x00445C10`（UIWnd::HideAll）。已在 `UIFrameContainer.json` 补 `methods["0x00442420"]`。
2. UIPanel 的 5 个留白字段全部有 `UIPanel::Update 0x00442FF0` 的直接读写证据，不是“无消费点”：
   - +0xA0 `m_fRotTargetAngle`（float）
   - +0xA4 `m_fRotVelocity`（float）
   - +0xA8 `m_nRotDirection`（int）
   - +0xAC `m_bRotTargetReached`（unsigned char）
   - +0xB0 `m_fRotAcceleration`（float）
3. +0x98/+0x9C 不是 Render 专用：`UIPanel::Render`、`CCBPanelSlot::Render`、`UIPanel::Update` 都读；0x98 还被 Update 写。
4. `check` 基线为 PASS；改完首次因语料旧名报 5 条 N13a，`apply/export` 后复跑为 `0 new errors, 8 warnings — PASS`；`UIPanel.cpp` / `UIFrameContainer.cpp` / `CCBPanelSlot.cpp` 在 05:11:08 普查中均为 `ok`、0 错误。`codegen all` 的 RC=1 来自共享树并发面（见 §5），不是本卡改动。

## 1. UIFrameContainer::HideAll（0x00442420）

### 1.1 表与归属

- UIFrameWnd 表 `0x56ACB8` slot3 = `0x00445C10`（UIWnd::HideAll）。
- UIFrameContainer 表 `0x56ADD0` slot3 = `0x00442420`。
- 槽值不同 ⇒ 0x442420 是 UIFrameContainer 对 HideAll 的覆写；不是 UIWnd 根体，也不是 CCBPanelSlot 的 `0x442420` 同名地址。

### 1.2 体原文

`data/status/_disasm_cache.txt` 88475 起：

```asm
442420: 53                    push   ebx
442421: 56                    push   esi
442422: 8b f1                 mov    esi,ecx
442424: 33 db                 xor    ebx,ebx
442426: 57                    push   edi
442427: 8b 3d 8c a5 56 00     mov    edi,DWORD PTR ds:0x56a58c
44242d: 8b 4e 70              mov    ecx,DWORD PTR [esi+0x70]
442430: 3b cb                 cmp    ecx,ebx
442432: 74 05                 je     0x442439
442434: ff d7                 call   edi
442436: 89 5e 70              mov    DWORD PTR [esi+0x70],ebx
442439: 8b 8e 80 00 00 00     mov    ecx,DWORD PTR [esi+0x80]
...
44245d: 8b 4e 78              mov    ecx,DWORD PTR [esi+0x78]
...
442469: c7 86 94 00 00 00 ff  mov    DWORD PTR [esi+0x94],0xFFFFFFFF
442470: ff ff ff
442473: 5f                    pop    edi
442474: 5e                    pop    esi
442475: 5b                    pop    ebx
442476: c3                    ret
```

含义：依次判空并释放 +0x70、+0x80、+0x88、+0x78 四个引用槽，随即清零；最后把 +0x94 置 -1。无参数、无返回值，`thiscall`。这是 UIFrameContainer 释放自有着色/纹理链并复位状态，不是 UIWnd::HideAll 的 +0x34/+0x38/+0x3C 逻辑。

### 1.3 annotation

`UIFrameContainer.json` 新增：

```json
"0x00442420": {
 "evidence_level": "A",
 "flags": ["override"],
 "override_of": "0x00445c10",
 "name": "HideAll",
 "sig_model": {"cc":"thiscall","params":[],"pending":false,"return":"void","varargs":false}
}
```

`name_note`/`source` 中保留了上述体原文地址与基表对照。

## 2. 5 个字段

| 偏移 | 名称 | 类型 | 核心证据（地址） |
|---|---|---|---|
| +0xA0 | `m_fRotTargetAngle` | float | Update 0x4430D4/0x443105 `fcomp [ecx+0xA0]`；0x44314B `mov eax,[ecx+0xA0]` 后写 `[ecx+0x98]` 作为目标角 |
| +0xA4 | `m_fRotVelocity` | float | Update 0x44301F `fsub [ecx+0xA4]`、0x44305E `fld/fadd [ecx+0xA4]`、0x4430A5-0x4430B9 `B0 + A4 -> A4`；ctor 初始 0.5f |
| +0xA8 | `m_nRotDirection` | int | Update 0x44300E 读 A8，0/1 两分支；0x4430B1 再读，按 0/1 决定加减 |
| +0xAC | `m_bRotTargetReached` | unsigned char | Update 0x443099 `cmp BYTE [ecx+0xAC],dl`；0x4430E5 清 0、0x443134/0x443161 置 1 |
| +0xB0 | `m_fRotAcceleration` | float | Update 0x4430A5 `fld [ecx+0xB0]`，0x4430AB `fadd [ecx+0xA4]` 累加到角速度 |

字段语义对应 `UIPanel::Update` 的四种 `m_nRotMode`：

- 模式 0：角度直接对齐目标角 A0，置到达标志。
- 模式 1：角速度 += 加速度 B0，按方向 A8 加减，撞到目标角 A0 后停止。
- 模式 2/3：按固定角速度 A4 正向/反向旋转，到 0/359 回绕。

### 2.1 为什么 +0xA0/+0xB0 是 float

`Update` 对 +0xA0 使用 `fcomp DWORD PTR [ecx+0xA0]`（0x4430D4、0x443105）和 `mov eax,[ecx+0xA0]` 后写入 float 角度槽（0x44314B/0x443155）；对 +0xB0 使用 `fld DWORD PTR [ecx+0xB0]`（0x4430A5）。两者都是 4 字节浮点位型，原 `int` 只是位型占位；本次改为 `float` 不改变布局。

## 3. 访问点扫描

扫描范围：所有 `UIPanel` / `CCBPanelSlot` / `UICoverFrm` 的函数（`asm/pal3/function_identity.json` 的 owners/ann_class），按函数入口到 `size` 的 `_disasm_cache` 行，匹配 `[reg+0xA0/A4/A8/AC/B0]`。

```bash
python3 - <<'PY'
import json,re
cache={}
for line in open('data/status/_disasm_cache.txt',errors='replace'):
    m=re.match(r'\s*([0-9a-fA-F]+):\s+',line)
    if m: cache[int(m.group(1),16)]=line.rstrip()
rows=json.load(open('asm/pal3/function_identity.json'))['rows']
classes={'UIPanel','CCBPanelSlot','UICoverFrm'}
pat=re.compile(r'\[[^\]]*\+0x(a0|a4|a8|ac|b0)\]',re.I)
for r in rows:
    owners=set(r.get('owners') or [])|{r.get('ann_class')}
    if not owners & classes: continue
    va=int(r['va'],16); size=r.get('size') or 0
    for a in range(va,va+size):
        line=cache.get(a,'')
        if pat.search(line): print(r['ann_class'],r['va'],hex(a),line.strip())
PY
```

命中表：

| 函数 | +A0 | +A4 | +A8 | +AC | +B0 |
|---|---|---|---|---|---|
| UIPanel::ctor 0x442E10 | 写 0 | 写 0.5f | 写 0 | 写 0 | 写 0 |
| UIPanel::Update 0x442FF0 | 读/比较 | 读/写 | 读 | 读/写 | 读 |
| CCBPanelSlot::Render 0x443200 | — | — | — | — | — |
| UICoverFrm::Update 0x52C480 | — | 写 | — | 写 | — |

0 命中的说明：

- `UIAnimateCtrlEX` 的 0x441D50/0x441DC0 等函数虽然有 `[esi+0xA4/A8/AC]`，但该类的 UIPanel 子对象在 **+0x234**（ctor 0x4527C2/0x4527DD），这些是 UIAnimateCtrlEX 自身字段，不属于 UIPanel；不能算命中。
- `UICoverFrm::Update` 的 `edi` 来自 0x52C4D5 `lea edi,[esi+0x520]`，而 UIPanel 子对象正好在 UICoverFrm +0x520（ctor 0x52BAB5），所以 0x52C500/0x52C50A/0x52C513/0x52C51F 是对 UIPanel +A4/+AC 的写。
- 除 UIPanel 自身方法、CCBPanelSlot（UIPanel@0）、UICoverFrm（UIPanel@0x520）外，`call 0x442E10` 的 xref 只有 UIAnimateCtrlEX（0x4527DD）；没有第 4 个 UIPanel 嵌入者。

## 4. 0x98/0x9C 调用点

| 偏移 | 读取/写入点 | 结论 |
|---|---|---|
| +0x98 旋转角 | ctor 0x442E24 写 0；UIPanel::Render 0x442F4C 读；CCBPanelSlot::Render 0x4432DD 读；UIPanel::Update 0x44301F/0x44305E/0x4430C8/0x4430F9 读写，0x443128/0x443155 写 | 三处消费；非 Render 专用 |
| +0x9C 旋转模式 | ctor 0x442E2A 写 0；UIPanel::Render 0x442F3D 读并 `cmp 2`；CCBPanelSlot::Render 0x4432CE 读；UIPanel::Update 0x442FF0 首条读 | 三处消费；模式值不是布尔 |

## 5. 验证

### 5.1 check

改动前：

```text
0 new errors, 8 warnings — PASS
```

第一次改完 annotation 直接 check（尚未 apply/export）时报 5 条 N13a：

```text
DATA:N13a:UIPanel::m_unk_A0 ... 字段契约断
DATA:N13a:UIPanel::m_unk_A4 ... 字段契约断
DATA:N13a:UIPanel::m_unk_A8 ... 字段契约断
DATA:N13a:UIPanel::m_unk_AC ... 字段契约断
DATA:N13a:UIPanel::m_unk_B0 ... 字段契约断
5 new errors + 0 frozen (advisory), 8 warnings — FAIL
```

这是 decomp 语料仍引用旧字段名、尚未重导出的预期态；`apply → export` RC=0 后复查：

```text
0 new errors, 8 warnings — PASS
```

`check` 无新增违规，8 条 warning 为存量（N32/N27/N28/N30 等）。

### 5.2 codegen / probe

命令：`python3 pipeline/cli.py codegen all`，RC=1。

`codegen` 日志中的失败面：

```text
s1:pal3/src/_ns_udts.h: 18 → 27
[vanished] s1:pal3/src/Misc/CPKTableU.h
[Regression] new failure: pal3/src/UI/UICursor.cpp L119 C2065
pal3/src/Misc/UIBigMap.cpp 新增错误
```

这些单元与本卡改动无交集；同一次 codegen 的 probe 普查（`data/status/probe_census.json`，`generated_at=2026-12-10T05:11:08`）：

- s2 `ok=221 / total=231`，错误合计 25。
- 本卡相关单元 `pal3/src/Misc/UIPanel.cpp`、`UIFrameContainer.cpp`、`CCBPanelSlot.cpp`：全部 `status=ok`、`errors=[]`。

与 #632 交付时的 04:20:50 普查（s2 221/231、sum 25）总数相同；失败集合中的 `UICursor.cpp` / `UIBigMap.cpp` 变化来自共享树并发，超过 04:35 后写入的他人文件，不作为本卡回归。

## 6. 写域与剩余

本卡只改：

- `data/annotations/structs/UIFrameContainer.json`：新增 `0x00442420 HideAll`。
- `data/annotations/structs/UIPanel.json`：5 字段定名/定型，修正 +0x98/+0x9C 的调用点说明。
- 本文件。

`apply → export` 会重写 `asm/pal3/decomp/` 等生成产物，属于验证链，不是 annotation 改动；这些文件不在 git 跟踪的卡面写域内。

剩余：

- `UIPanel` 的 +0xB4 被 `Update` 读取、被 `UICoverFrm` 写入，但 +0xB4 正好在 `binary_size=180` 之外，是派生扩展字段；本卡不把它塞进 UIPanel，避免扩大类尺寸。若后续要把派生扩展纳入，另开布局卡。
- `0x442FF0` 生成的源码里仍有 `(double)(unsigned long)` 形式的浮点强转，是 codegen 的 Hex-Rays 形态，不影响本卡 annotation 结论；已在本卡写法下编译 ok。
