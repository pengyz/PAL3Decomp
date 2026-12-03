# `Ovl` 残留全量扫描与清理（#362，B 口径）

日期：2026-12-03　负责人：拆骨　性质：注解层清理，只读二进制证据
命令统一在仓库根 `/home/peng/workspace/PAL3Decomp` 执行。

## §0 结论（B 口径）

- **本卡实际落地**：① `UIFrameWnd` 两个方法名改为语义名/编译器产物名；② 删除 `CCBTaskSlot208._ovl_0B8` 孤儿占位成员；③ 全量扫描表 + 历史文本/假阳性清单。
- **CPK 两条 live 名本卡撤回、未落地**：`tagCpkAudioOvl`/`m_audioOvl` 的改名卡在 **IDA 侧独立 union `CPKTableU`**（成员类型/名字来自 IDB，不是注解），纯 annotation 表达不了顶层 union，需专门 IDB/apply 卡处理（见 §6）。本卡保持旧名，避免“注解新名、生成头旧名”的半迁移。
- 历史文本 4 类、假阳性 2 类，全部列入 §2/§4/§5。
- `check_annotations`（本卡提交时实测）：`0 new errors + 19 frozen(advisory), 522 warnings — PASS`；522 含其他 agent 未提交注解改动，非本卡引入。lead 在干净窗口的基线为 **`ok 182 / sum 415 / L1 254`（2026-12-03T18:03:24）**。
- 生成树按 B 口径交后续树同步卡；本卡不对 `ok` 作断言。`manifest.json` 已同步回 `tagCpkAudioOvl.json`（lead 已给写域豁免）。

## §1 全量扫描

正则：`(?i)ovl`（不分大小写、不做词边界；词边界会漏 `movl`/`FOVLerp`）。

```bash
grep -ril 'ovl' data/annotations/ | wc -l      # 17
grep -ril 'ovl' pal3/src/       | wc -l        # 13（改动前生成树缓存）
grep -ril 'ovl' asm/pal3/decomp/| wc -l        # 35
```

逐行分类脚本：

```bash
python3 - <<'PY'
import re,glob,os
for f in glob.glob('data/annotations/**/*',recursive=True):
    if not os.path.isfile(f): continue
    t=open(f,encoding='utf-8',errors='ignore').read()
    for m in re.finditer(r'(?i)ovl',t):
        print(f, t[max(0,m.start()-50):m.end()+40].replace('\n',' '))
PY
```

## §2 三分类总表

| 位置 | 标识符 | 分类 | 证据 | 处置 |
|---|---|---|---|---|
| `structs/tagCpkAudioOvl.json` | `tagCpkAudioOvl` | live_name（未落地） | `0x53E500 mov eax,[ecx+328h]` 7B：基+0x328 → CPK#1+0x318 → 表区+0x290；CPK+0x88 与 `tagCPKTable[32768]` 同址视图 | **撤回改名**；需 IDB `CPKTableU` 侧同步（§6） |
| `structs/CPK.json` | `m_audioOvl` | live_name（未落地） | 同上；`tagCpkAudioOvl.m_pAudioMgr @+0x290` 的落点 | **撤回改名**；同上 |
| `structs/UIFrameWnd.json` | `_UIFrameWnd_ovl_00442d40` | live_name | `0x442D40 c7 01 f0 ad 56 00 mov [ecx],0x56ADF0` + `e9 45 f6 ff ff jmp 0x442390`（11B）；0x442390=UIFrameContainer 完整析构 136B；0x56ADF0 为 156B 匿名类表 | 改名 `_UIFrameWnd_completeDtor`（角色名，类归属见 §3.4） |
| `structs/UIFrameWnd.json` | `_UIFrameWnd_ovl_00443550` | live_name | `type=exclude`、`reason=compiler-generated`；体首 SEH `6a ff push -1`，`call 0x4438f0`；无游戏逻辑 | 改名 `_UIFrameWnd_compilerThunk` |
| `structs/CCBTaskSlot208.json` | `_ovl_0B8` | live_name（占位） | PDB 1251 类中 `size==208` **0 个**；IDA 类无 methods；全库 0 访问；原 source 仅“lea×5 取址形”无基址 | **删除成员**（不是换名占位；类名伪义归 #363） |
| `data/annotations/manifest.json` | `tagCpkAudioOvl.json` | 清单 | 已同步旧文件名 | 已同步（B 口径） |
| `structs/CUtil.json`、`structs/ARC_PlayerAtt.json` | `Create__ovl_1` | historical_text | 早期撞名戳；`functions.json` 已记正名 `Create` | 不改 |
| `structs/UIWnd.json` | `scalar_deleting_dtor_ovl_5b20` | historical_text | IDB 旧名写进 `source`，当前 `name` 无 ovl | 不改 |
| `structs/CameraCtrl.json` | `m_fFOVLerp`、`UpdateFOVLerp` | false_positive | 子串来自 `FOV`+`Lerp`，语义是视场角插值 | 不改 |
| 多个 structs | `movl` | false_positive | x86 AT&T 助记符含 `ovl` | 不改 |
| `data/annotations/functions.json` | `Destroy__ovl_03` | historical_text | 撞名戳注释；真名 `HideAll_3DE40` | 不改 |
| `archive/`、`CHANGE_LOG.md` | `tagCpkAudioOvl` 等 | historical_text | 冻结/历史台账只追加 | 不改 |

## §3 落地证据原文

### 3.1 `_UIFrameWnd_completeDtor`

```
0x442D40  c7 01 f0 ad 56 00  mov DWORD PTR [ecx],0x56ADF0
0x442D46  e9 45 f6 ff ff     jmp 0x442390   ; UIFrameContainer complete dtor (136B)
```

0x56ADF0 表：[0x442D50,0x442890,0x442AD0,0x442420,0x445B90,0x442D20,0x445D10]；ctor 0x442D00 `mov [esi],0x56ADF0`；delete 形 0x442D20。0x442D40 无 operator delete、无参、尾跳基类完整析构 ⇒ complete dtor。

### 3.2 `_UIFrameWnd_compilerThunk`

`type=exclude`，reason=`compiler-generated ctor/dtor/thunk`；体首 SEH `push 0xffffffff`，`call 0x4438f0`，无游戏语义。

### 3.3 `CCBTaskSlot208._ovl_0B8` 删除依据

```bash
python3 -c "import json;d=json.load(open('data/pdb/pdb_export.json'));print(sum(1 for c in d['classes'] if c.get('size')==208))"   # 0
grep -rn '_ovl_0B8' data/annotations/ pal3/src/ asm/pal3/decomp/ | wc -l   # 0
```

PDB 208B 类 0 个；IDA 类无 methods/identity 行；`_ovl_0B8` 无访问点 ⇒ 无证据可命名，删除占位不换 `unk`。

### 3.4 类归属说明（不掩盖）

0x56ADF0 属 156B 匿名 `UIFrameContainer` 派生类（ctor 0x442D00 `new 0x9C` in `CCBUI::Reset`），不是 `UIFrameWnd` 本体；方法名沿用现有 UIFrameWnd 归属仅为最小改动，类归属争议留给 vtable 归属卡。

## §4 CPK 撤回原因（未落地）

```bash
grep -n 'CPKTableU' include/gbengine/gbVFileSystem.h
# 132:    CPKTableU       m_tableU;   // +0x88 (union: 全表 | 音频叠加视图)
grep -n 'class CPK' include/gbengine/gbVFileSystem.h
# 126: class CPK { ... CPKTableU m_tableU; ... }   ← SDK 头写死类型
grep -n 'm_audioOvl\|tagCpkAudioOvl' pal3/src/Misc/CPKTableU.h
# 12:  tagCpkAudioOvl m_audioOvl;
```

`CPKTableU` 是 IDA 的独立 union 类型（`asm/pal3/ida_structs.json`：kind=union、size=917504，成员 `m_CPKTable`/`m_audioOvl`），生成头 `CPKTableU.h` 的成员名/类型直接来自它；注解里的 `CPK.m_tableU` inline union 是另一份视图。`apply_annotations._build_udt` 只支持 `type` 字段内的 `{"union":[...]}`，`known_members` 无法同 offset 双成员、也无顶层 `kind:"union"` 通路 ⇒ 纯注解改不动 `CPKTableU.h`。因此本卡撤回 CPK 两条，保持旧名一致。注：IDB 侧 UDT 本身可以用 `ida_typeinf` 重定义（本卡试过 `union CPKTableU {CPKTable m_CPKTable[32768]; tagCpkAudioView m_audioView;}`，set 返回 0），但 SDK 头 `gbVFileSystem.h:126` 写死 `CPKTableU m_tableU`，改完必须同窗口把 `CPK.cpp` 生成树一起重建，属独立卡；按 lead 2026-12-03T18:10 的 B 裁决本卡不做。

## §5 假阳性与历史文本清单

- 历史文本（不改）：`Create__ovl_1`（CUtil/ARC_PlayerAtt）、`scalar_deleting_dtor_ovl_5b20`（UIWnd source）、`Destroy__ovl_03`（functions.json）、`archive/`+`CHANGE_LOG.md`。
- 假阳性（不改）：`m_fFOVLerp/UpdateFOVLerp`（FOV+Lerp）、`movl`（AT&T 助记符）。
- 生成树 `pal3/src`（不在本卡写域）：CPK 侧旧名是 **IDB UDT 决定的稳定输出**，不是“改动前缓存”；本卡回退后 `CPKTableU.h`/`CPK.cpp` 均 `m_audioOvl`，一致。其余 ovl 命中为 `movl`/历史注释。

## §6 生成树与后续

- 本卡只改注解；`pal3/src` 由后续树同步卡统一重建，本卡不声称 `ok` 不降。
- 后续卡（建议）：IDB `CPKTableU` 改型 + SDK 头 `gbVFileSystem.h` 同步 + 同窗口重建 `CPK.cpp`，完成后才可把 `tagCpkAudioOvl`/`m_audioOvl` 落为 `tagCpkAudioView`/`m_audioView`。

## §7 台账纪律

`CHANGE_LOG.md`/`archive/` 只追加不改写（`git diff --numstat` 对二者为 0）。注解 json 的 `source` 字段可记录来源，但不改历史条目。

## §8 读数（B 口径）

- `check_annotations`：`0 new errors + 19 frozen(advisory), 522 warnings — PASS`（本卡提交时；522 含他人未提交注解，lead 干净基线为 sum415/ok182/L1254 @18:03:24）。
- CPK 侧：`grep -n m_audioOvl pal3/src/Misc/CPK.cpp pal3/src/Misc/CPKTableU.h` 均旧名且一致；`git diff data/annotations/structs/CPK.json` = 0。
- `git diff --numstat data/annotations/structs/`：UIFrameWnd 2 行改、CCBTaskSlot208 删 1 成员；CPK/tagCpkAudioOvl 零改动（已撤回）。
- 生成树/`census ok`：由树同步卡提供，本卡不断言。

## §9 复跑命令

```bash
grep -ril 'ovl' data/annotations/ | wc -l
python3 pipeline/cli.py check 2>&1 | tail -3
git diff --numstat data/annotations/structs/
grep -n 'm_audioOvl\|tagCpkAudioOvl' pal3/src/Misc/CPKTableU.h
```
