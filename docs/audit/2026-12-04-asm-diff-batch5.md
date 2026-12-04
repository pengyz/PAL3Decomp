# V5 asm-diff 第五批：8 个 ok 单元对照

生成时间：2026-12-04T22:52:29

## 0 复跑命令

```bash
# 1) truth（已落盘）
python3 tools/verify_asm_truth.py data/status/asm_diff_batch5/truth/*.json

# 2) 单测编译 COD（VC6，注意 include 顺序：/tmp/inc414 必须在 include 前）
for n in CEffExplosive ScreenEffectMgr CEffBink CEffCallBack UIProgressBar UIScenePanel CCBItemWindow CEffGrid; do
  wine tools/vc6/Bin/CL.EXE /nologo /c /O2 /Ob2 /Oi /Ot /Oy /FAcs /FaZ:\\tmp\\asm426\\$n.cod /FoZ:\\tmp\\asm426\\$n.obj /I/tmp/inc414 /Iinclude /Ipal3/src /Itools/vc6/Include pal3/src/<path>/$n.cpp
done

# 3) V5（临时副本，不改仓库 tools/asm_diff.py）
python3 /tmp/asm_v5_426b.py --unit <Unit> --cod /tmp/asm426/<Unit>.cod --json
```

## 1 四数与 truth

| 单元 | truth 函数/指令 | same | reloc_only | diff | missing | truth | 生成 |
|---|---:|---:|---:|---:|---:|---:|---:|
| CEffExplosive | 12/1009 | 2 | 0 | 10 | 0 | 12 | 16 |
| ScreenEffectMgr | 18/842 | 3 | 3 | 12 | 0 | 18 | 26 |
| CEffBink | 9/610 | 3 | 0 | 5 | 0 | 8 | 11 |
| CEffCallBack | 9/462 | 3 | 0 | 5 | 0 | 8 | 10 |
| UIProgressBar | 9/783 | 3 | 0 | 6 | 0 | 9 | 11 |
| UIScenePanel | 18/1927 | 3 | 0 | 13 | 0 | 16 | 19 |
| CCBItemWindow | 9/413 | 1 | 1 | 7 | 0 | 9 | 12 |
| CEffGrid | 9/647 | 1 | 0 | 8 | 0 | 9 | 13 |
| **合计** | 93（含排除4）/对照89、6693 | 19 | 4 | 66 | 0 | — | — |

> truth 路径：`data/status/asm_diff_batch5/truth/<Unit>.json`；V5 原始 JSON：`data/status/asm_diff_batch5/<Unit>_v5.json`。

## 2 每单元 Top3 首差异（第 i 条指令）

| 单元 | 函数 | i（指令序号/偏移） | 我方指令 | 原函数指令 |
|---|---|---:|---|---|
| CEffExplosive | `??1CEffExplosive@@UAE@XZ` | 0 | `push ebx` | `push -1` |
| CEffExplosive | `?ResetState@CEffExplosive@@UAEXHHHH@Z` | 32 | `<end>` | `<end>` |
| CEffExplosive | `?Destroy@CEffExplosive@@UAEXXZ` | 0 | `push ecx` | `sub esp,28` |
| ScreenEffectMgr | `?AdvanceAge@ScreenEffectMgr@@QAEXM@Z` | 3 | `fld [ecx+12]` | `fcomp [ecx+12]` |
| ScreenEffectMgr | `??0ScreenEffectMgr@@QAE@XZ` | 0 | `push ecx` | `push -1` |
| ScreenEffectMgr | `??1ScreenEffectMgr@@UAE@XZ` | 0 | `push ebx` | `push -1` |
| CEffBink | `??1CEffBink@@UAE@XZ` | 2 | `test ebp,ebp` | `push esi` |
| CEffBink | `?Update@CEffBink@@UAEHH@Z` | 0 | `push ebx` | `push ebp` |
| CEffBink | `?RenderEffectPass@CEffBink@@UAEXM@Z` | 3 | `push esi` | `lea ebx,[ecx+12]` |
| CEffCallBack | `??1CEffCallBack@@UAE@XZ` | 2 | `test ebp,ebp` | `push esi` |
| CEffCallBack | `?ResetState@CEffCallBack@@UAEXHHHH@Z` | 0 | `fld [esp+@ADDR]` | `mov eax,[esp+@ADDR]` |
| CEffCallBack | `?Update@CEffCallBack@@UAEHH@Z` | 0 | `push ebx` | `push ebp` |
| UIProgressBar | `??1UIProgressBar@@UAE@XZ` | 0 | `push ebx` | `push -1` |
| UIProgressBar | `??_GUIProgressBar@@UAEPAXI@Z` | 0 | `push ebx` | `push esi` |
| UIProgressBar | `?Render@UIProgressBar@@UAEXXZ` | 0 | `sub esp,132` | `sub esp,136` |
| UIScenePanel | `?Render@UIScenePanel@@UAEXXZ` | 0 | `sub esp,84` | `sub esp,120` |
| UIScenePanel | `?Update@UIScenePanel@@UAEHHH@Z` | 32 | `<end>` | `<end>` |
| UIScenePanel | `??1UIScenePanel@@UAE@XZ` | 0 | `push esi` | `push -1` |
| CCBItemWindow | `??0CCBItemWindow@@QAE@XZ` | 2 | `call @ADDR` | `lea ecx,[esi+96]` |
| CCBItemWindow | `??_GCCBItemWindow@@UAEPAXI@Z` | 2 | `push esi` | `call @ADDR` |
| CCBItemWindow | `??1CCBItemWindow@@UAE@XZ` | 0 | `push esi` | `push -1` |
| CEffGrid | `??0CEffGrid@@QAE@XZ` | 3 | `mov [eax],offset flat:@ADDR` | `mov [eax+4],ecx` |
| CEffGrid | `?AllocEffect@CEffGrid@@UAEPAXXZ` | 0 | `push ecx` | `push 4280` |
| CEffGrid | `??1CEffGrid@@UAE@XZ` | 0 | `push ebx` | `push -1` |

> 生成侧为 `/FAc` 指令流，原函数侧为 `original/PAL3.exe` 反汇编；`@ADDR` 已归一化；`<end>` 表示两侧在该位置均已结束（长度差）。

## 3 可落地条目

### 3.1 CCBItemWindow：`binary_size` 188 → ≥473（A 级）

- 落点：`data/annotations/structs/CCBItemWindow.json` 的 `binary_size`；当前 188。
- 证据1（ctor）：`0x004461B0` 第6条 `c6 86 d8 01 00 00 00 mov BYTE PTR [esi+0x1d8],0x0` ⇒ 对象至少 0x1d9=473B。
- 证据2（成员）：同 ctor 第3-5条 `8d 4e 60 lea ecx,[esi+0x60]` → `e8 ... call 0x43B3E0`，被调函数体写 `[esi+0x164]`、`[esi+0x16c]` 等，说明 `0x60` 是**内嵌子对象**（≥0x170B），不是注解写的 `UIPushButton *`；`0x60+0x178=0x1d8` 与 ctor 写的尾字节吻合。
- 预期效果：修正类尺寸后，生成器不会再按 188B 截断对象/布局，后续 `[esi+0x1d8]` 不会被判越界；成员 0x60 的类型应改为内嵌子对象（候选 `UIButtonEXA` 376B，需下一卡用 0x43B3E0 的写点定名）。
- 非 lvar：差异发生在函数入口前的对象布局与 ctor 写入偏移；lvar 只影响局部变量和栈帧。

### 3.2 全局 `0x0056A644` 缺注解（B 级）

- 落点：`data/annotations/globals.json` 新增 `0x0056A644`（float，值 `0.0f`，PE 原始字节 `00 00 00 00`）。
- 证据1：`UIProgressBar::FindChildByName` `0x0043FDF3 d8 1d 44 a6 56 00 fcomp DWORD PTR ds:0x56A644`（原函数直接读全局）。
- 证据2：生成侧同位置写 `fcomp __real@4@0`（命名浮点字面量），说明生成器把全局常量折成匿名 literal，无法回到 `g_...` 符号。
- 预期效果：注解该 float 后，生成器对 `0x56A644` 的引用应发为全局符号而不是 `__real@4@0`；语义名建议 `g_fProgressEpsilon`（比较容差），需下一张 globals 卡定名。
- 非 lvar：`0x56A644` 是 `.rdata` 全局，不是栈变量；差异来自常量折叠/全局未注解。

### 3.3 生成器规则：vptr 写入偏移硬编码 0（B 级规则缺口）

- 落点：`pipeline/gen/stages/stage5_fixup.py`（或构造器发射路径）对 `CEffGrid` 这类 vptr 不在 +0 的类，写 vptr 时应使用类的真实 vptr 偏移，而不是固定 `[this+0]`。
- 证据1：`CEffGrid::CEffGrid` `0x004C9550` 第14条 `c7 40 0c 5c f9 56 00 mov DWORD PTR [eax+0xc],0x56F95C`（vptr 在 +0xc）。
- 证据2：生成侧同函数第4条 `mov [eax],offset flat:0x56F95C`（写到 +0），随后才 `mov [eax+4],...`，导致整个 ctor 偏移错位。
- 预期效果：ctor 首个 vptr 存储从 `[this]` 改为 `[this+0xc]`；规则级 before=`emit_vptr_store(this,0)`，after=`emit_vptr_store(this,class_vptr_offset)`。
- 非 lvar：vptr 是对象字段写入，不是局部变量。

## 4 生成器规则缺口（单列）

1. **vptr 偏移**：见 3.3，至少 `CEffGrid` 一个单元可复现；同一规则在 MI 次表类上都要查。
2. **匿名浮点字面量**：见 3.2，生成器把已存在全局 `0x56A644` 折成 `__real@4@0`；规则应在常量池命中已注解全局时优先发符号。
3. **SEH 前置块**：CEffExplosive/ScreenEffectMgr/UIScenePanel 的 `??1`/ctor 首差异是 `push -1; push @ADDR; mov eax,0` vs 无 SEH 前导；这是反编译输出丢 SEH，不是注解能表达，归生成器/反编译器边界。

## 5 下一批建议单元（按剩余 diff 条数/成本）

| 顺序 | 单元 | 本批四数参考 | 预计可落地条数 |
|---:|---|---|---:|
| 1 | UIListBox | 12 L1、diff56（#410 已测） | 3–4 |
| 2 | RenderTarget | 10 L1、diff37 | 2–3 |
| 3 | CCBLineupWindow | 7 L1、diff14 | 2 |
| 4 | AStarPathFinder | 8 L1、diff7 | 2–3 |
| 5 | CEffObj / UISceneMap / UIWnd / CCBAI / CCBUIPanel | 各 5 L1 | 各 1–2 |

> 排序依据：先前批次已测 diff 条数优先；未测单元用 L1 数近似，实际以开工时现场 `--cod` 四数为准。

## 6 只读约束

- 未改 `pipeline/`、未改 `data/annotations/`、未跑 codegen；只新增本 doc、`data/status/asm_diff_batch5/` truth 与 V5 JSON。
- 未写 `data/status/s4_baseline.json`。
- `git status --porcelain` 中本卡新增仅：
  - `?? data/status/asm_diff_batch5/`
  - `?? docs/audit/2026-12-04-asm-diff-batch5.md`
- 其余 `M data/annotations/*`、`M data/status/*` 是 #425 及他人未提交改动，本卡未触碰；本卡未写 `s4_baseline.json`。
