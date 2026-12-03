# 读数起点变更：导出集被覆盖后重跑（2026-12-03）

## 发生了什么

- `asm/pal3/decomp/` 在 13:43 后被一次**不完整导出**覆盖（只剩 1,372 个 JSON）。
- #357 需要 A/B 两态对比，执行者（承宇）在 15:26 重跑完整 `apply→export`：**3,589 个函数 / 228 个 cpp**。
- 此后全树读数为 `229 单元 / ok 180 / fail_own / sum 408`，与旧起点 `ok 182 / sum 426` 不同。

## 判定

这是**比对总体的变化**（decomp 集从 1,372 → 3,589），不是代码退化：

- #357 的 A/B 两态（仅 `PAL3_NO_GLOBAL_OVERLAP` 开关）`census` 逐单元 diff **0**；
- `tree_sha` 差异只落在 `_manifest.json` / `globals.cpp` / `globals.h` 三处，且形态是「同一地址只剩一份定义」。

## 处置

- **不改 `s4_baseline.json` 的棘轮理由**：本次未做显式 rebaseline；下一次读数以 `ok 180 / sum 408` 为起点，并在对比时注明「旧起点 182/426 对应 1,372 的旧导出集」。
- 若后续要恢复旧起点可比性，必须**同时**给出旧 decomp 集（本次未保留）或显式 rebaseline 并写明理由。

## 命令

```bash
ls asm/pal3/decomp | wc -l           # 3591（含 2 个索引文件）
python3 pipeline/cli.py probe all    # 229 单元
python3 pipeline/cli.py check        # 0 new errors + 19 frozen(advisory)
```
