# mrect_allowlist 的 `signature` 标签改名 `site`（#260）

**结论：28 处 `"signature": "sig-N"` 是站点位面标签、不是 ABI 签名；全仓无代码读该键，纯数据改名；值域逐条不变；两态 codegen `tree_sha` 相同、`check` PASS、N16 行内 `signature=` 69→41。**

## 1. 为什么这 28 条不是签名

`data/annotations/mrect_allowlist.json` 是「型名替换缺陷」的定向逆转清单（#259 取证结论：28 条是 `sig-1` 定向应用站点，`sig-2` 9 条经深验豁免、不入清单）。每个 site 的真实语义是「**哪个模板变体/哪条判别规则在哪个文件行应用**」：

| 键 | 语义 | 是否 ABI |
|---|---|---|
| `file` / `line` | 站点锚（行锚定） | 否 |
| `current` / `target` | 替换前/后源码串（校验+应用） | 否 |
| `n` | 序号 | 否 |
| `evidence` | 判别证据 | 否 |
| `signature: "sig-1"` | **该站点所属的序列化位面标签**（sig-1=定向清单、sig-2=豁免） | **否** |

它被 `grep '"signature"'` 与 #254 的退役字段口径（`structs`/`functions` 的 ABI 签名键）同名不同义地卷进「签名遗留」计数；本卡把该键改名为 `site`，值 `sig-N` 一字不改。

## 2. 消费点（改前逐个查）

```
grep -rn 'mrect_allowlist' pipeline/ tools/
```
命中 10 行（8 处代码 + 2 行注释），原文：

```
pipeline/gen/ast_transform.py:2522:# ⚠️ 禁全量逆转（1373 处真访问）。清单=data/annotations/mrect_allowlist.json。
pipeline/gen/ast_transform.py:2525:def apply_mrect_allowlist(code, entries, unit_name=None):
pipeline/gen/stages/stage4_substitution.py:2275:                                   apply_mrect_allowlist)
pipeline/gen/stages/stage4_substitution.py:2287:                'data', 'annotations', 'mrect_allowlist.json')
pipeline/gen/stages/stage4_substitution.py:2290:            result, _applied, _skipped = apply_mrect_allowlist(
pipeline/gen/stages/stage4_substitution.py:2299:            result, _a2, _s2 = apply_mrect_allowlist(
pipeline/gen/stages/stage4_substitution.py:2305:        # 三态：行锚定+current 串校验+顺序消费回退（apply_mrect_allowlist 本体）。
pipeline/gen/stages/stage4_substitution.py:2310:            result, _a4, _s4 = apply_mrect_allowlist(
pipeline/gen/stages/stage4_substitution.py:2320:            result, _a5, _s5 = apply_mrect_allowlist(
pipeline/gen/stages/stage4_substitution.py:2332:        #     result, _a3, _s3 = apply_mrect_allowlist(
```

逐处读：只读 `file/line/current/target` 四键（`ast_transform.py:2536-2552` 的 `e['file']/e.get('line')/e['current']/e['target']`），**没有任何代码读取 `signature` 键**。故本卡只改数据，明写「仅人工查阅/外部工具」。

## 3. 改名与值域

```
grep -c '"signature"' data/annotations/mrect_allowlist.json   28 → 0
grep -c '"site"'        data/annotations/mrect_allowlist.json    0 → 28
```
28 个值改前/改后逐一对照：`sorted(va)==sorted(vb)` 且**顺序也相同**（脚本输出 `count 28 28 set_equal True seq_equal True`）。

## 4. 门禁

| 项 | 改前 | 改后 |
|---|---|---|
| `check_annotations` 尾行 | `0 new +22 frozen,113 warnings PASS` | `0 new +22 frozen,113 warnings PASS` |
| N16 行内 | `declaration_only=0 signature=69 sig=0` | `declaration_only=0 signature=41 sig=0` |
| `codegen all` | rc=0 | rc=0 |
| `tree_sha`（A/B 同注解、仅切 mrect 键名） | `90065eb…`（旧键） | `90065eb…`（新键，逐字节相同） |

N16 的 `signature=` 69→41 = 本卡 −28；warnings 总数不因本卡变化（N16 是**一行**摘要，键数在行内）。改后首跑曾多 1 条 `REF:gen 树早于最新注解`，是 codegen 前注解刚被并发卡改过的时序告警，重跑 codegen 后消失。

## 5. 边界

- 只改 `data/annotations/mrect_allowlist.json`（+本 doc）；未动 pipeline 代码。
- A/B 两次 codegen 均无并发进程、按令牌持锁；两态 sha 相同只证「本键名不影响产物」。
