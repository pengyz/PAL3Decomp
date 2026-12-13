# #724 剩余 nullsub：atexit 空处理器不再发射符号 + 修正 #722 基线

## 1. 判据（机制，不是名单）

`atexit(nullsub)` 是「注册一个空退出处理器」——处理器体为空，语义等价于**未注册**；
因此生成侧把 `atexit(nullsub_N)` 整体替换为 `((void)0)`，不再发射该符号。
其他 `atexit(<真实处理器>)` 保持原样。实现复用 #722 的 `emit_cpp._strip_nullsub_calls()`，
env `PAL3_DISABLE_NULLSUB_STRIP=1` 回退。

## 2. 现场量（当前树，`grep -rho "atexit(nullsub_[0-9]*)" pal3/src | sort -u`）

| 项 | 数 |
|---|---|
| `atexit(nullsub_N)` 站点 | 87 |
| 去重后不同 nullsub 名 | 87 |
| 集中文件 | CCBStage 47 / RenderTarget2 4 / UIBigMap 4 / RoleSystem 3 / CEff* 各 3 |

## 3. 单测

`tests/test_nullsub_strip.py` 7 passed（原 4 + `atexit(nullsub_15)`、`atexit(其他)`、env 回退）。

## 4. 两态实测（基线：`#717` 后 504，`#722` 后 503）

| 指标 | 改前（`#722` 后） | 本卡后 | 变化 |
|---|---|---|---|
| link unresolved | 503 | **416** | **−87** |
| link duplicates | 0 | 0 | 0 |
| S2 | 231/231 | **231/231** | 0 |
| check | PASS | **0 new errors, 8 warnings — PASS** | 0 |
| L1 | 536 | **536** | 0 |
| semantic | 47 | 47 | 0 |
| population | 3485/3866 | 3485/3866 | 0 |
| carrier.paired | 172 | 172 | 0 |

命令：

```
rm -f data/status/.PIPELINE.lock
python3 pipeline/cli.py codegen all          # S2 231/231
python3 pipeline/link_probe.py --check       # unresolved 416 / duplicates 0 / 无链接层回归
python3 pipeline/cli.py check --no-write     # 0 new errors, 8 warnings — PASS
python3 pipeline/cli.py match                # L1 536 → 536
```

## 5. #722 基线更正

`docs/audit/2026-12-13-less-symbols.md` §4 已改：665 是 #717 **之前**的树；#717 后基线是 **504**；
#722 从 504 降到 503（−1），本卡再从 503 降到 416（−87）。此前把 #717 的 −161 记到 #722 名下是错账。

## 6. 未覆盖

- 87 个 `nullsub_N` 名字本身仍存在于 `functions.json`/decomp（本卡只去掉调用符号），彻底清理属于别名/伪名批。
- 其他 less_symbols 面（`sub_` 空体、废弃 thunk）未动。
