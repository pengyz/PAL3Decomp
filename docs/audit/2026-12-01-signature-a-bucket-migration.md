# A 桶 9 条 signature → sig_model 迁移（#262）

## 0. 范围与判据

来源 `docs/audit/2026-12-01-signature-retirement-roadmap.md` §2：现役 ABI `signature` 共 32 条，A 桶 9 条（可机械转）、B 桶 23 条（需取证）。本卡**只做 A 桶 9 条**，B 桶一条不碰。

转换规则：`RET __thiscall (T1, T2…)` ⇒ `{"return": RET, "cc": "__thiscall", "params": [{"type": T1}, …]}`，逐 token 对应，不增不减；`this` 不写进 `params`（thiscall 隐含）。地址与名字不变。

## 1. 逐条映射

| # | 地址 | 名字 | signature 原文 | sig_model |
|---|---|---|---|---|
| 1 | `0x004e4d50` | `CloseCommandDialog` | `BOOL __thiscall ()` | `{"return":"BOOL","cc":"__thiscall","params":[]}` |
| 2 | `0x004b7f70` | `nullsub` | `int __thiscall ()` | `{"return":"int","cc":"__thiscall","params":[]}` |
| 3 | `0x004cded0` | `InitEffClass` | `int __thiscall ()` | `{"return":"int","cc":"__thiscall","params":[]}` |
| 4 | `0x004867f0` | `InitChildPanels` | `int __thiscall ()` | `{"return":"int","cc":"__thiscall","params":[]}` |
| 5 | `0x00452fd0` | `ctor` | `int __thiscall ()` | `{"return":"int","cc":"__thiscall","params":[]}` |
| 6 | `0x00527950` | `ctor` | `int __thiscall ()` | `{"return":"int","cc":"__thiscall","params":[]}` |
| 7 | `0x00439030` | `ctor` | `int * __thiscall ()` | `{"return":"int *","cc":"__thiscall","params":[]}` |
| 8 | `0x0043bce0` | `ctor` | `int * __thiscall ()` | `{"return":"int *","cc":"__thiscall","params":[]}` |
| 9 | `0x10021680` | `GetDynVertBuf` | `gbDynVertBuf * __thiscall (unsigned int)` | `{"return":"gbDynVertBuf *","cc":"__thiscall","params":[{"type":"unsigned int"}]}` |

说明：第 2 条 `nullsub` 为现名，语义待证；本卡只动签名不动名（改名需另卡取证）。

## 2. 现场读数（每次跑都对应盘上状态）

- 改前：`check_annotations` N16 `signature=41`；`tree_sha 90065ebeb2d8a7c682b4918c9448c30607887c1dabf2b6c112625106e57031ba`。
- 转 8 条后：N16 `signature=33`、`0 new errors + 22 frozen(advisory), 114 warnings — PASS`；`codegen all` rc=0，`tree_sha` 同上。
- 转满 9 条后：N16 `signature=32`、`0 new errors + 22 frozen(advisory), 114 warnings — PASS`；`codegen all` rc=0，`tree_sha` 仍 `90065eb…`（逐字节相同）。

## 3. 写域冲突与处置

`data/annotations/structs/UIProgressBar.json` 同文件另有 #257 的 `product_of`（`0x004439130→0x00439130`）未提交。前 8 条先落盘；第 7 条按 lead 给的 15 分钟时限等 #257 提交。落第 7 条后，#257 的提交 `c1de23c2f` 恰好在我改动之后落盘，把我改的这条 `sig_model` 一并带进了该提交（`git show c1de23c2f -- data/annotations/structs/UIProgressBar.json` 可见 `-"signature": "int * __thiscall ()" / +"sig_model"`）。

**归因说明**：第 7 条的转换内容属本卡，提交记录落在 `c1de23c2f`（#257）里；本卡工作树 diff 只有前 8 个文件。核本卡时以本 doc 的表 9 条 + `c1de23c2f` 的 diff 为准。

## 4. 复现命令

```
python3 pipeline/check_annotations.py 2>&1 | grep -E 'N16|^0 new'
python3 pipeline/gen/codegen.py all   # rc=0，记 tree_sha（排除 _manifest.json）
grep -h -c '"signature"' data/annotations/structs/*.json | awk '{s+=$1}END{print s}'
```

## 5. 边界

- 未改 B 桶 23 条、未改地址/名字、未改任何成员/全局。
- `sig_model` 只承载 ABI 形状；语义/归属不在本卡。
