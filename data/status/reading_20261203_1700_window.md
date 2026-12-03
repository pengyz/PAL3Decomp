# 窗口读数 2026-12-03 17:00（洞渊，#361 census 复核）

## 命令与结果（同一锁窗口，codegen→probe→match）

```
python3 pipeline/cli.py codegen all   # rc1（链尾 probe 判红），但 S2 cpp 182/229 ok | own-fail 47
python3 pipeline/cli.py probe all     # 182/229 ok，fail_own 47
python3 pipeline/cli.py match         # matched 1564/1700 | L1 254 | partial 1137 | LOST 0
```

`[metric] L1 字节 10536 | 重定位覆盖 2780 (26.4%) | 隐藏差异 1914 (18.2% L1 / 68.8% 重定位)`；
站点值核对 `ok=3018 mismatch=0`；符号法 `ok=145 mismatch=8`。

## 本次窗口发现并修掉的真回归（我改的，不是卡主）

- 现象：codegen 后 `UIListBox.cpp` 失败（`L1500/1508 C2228 left of '.m_dwTrickID' must have class`），`L1 254→242`、LOST 12。
- 根因：`#357` 把 `stage4_substitution._try_global_name` 的具名全局解析换成 `global_overlap.resolve_named_global` 时，**丢了原实现的「自身实例优先」守卫**——某全局地址本身就是 `g_gamefrm` 这类实例的起点时，旧代码 `if base == addr: return None` 直接放弃分解；新路径却继续按 `m_pDialog` 偏移分解成成员路径，生成了 `g_gamefrm.m_pDialog.m_dwTrickID[361]`（把指针槽位当结构体用）。
- 修法：`pipeline/gen/stages/stage4_substitution.py` 在调用 `resolve_named_global` 前恢复守卫 `any(b == addr for b in store.struct_instances) ⇒ return None`，并在 `tests/test_global_overlap.py` 加 `test_exact_instance_not_decomposed`。
- 结果：`ok 180→182`、`L1 242→254`（LOST 0），8 条分解集不变。

## 教训

`#357` 的 A/B 两态只对比了「开/关分解」，没有覆盖「同一个全局地址本来就有独立实例」这一支；**替换一个函数时，旧函数里的提前返回分支要逐条列出来核对**，否则等价性只在采集到的样本上成立。
