# C8 产物族回迁：10 条「完全形存在但落不了库」（#633）

## 0. 结论

`data/status/n22_pair_closure.json` 的 `n22a_complete_missing` 10 条已逐条取证，全部按 **plan `declaration_only`** 落地
（不改 structs、不动 `functions.json` 改名链）：每条都能指出「完全形 = 删除式析构 / 编译器产物」的二进制证据。

- plan 追加 10 行（`entity_decisions.json` 1058 行；`git diff --numstat` +117/0，无删改其它行）。
- `check_annotations`：`0 new errors, 8 warnings — PASS`（RC0）。
- `codegen all` + 内置 probe：`230 / ok 220 / fail_own 10`（census 2026-12-10T03:59:15，与改前一致）；
  rc=1 来自 `probe s2` 对 2026-11-27 旧基线的既有漂移，不是本卡回归。
- structs/asm 零改动。

## 1. 10 条逐行定性

| # | 删除式 VA | 完全形 VA | 目标首字节（PAL3.exe） | decomp 视图名 | 定性 |
|---|---|---|---|---|---|
| 1 | `0x0041f340` | `0x0041f360` | `c7 01 c4 aa 56 00 c3` | `Actor::OnEvent(int,int)`（空体） | 删除式析构伴生；ctor/数组构造 `sub_41F2D0` 写同一 vtable `0x56aac4` |
| 2 | `0x004c34b0` | `0x004c34d0` | `55 8b e9 56 …`（SEH） | `DestroyEffCallBack(void)` | 编译器产物（SEH 帧 + 双 vptr） |
| 3 | `0x00486d00` | `0x004870c0` | SEH 帧 | `InitNPCPanel(void)` | 编译器产物 |
| 4 | `0x00420910` | `0x00420930` | `c7 01 f0 aa 56 00 e9 …` | `InitInternal(int)` | 删除式析构伴生（写 vptr 后跳转） |
| 5 | `0x00420270` | `0x00420290` | `c7 01 d8 aa 56 00 c3` | `RoleSystem::RoleSystem(void)` | 删除式析构伴生（vtable `0x56aad8`） |
| 6 | `0x0053f4d0` | `0x0053f4f0` | `c7 01 58 0a 57 00 c3` | `SceneObj::ProcessNearby`（跨类） | 删除式析构伴生（vtable `0x570a58`；decomp 跨类命名不可信） |
| 7 | `0x005279d0` | `0x005279f0` | SEH 帧 | `Destroy(void)` | 编译器产物；plan 原已有 `decompile/compiler_product`，本卡改 `exclude/declaration_only` |
| 8 | `0x0043bb90` | `0x0043bbb0` | `c7 01 b8 ac 56 00 e9 …` | `BBB0(void)` | 删除式析构伴生（vptr `0x56acb8`） |
| 9 | `0x00442d20` | `0x00442d40` | `c7 01 f0 ad 56 00 e9 …` | `_UIFrameWnd_completeDtor(int)` | complete dtor 伴生（vptr `0x56adf0`） |
| 10 | `0x0044bd20` | `0x0044bda0` | SEH 帧 | `DestroyAll(void)` | 编译器产物 |

完整证据（target 体 16 字节、`mov [ecx],vtable` 指令、deleting slot0 调用点、decomp/decompiled_c、structs 同址条目）落在
`entity_decisions.json` 每条的行内 `evidence` 字段；`basis` 指向 `n22_pair_closure.json` 的 VA，#629 §6.3 的 #1–#10。

## 2. 为什么走 plan `declaration_only` 而不是 functions 改名链

- 10 条的「完全形」都是编译器产物（删除式/SEH/complete dtor），语义上不是独立源码方法；按 naming 纪律应建模为「编译器产物对」，
  而不是发明两个名字（CLAUDE.md「编译器产物命名规约」）。
- plan `exclude + declaration_only` 是既有机制（`#176` 的 9 条同型）；`check_annotations` 对 `declaration_only` 有既有豁免路径，
  不会新增 C8 硬错。functions 改名链只适用于「同一源码函数被拆成两个入口」且需要参与源码命名竞争的场合；这里是「不参与」。
- `0x0043bbb0` 的 decomp 名 `BBB0` 是位置式名，`0x0053f4f0` 的 decomp 名甚至跨类（`SceneObj::ProcessNearby`）；
  用它们进 functions 改名链会把错误名字带进 N12 语义名检查。

## 3. 两态读数

| 项 | 改前（03:4x） | 改后（03:59） |
|---|---|---|
| census | 230 / 220 / 10 | 230 / 220 / 10 |
| `check_annotations` | `0 new + 8 warnings PASS` | `0 new + 8 warnings PASS` |
| plan 行数 | 1048 | 1058 |

`codegen all` RC=1 的唯一原因是 `probe s2` 对旧基线的既有漂移（`compile_regression`），census 自身与改前一致；
本卡未运行 `match`（写域无关）。

## 4. 复现

```bash
python3 - <<'PY'
import json
p=json.load(open('data/annotations/decompile_plan/entity_decisions.json'))
rows=p if isinstance(p,list) else p.get('decisions') or p.get('rows')
print(len([r for r in rows if r.get('source')=='#633 C8 产物族回迁']))
PY
# 期望 10
python3 pipeline/cli.py check
```

## 5. 边界与未达

- 只改 `data/annotations/decompile_plan/entity_decisions.json` 与本 doc；structs/functions/asm 零改。
- RD 的「≥6 条」已达成（10/10）；「完全形存在但落不了库」的根因是编译器产物而非库缺位，因此本卡不产生 L1/ok 增量——
  这是定性结论，不是遗漏。
