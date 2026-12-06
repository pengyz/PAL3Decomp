# 建卡前的人口复核规则（2026-12-06 立）

## 规则

建卡（或 amend 卡面）里出现的任何「N 条错误」引用的**人口**，必须在建卡当时用当轮 census 复核一遍，不能抄上一份报告/GitHub/thread 里的二手数字。

```
python3 - <<'PY'
import json,collections
c=json.load(open('data/status/probe_census.json'))
print('generated_at', c.get('generated_at'))
cnt=collections.Counter()
for r in c['s2']['results']:
    for e in r.get('errors') or []:
        cnt[str(e.get('code'))]+=1
for k,v in cnt.most_common(12): print(k,v)
PY
```

## 反例（#502，2026-12-06）

- 我给 #502 写的卡面是「C4417 10 条」，来源是 `#498` 普查清单里的一句二手总结。
- 拆骨开工即证伪：当轮 `probe_census 07:47:52` 的 code 直方图里 **C4417 = 0**；`_probe_errors/**/_errors.jsonl` 0 命中；全仓唯一命中是 `asm_truth` 的地址 `0x004C4417`（误命中）。
- 处置：按 A（doc-only、人口=0、落地 0）amend 结卡；教训=「人口抄二手」会把执行者推进不存在的活。

## 配套

- 卡面写的每个数字（条数/字节/单元数）都视为**验收值**，所以必须带来源：`census generated_at` 或命令原文。
- 与「读数必须带 generated_at」「不许手改导出产物」并列为板面三条硬规则。
