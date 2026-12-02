# `.rdata` 前缀名无条件 skip：类型判据前置（#317 第一闸）

## 0. 根因（原文）

`pipeline/ida/export_full.py`（改前，约 :1329-1344）：

```python
_RDATA_VA = 0x56A000
_RDATA_END = 0x57F000
_rdata_skip_names = ('dword_', 'byte_', 'word_', 'off_', 'stru_', 'unk_', 'flt_', 'asc_', 'a')
for _a_s in list(result.get('_globals', {}).keys()):
    _addr = int(_a_s, 16) if isinstance(_a_s, str) else _a_s
    if _RDATA_VA <= _addr < _RDATA_END:
        _info = result['_globals'][_a_s]
        _name = _info.get('name', '')
        if _name.startswith(_rdata_skip_names):
            _info['type'] = 'skip'
            _info['skip_reason'] = 'rdata:compiler_generated'
```

判据只有「地址落在 .rdata + 名字前缀」，完全不看注解类型 ⇒ `literal_pool` 里声明成 `int[5]` 的地址，`apply` 把类型写进 IDB 后仍被这里覆盖回 `skip`，类型永远到不了生成器。

## 1. 修法（第一闸：类型判据先于段判据）

`pipeline/ida/export_full.py`：

- 新增纯函数 `_rdata_skip_verdict(name, declared_type)` → `keep|skip`：
  - 声明类型是**非 char 数组/结构**（`int[5]`、`tagX[n]`、`GUID[2]`…）⇒ `keep`（按声明类型导出，不写 skip）；
  - `DWORD`/`float`/`char[N]`/`wchar_t`/空 ⇒ `skip`；
  - 指针类型 `X*` ⇒ `skip`（第一闸不处理间接）。
- 导出前从 `literal_pool.json.entries` 与 `globals.json` 建「地址→声明类型」表；前缀名命中时先查表，`keep` 则写回声明类型并清 `skip_reason`，否则保持原 skip。
- 逻辑只依赖「类型事实」，不看单元名/函数名。

## 2. 单测

`pipeline/gen/test_rdata_skip_override.py`（IDA 模块用占位注入后按路径加载 export_full）：

```bash
python3 -m pytest pipeline/gen/test_rdata_skip_override.py -q   # 3 passed
```

覆盖：`int[5]`/`tagRec[7]` keep、`DWORD`/`float`/`char[8]`/空 skip、keep 时 `_globals` 条目不再带 `skip_reason`。

## 3. 受控试验（临时改 `literal_pool[0x0056B6F0] = int[5]`，跑完已还原）

- `python3 tools/run_apply_export_idalib.py` → `RC=0`。
- `asm/pal3/ida_structs.json` `_globals['0x56b6f0']`：`{'name':'dword_56B6F0','type':'int[5]'}`（不再是 skip）；同批未声明的 `0x56B608` 仍 `skip`。
- `.rdata` 段前缀 skip 计数 **649 → 648**（rdata 全局总 816）。
- `codegen all` → `probe_census 2026-12-02T22:11:52`：229 单元 / **ok 170** / **sum_errors 499**（改前 505，不退化）。
- 生成文本：`pal3/src/globals.h:2791` 由 `extern int dword_56B6F0;` 变为 `extern int dword_56B6F0[5];`；`LineupUI.cpp` 的 `dword_56B6F0[v2]` 调用形**未变**——这是第二闸（生成器消费 `_globals.type` 的方式）未动，按卡面留白。

## 4. 干净态读数（试验还原后）

- `apply→export` `RC=0`；`codegen all` 跑完；`probe_census 2026-12-02T22:19:14`：229 / ok 170 / sum_errors **505**；`check`：`0 new errors + 19 frozen(advisory), 110 warnings — PASS`。
- `.rdata` 全局 816、前缀 skip **649**（与改前同：当前注解里**没有**非 char 数组声明，代码路径 0 命中，属预期）。
- `tree_sha(pal3/src)=c0155bfb62611ef8a95640ba613a187a28581e363028582c0ab8163e11d5ab57`（994 文件）。与 #312 交付的 `f2f6cc5f…` 的差异来自本轮全量 `apply→export` 刷新（改前树无快照可逐文件归因，本卡不冒充）；代码路径在无声明类型时与改前逐字节等价（判定表为空，走原 skip 分支）。

## 4.1 导出层两态（同 IDB、同注解，仅开关代码路径）

- `--export-only` 两次：补丁开（`_rdata_skip_verdict`）vs 关（硬写 `skip`），`asm/pal3/ida_structs.json`：
  `_globals` 3,669 条 diff **0**、类条目 diff **0**。
- 结论：当前注解没有非 char 数组声明 ⇒ 代码路径不触发，导出字节等价；因此 `tree_sha` 在干净态与改前一致（`c0155bfb…` 是本轮全量 apply→export 的树，不是补丁造成的差异）。

## 5. 扩展方案（Human 2026-12-02 22:07 意见：前缀启发式应直接删）

本卡**未实施**，建议另开卡，方案：

1. **删掉按名字前缀的无条件覆盖**，导出改为「注解优先」：地址在 `literal_pool`/`globals` 有声明（name 或非空 type）才进 `_globals`；无注解 ⇒ 不产生条目（既不是 `skip`，也不是伪名 extern）。
2. 对确实要抑制的编译器产物（vtables、字符串池）保留**显式、数据驱动**标记（`anonymous:true` + `reason` 来自注解/普查清单），不再用 `dword_`/`a` 前缀猜。
3. 影响面：当前 `.rdata` 前缀 skip 649 条（其中标注可用的 0 条，按 #318 普查：非 char 数组候选 78 条里只有 `0x56B6F0` 一条 `ok`）；删除后这些地址的落点需逐类确认（不导出 / 显式 anonymous），避免 `dword_` 伪名进头文件。
4. 落地顺序：先出「649 条里有注解/无注解」清单 → 改导出 → 两态 `apply→export→codegen` → `census/check` 无退化后再删旧前缀清单。

## 6. 边界

- 只改 `pipeline/ida/export_full.py`、新增 `pipeline/gen/test_rdata_skip_override.py` 与本 doc。
- 未改 `data/annotations/`（试验改动已还原）；未覆盖第二闸（生成器消费）。
- 复跑：

```bash
python3 -m pytest pipeline/gen/test_rdata_skip_override.py -q
python3 - <<'PY'
import json
g=json.load(open('asm/pal3/ida_structs.json'))['_globals']
print(g.get('0x56b6f0'))
PY
```
