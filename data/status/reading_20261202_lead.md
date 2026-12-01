# 读数快照 2026-12-02 02:5x（lead 亲自跑，窗口内无他人管线）

## 命令与结果（原样）

```
$ python3 pipeline/cli.py codegen all     # rc1（probe s2 因回归判红）
S2 cpp: 167/229 ok | own-fail 62 | imported-only 0  (21s)
$ python3 pipeline/cli.py match          # rc1（棘轮拒降，baseline 已回滚）
matched 1347/1461 | L1 220 | partial 975
[L1 ratchet] previous 221 -> current 220
[L1 ratchet] population: previous matched=1343/1452 -> current matched=1347/1461
[L1 ratchet] 丢失函数 1 个(身份差分): CEffObj::Object_FatalExit @5587791 size=7
[L1 ratchet] 新增 L1 0 个
```

## 判读

- `ok 167 / own-fail 62`：与 #250 的 167/62 持平。
- `L1 220`：与 baseline 221 差 1，差额即 `CEffObj::Object_FatalExit @5587791`（十进制写法 = 0x55434F，`_purecall` 共享桩，符号级身份差分，非字节退化，见 #265 定谳）。
- **可比总体已变化**（1343/1452 → 1347/1461）⇒ 220 与 221 不可直接比较；本轮未 rebaseline。
- 棘轮把 `s4_baseline.json` 与 detail 成对回滚到上一版，退化 detail 存档 `data/status/archive/s4_diff_detail_regressed_20261202T025627.json`。

## 本轮两处修复

1. `RoleCamera.json` 删 `0x1c`/`0x20` 两键（`0ef2d6663`）⇒ C10 两条闭账，frozen 22→20。
2. `Logger.json` 的 `FormatException` 去 varargs（`bd6145abb`）⇒ 修掉 C2511 新失败（类头兜底发 `(char *msg, ...)`、成员定义发 `(char *msg)` 不一致）。依据：108 处调用点全部单实参。

## 剩余（未修，已归因）

- `pal3/src/UI/UIQuadManager.cpp:17 atexit(InitUIQuadManagerSingleton)` → C2664：`free_functions.h:118` 发 `void InitUIQuadManagerSingleton(gbRefObject **a1)`，而 `atexit` 要求 `void(void)`。属签名层错误（atexit 实参本应零参）。
- 真新增错误族：C2094 +4、C2102 +2、C2107 +4、C2440 +1（相对 11-30 基线；由多批改动累积，非本轮单点）。

## 附：口径与可变性说明（2026-12-02 03:3x 补，回应「502 vs 501/500」）

- 本文正文的数字**只属于 02:49 那一次运行**（`/tmp/cg2.log`：`S2 cpp: 167/229 ok | own-fail 62`；`probe_census` 当次 `sum(errors)=502`）。不同次运行的 ok/总错误不同是正常现象——`data/status/probe_census.json` 是共享的可变产物，谁跑 `probe s2` 谁覆盖它。
- 03:12 又有人跑了一轮（`generated_at 2026-12-02T03:12:07`）：`ok 168 / fail_own 61 / sum(errors)=500`，且 `UIQuadManager.cpp` 已 `ok`。这一轮用到了工作区里**尚未提交**的 `data/annotations/functions.json`（`git diff --stat` = 1 insertion / 1 deletion），即 #283 的修正在盘上但未入库。
- 因此引用任何「总错误数」时**必须带运行时间戳与来源文件**；否则同一指标在三份文档里会出现 501/502/500 三个值，看起来像互相矛盾，实际只是三次不同运行。
