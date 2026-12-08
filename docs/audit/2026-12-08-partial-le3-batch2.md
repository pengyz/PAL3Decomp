# partial≤3 diff 第二批（#569）

生成时间：2026-12-08 10:07 +08:00
写域：`data/annotations/structs/Actor.json`、本文件。

## 1. 开工基线（实测）

- `python3 pipeline/cli.py match` 开工独立运行：**L1 403 / partial 1917**（卡面 401 为更早基线，按实测 403 起算）。
- `data/status/s4_diff_detail.json` 当前 `0<n_diff≤3` 共 **50** 条（batch1 登记 52 条，2 条因并行单元改动退出当前可复编集合）。
- 本卡逐条判读后 10 条；其余 40 条保留在剩余清单，未在本窗口逐条判读。

## 2. 前 10 条逐条表

| # | 函数 | 地址 | diff | 现归属 | 归一化 diff（原 \| 我方） | 形态判断 |
|---|---|---|---|---|---|---|
| 1 | Actor::CopyIfValid(char *,char *,void const *) | 0x0053afe0 | 1 | Actor | `jbe 53b00d` \| `je 53b00d` | 无符号数量比较；参数2 同时被当计数/目的指针，sig 单改不能安全翻字节 |
| 2 | Actor::Method_DB10(int) | 0x0053db10 | 1 | Actor | `mov ecx,0x17b3ed8; jmp 53d3f0` \| `mov ecx,0; call 53db1a; ret 4` | 10B 尾调 thunk；需全局/归属，不是签名一处 |
| 3 | Actor::SetVideoRegions(int,uint,int) | 0x0053af70 | 1 | Actor | `jbe 53af98` \| `je 53af98` | 数量参数无符号比较；已把 nVal 改 `unsigned int`（A 级 jbe 证据），但生成源显式 `(unsigned long)` 转换，字节未翻 |
| 4 | RoleStatePanel::GetSelected(void) | 0x004a4890 | 1 | RoleStatePanel | `mov bl,[edx+ecx+0x169]` \| `mov bl,[ecx+edx+0x169]` | 仅操作数顺序，语义等价，注解无法控制；该源文件在勘察期间被并行任务删除 |
| 5 | ScriptSystem::PassThrough(ushort,int,int) | 0x0040cbd0 | 1 | ScriptSystem | `mov [edx*4+0xc0476c],eax; ret` \| `mov [edx*4+0x3cc],eax; ret 0xc` | 原始 cdecl/全局数组，我方 thiscall/成员；需改归属+函数体 |
| 6 | Actor::CleanupStatic(int) | 0x004b7260 | 2 | Actor | `mov ecx,0xde6f70; jmp 4b70b0` \| `push 0; call 4b726a; ret 4` | 10B 尾调 thunk，全局实例缺失 |
| 7 | Actor::SetDefaultSpeedThunk(void) | 0x004b72c0 | 2 | Actor | `jmp 4b72d0` \| `mov [0],0x41c00000; ret` | 5B 尾调 thunk，生成体写成常量写空指针 |
| 8 | CCBRoleState::GetRoleExp(int) | 0x004f39f0 | 2 | CCBRoleState | `mov esi,[esp+0x10]` \| `mov esi,[esp+0xc]`；`ret 8` \| `ret 4` | 单元 ok（probe 10:04:03 errors=0），obj 可读；原文按第二参数取值、原函数 2 参，我方签名 1 参，属签名缺参+调用侧问题（历史批量补参因调用缺参已回滚，单改 sig 不安全） |
| 9 | CCBRoleState::GetRoleLevel(int) | 0x004f39a0 | 2 | CCBRoleState | `mov esi,[esp+0xc]` \| `mov esi,[esp+8]`；`ret 8` \| `ret 4` | 同 8：原文读第二参数，我方 1 参；语义 0 差异的 partial，不是编译阻塞 |
| 10 | CEffectSystem::DestroyEffects(void) | 0x004c5840 | 2 | CEffectSystem | `jmp 4c5910` \| `push ecx; call 4c5846; pop ecx; ret` | 5B 尾调 thunk；体应为转发，生成体成空调用 |

## 3. 落地与 check

只落地 1 条**类型证据修正**：`Actor.json` 的 `SetVideoRegions.nVal` 由 `int` 改 `unsigned int`。依据：原始 `0x0053af77: 76 1f jbe 0x0053af98` 是无符号零判断；`int` 生成 `je`。

- `python3 pipeline/check_annotations.py` 尾行原文：`0 new errors + 17 frozen(advisory), 53 warnings — PASS`
- 该条落地后 `match` 该函数仍 `n_diff=1`（类型改变未翻字节），因此**不宣称字节收益**；L1 总数变化见下节，不可归因本卡。
- 其余 9 条均未落地：4 条尾调 thunk/生成体错误、2 条函数体+归属、1 条操作数顺序等价、1 条生成源缺全局、2 条签名缺参+调用侧。无“落地后回退”条目。
- 曾试把 CopyIfValid 参数2 改 unsigned 的候选，因该参数同体兼作目的指针，判定 sig 单改不安全，**未改**。

## 4. 窗口四步读数

| 项 | 开工 | 收工 |
|---|---|---|
| `probe_census.generated_at` | 2026-12-08T08:54:19（上一窗口） | **2026-12-08T10:04:03** |
| probe S2 ok / fail_own / sum | 210 / 19 / 66 | **210 / 19 / 66** |
| `match` L1 / partial | 403 / 1917 | **415 / 1957** |
| matched population | 2528/2702 | **2587/2759** |

`match` 原文：`[L1 ratchet] previous 403 -> current 415`；`semantic 27 -> 30`；`population 2528/2702 -> 2587/2759`；`coverage carrier.paired=158`。

**可比性**：人口从 2702 变 2759，且共享树在窗口内被并行任务改动（Actor/RoleStatePanel 源码 09:31–09:34 变动、RoleStatePanel.cpp 被删），因此 **403→415 不可直接归因本卡**；本卡唯一落地条目的目标函数仍 n_diff=1。L1 目标“≥404”在数字上已达到，但按可比性只作窗口读数，不作收益声明。

## 5. 52 条分布（如实）

- batch1 名单：52 条；当前树可复编 `diff≤3`：**50 条**（2 条退出）。
- 逐条判读：**10 条**。
  - 可安全落地（纯类型证据，字节不翻）：**1**
  - 不可安全落地：**9**（尾调 thunk 4、签名缺参+调用侧 2、函数体+归属 2、操作数顺序等价 1；按主因各计一次，合计9）
- 未逐条判读：**40 条**（保留清单，不冒充已判定）。

## 6. 可复跑命令

```bash
python3 pipeline/cli.py match
python3 - <<'PY'
import json
d=json.load(open('data/status/s4_diff_detail.json'))
for u,rs in d['units'].items():
    for r in rs:
        if 0 < r['n_diff'] <= 3: print(r['n_diff'], r['va'], r['name'], u)
PY
python3 pipeline/check_annotations.py
```

## 7. 写域边界

本卡只改 `data/annotations/structs/Actor.json` 与本文件；`asm/**` 的 apply 产物已还原（`git status --porcelain -- asm/` 为空）。共享树还有 globals/其他 structs/pipeline 的他人在途改动，`git status --porcelain` 全量不为空，checklist 第 8 条如实记 false（非本卡写入）。
