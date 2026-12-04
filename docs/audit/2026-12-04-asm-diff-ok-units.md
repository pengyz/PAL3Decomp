# V5 asm-diff 首批：4 个 ok 单元的四数 + Top3 真差（2026-12-04）

## 0 取数方式与口径

本卡只交报告，不改注解、不改生成器。四个单元都能编译，用 `CL /FAcs` 现生成 `.cod` 清单，再用 V5 差分（`tools/asm_v5_diff.py` 的 **HEAD 版本**，见 §5 说明）对比 `data/status/asm_truth/<Unit>.json`。

- 真值：`data/status/asm_truth/`，`verify_asm_truth.py` 全绿（§2）。
- 生成侧：`/tmp/asm410/<Unit>.cod`，由本机 VC6 SP0 按项目编译参数现生成（`/O2 /Ob2 /Oi /Ot /Oy /GF /Gy /GX /GR /MT /Gd`，含 `include`、`pal3/src`、`tools/vc6/Include`）。
- 四数定义（`asm_diff` 的 stats）：
  - `same`：指令序列完全相同；
  - `reloc_only`：指令助记符/长度一致，差异只在重定位 4 字节（don't-care）；
  - `diff`：序列/操作数/长度不同，**属于真差**；
  - `missing`：truth 中有、生成侧找不到同名函数。
- 所有 `diff` 都是重定位 don't-care 之外的差异；`reloc_only` 单列，不混入真差。

## 1 四边形（选它的理由）

| 单元 | L1 | matched(总行) | partial | 选它的理由 |
|---|---:|---:|---:|---|
| `pal3/src/UI/UIListBox.cpp` | 12 | 65 | 53 | 当前 L1 最多的单元，且 #395/#401 已有 60 函数 truth，diff 面最大 |
| `pal3/src/Render/RenderTarget.cpp` | 10 | 38 | 28 | L1 第二，函数大（OnRender 1492 条 truth），能暴露帧布局/尾部差异 |
| `pal3/src/Misc/AStarPathFinder.cpp` | 8 | 15 | 7 | L1 第三，函数少、`same/reloc_only` 非零，适合校准差异分类 |
| `pal3/src/Combat/CCBLineupWindow.cpp` | 6 | 19 | 13 | L1 第四，含 dtor 尾调/基类折叠形态，覆盖‘长度一致但语义不同’ |

## 2 四数（原文）

truth 规模（`verify_asm_truth.py` 已 PASS；UIListBox JSON 记录 61 个含 1 个 excluded，V5 去重后 60）：

| 单元 | truth 函数 | truth 指令 | 生成函数 |
|---|---:|---:|---:|
| UIListBox | 60 | 3,377 | 65 |
| RenderTarget | 38 | 3,952 | 40 |
| AStarPathFinder | 14 | 461 | 16 |
| CCBLineupWindow | 16 | 544 | 21 |

```
UIListBox        same=0 reloc_only=4 diff=56 missing=0
RenderTarget     same=0 reloc_only=1 diff=37 missing=0
AStarPathFinder  same=2 reloc_only=5 diff=7  missing=0
CCBLineupWindow  same=0 reloc_only=2 diff=14 missing=0
```

## 3 Top3 diff 与真差归因

### 3.1 UIListBox（true diff 56，reloc 4）

| 函数 | truth/生成 条数 | 首条差异（truth vs 生成） | 归因 |
|---|---:|---|---|
| `?RefreshSelection@UIListBox@@QAEXXZ` | 19 / 11 | `push @ADDR` vs `push esi` | **source_diff**：整段参数/栈帧不同，truth 入口压参数，生成侧先保存 esi |
| `?ReleaseVtable@UIListBox@@QAEXXZ` | 11 / 10 | 末段：truth `add esp,4` / `mov dword ptr [esi],0` / `pop esi` / `ret 0` vs 生成 `add esp,4` / `pop esi` / `ret 0` | **length_only（真差）**：生成缺 `mov dword ptr [esi],0`（清 vptr），非重定位 |
| `??0UIListBox@@QAE@XZ` | 8 / 22 | `push esi` vs `push -1` | **source_diff（SEH）**：生成侧多出 SEH 展开/__ehhandler 序列 |

### 3.2 RenderTarget（true diff 37，reloc 1）

| 函数 | truth/生成 条数 | 首条差异 | 归因 |
|---|---:|---|---|
| `?InitParticleRenders@RenderTarget@@QAEHXZ` | 123 / 125 | `sub esp,12` vs `sub esp,40` | **source_diff**：栈帧大小不同（局部变量布局/数量） |
| `?Init@RenderTarget@@QAEPAHXZ` | 8 / 5 | `mov eax,ecx` vs `xor eax,eax` | **source_diff**：truth 保留 this，生成侧先清零成员 |
| `?RenderWithEffects@RenderTarget@@UAEHXZ` | 211 / 188 | `sub esp,12` vs `sub esp,36` | **source_diff**：栈帧 12 vs 36，局部对象/临时量差异 |

### 3.3 AStarPathFinder（true diff 7，reloc 5，same 2）

| 函数 | truth/生成 条数 | 首条差异 | 归因 |
|---|---:|---|---|
| `??_GAStarPathFinder@@UAEPAXI@@Z` | 11 / 37 | 第 2 条 `mov esi,ecx` vs `push edi` | **source_diff**：生成侧多出完整逐成员析构/清理，truth 走尾调 |
| `??1AStarPathFinder@@UAE@XZ` | 10 / 30 | 第 2 条 `mov esi,ecx` vs `push edi` | **source_diff**：同上，生成侧展开清理 |
| `?TryExpand@AStarPathFinder@@QAEHPAUNODE@1@HHHH@Z` | 187 / 227 | `push ebp` vs `mov ebp,esp`（入口形态） | **source_diff**：生成侧多 40 条，局部/循环展开不同 |

### 3.4 CCBLineupWindow（true diff 14，reloc 2）

| 函数 | truth/生成 条数 | 首条差异 | 归因 |
|---|---:|---|---|
| `??1CCBLineupWindow@@UAE@XZ` | 20 / 1 | `push @ADDR` vs `jmp @ADDR` | **source_diff**：truth 展开完整析构，生成侧折成一条尾调（基类 dtor） |
| `?HideAll@CCBLineupWindow@@UAEXXZ` | 78 / 96 | 末段：truth `add esi,4` / `dec edi` / `jne @ADDR` / `pop edi` / `pop esi` vs 生成 `add esi,4` / `dec ebx` / `jne short $l77421` / `pop edi` / `pop esi`；每轮生成多 `push eax` / `add esp,8` | **length_only（真差）**：生成侧每轮多 push/add esp 收尾，累计多 18 条 |
| `?Update@CCBLineupWindow@@UAEHHH@Z` | 28 / 24 | 首差：truth `cmp dword ptr @ADDR,eax` / `jne @ADDR` / `mov ecx,dword ptr @ADDR` / `and ecx,15` vs 生成 `jne short $l77436` / `and ecx,15`；末段：truth `mov ecx,dword ptr [esp+12]` / `mov edx,dword ptr [esp+8]` vs 生成 `mov ecx,dword ptr [esp+@ADDR]` / `mov edx,dword ptr [esp+@ADDR]` | **length_only（真差）**：生成少全局字段比较的 4 条，非重定位 |

## 4 真差 vs 重定位 don't-care

- 四单元 `reloc_only` 合计 12 条（UIListBox 4、RenderTarget 1、AStar 5、CCBLineup 2），这些是 V5 明确识别出的重定位 don't-care，不计入真差。
- 所有 `diff` 行都是真差：要么首条操作数/助记符不同（source_diff），要么前缀相同但一侧多/少指令（length_only）；没有「仅重定位」的行被算进 diff。
- `same` 仅 AStar 有 2 条；其余单元 0，说明当前生成物与真值几乎全序列有差，不是个别重定位噪声。

## 5 为什么用 `/tmp/asm410` 和 HEAD 版 V5

- 仓库当前 `tools/asm_diff.py` 被并发改坏：`objdump` 少了 `-Mintel`，解析器对 COFF 输出也出现 `n_cg` 与列表长度不一致（详见 #407/#410 thread），直接用会把全部函数误判 DIFF/AT&T 语法。该文件不在本卡写域，未修。
- 因此用 `git show HEAD:tools/asm_v5_diff.py` 的 HEAD 版（`--cod` 路径）取数，生成侧 `.cod` 放 `/tmp/asm410`，不碰 `pal3/src`、`data/status/asm_truth` 以外的仓库数据。
- 本卡只新增本 doc；truth 文件为本批新建，未改注解、未跑 codegen。

## 6 复跑命令

```bash
# 1) 生成 .cod（四个单元当前均为 ok；产物写 /tmp）
python3 - <<'PY'
import sys, subprocess, os
sys.path.insert(0,'pipeline'); import compare
from pathlib import Path
for u in ['pal3/src/UI/UIListBox.cpp','pal3/src/Render/RenderTarget.cpp',
          'pal3/src/Misc/AStarPathFinder.cpp','pal3/src/Combat/CCBLineupWindow.cpp']:
    src=Path(u).resolve(); obj=Path('/tmp/asm410')/(src.stem+'.obj')
    incs=[compare.VC6_INCLUDE,Path('tools/vc6/Include'),Path('include'),Path('pal3/src')]
    cmd=['wine',str(compare.VC6_BIN/'CL.EXE'),'/nologo','/c','/O2','/Ob2','/Oi','/Ot','/Oy',
         '/GF','/Gy','/GX','/GR','/MT','/Gd','/W3','/DNDEBUG','/DWIN32','/D_WINDOWS','/D_MBCS']
    cmd += [f'/I{compare.to_winpath(i)}' for i in incs]
    cmd += [f'/Fo{compare.to_winpath(obj)}','/FAcs',f'/Fa{compare.to_winpath("/tmp/asm410")}/',compare.to_winpath(src)]
    print(u, subprocess.run(cmd, capture_output=True, text=True, env={**os.environ,'WINEDEBUG':'-all'}).returncode)
PY

# 2) 取 HEAD 版 V5 并跑四单元
git show HEAD:tools/asm_v5_diff.py > /tmp/asm_v5_head.py
sed -i "s#REPO = .*#REPO = '/home/peng/workspace/PAL3Decomp'#" /tmp/asm_v5_head.py
for n in UIListBox RenderTarget AStarPathFinder CCBLineupWindow; do
  python3 /tmp/asm_v5_head.py --unit $n --cod /tmp/asm410/$n.cod --json
done

# 3) truth 校验
python3 tools/verify_asm_truth.py data/status/asm_truth/UIListBox.json \
  data/status/asm_truth/RenderTarget.json \
  data/status/asm_truth/AStarPathFinder.json \
  data/status/asm_truth/CCBLineupWindow.json
```

## 7 不可用单元

`fail_own` 的 SaleUI/RoleSystem/PalScript/CCBStage 没有生成对象，无法进入 asm-diff；按 lead 裁定留给“可编译”后续卡，不在本卡追。
