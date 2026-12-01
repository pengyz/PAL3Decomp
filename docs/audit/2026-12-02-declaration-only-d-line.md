# D 线收尾：functions.json / globals.json 的 declaration_only 逐条定属性

- 卡：#263（D 线收尾）
- 结论：**两文件当前都不存在 `declaration_only` 字段**（worktree 与 HEAD 均为 0）；卡面所述「functions 26 条 + globals 16 条」是历史快照，现盘已由 #254/#255 与既有迁移清零。本卡不删任何字段，只把残留的 **17 处 `source` 文本里的历史注记**逐条判定，防止下一轮 `grep` 再次把它当成「现役字段」。

## 1. 前提核对（命令与输出）

```bash
python3 - <<'PY'
import json,subprocess
for f in ('functions','globals'):
    cur=json.load(open(f'data/annotations/{f}.json'))
    head=json.loads(subprocess.run(['git','show',f'HEAD:data/annotations/{f}.json'],capture_output=True,text=True).stdout)
    print(f, json.dumps(cur).count('"declaration_only"'), json.dumps(head).count('"declaration_only"'))
PY
```

输出：

```
functions 0 0
globals 0 0
```

即：**字段级 0 处**，HEAD 亦为 0；`grep -c declaration_only` 在 functions.json 命中 17 行，全部落在 `source` 字符串的备注文字里（见 §2），globals.json 0 行。

```bash
git status --porcelain data/annotations/functions.json data/annotations/globals.json   # 空
```

## 2. functions.json：17 处 `source` 历史注记（条目 → 结论 → 证据）

判定口径：这些文字是当时「声明收编形」的记录（extern 兜底、系统库原型、CRT 初始化族等），**不是字段，也不影响发射**；结论一律为「历史注记，保留原文不改」。

| # | 地址 | 名字 | 注记次数 | 结论 | 证据（source 摘要） |
|---|---|---|---|---|---|
| 1 | `0x004422e0` | ResetContainerState | 1 | 历史注记 | 类限定补全后本条=声明收编形 ⇒ declaration_only（容器重置 helper，373 调用点 thiscall 形） |
| 2 | `0x00452550` | accessor_00452550 | 1 | 历史注记 | 双注冲突按门禁处方声明收编=extern 兜底形（0 参访问器） |
| 3 | `0x00512420` | compiler_init_00512420 | 1 | 历史注记 | 同上（0 参编译器初始化族） |
| 4 | `0x00542533` | D3DXVec3Normalize | 1 | 历史注记 | d3dx9math.h 供原型，免定义体（系统库可重链接） |
| 5 | `0x00544771` | D3DXQuaternionSlerp | 1 | 历史注记 | 同上（D3DX 静态库入口） |
| 6 | `0x005090a0` | compiler_init_005090A0 | 1 | 历史注记 | 编译器初始化族，收编形 |
| 7 | `0x00431d90` | SingletonThunk_00431D90 | 1 | 历史注记 | 单例访问器 thunk，声明收编 |
| 8 | `0x00431db0` | SingletonThunk_00431DB0 | 1 | 历史注记 | 同上 |
| 9 | `0x00431e70` | SingletonThunk_00431E70 | 1 | 历史注记 | 同上 |
| 10 | `0x00431ec0` | SingletonThunk_00431EC0 | 1 | 历史注记 | 同上 |
| 11 | `0x004b6d70` | SingletonThunk_004B6D70 | 1 | 历史注记 | 同上 |
| 12 | `0x004bfd60` | SingletonThunk_004BFD60 | 1 | 历史注记 | 同上 |
| 13 | `0x00450a30` | accessor_00450A30 | 1 | 历史注记 | 0 参访问器，收编形 |
| 14 | `0x004792d0` | accessor_004792D0 | 2 | 历史注记 | 收编形 + 后续补注 |
| 15 | `0x00511ca0` | compiler_init_00511CA0 | 1 | 历史注记 | 编译器初始化族 |
| 16 | `0x005415c0` | crt_sub_005415C0 | 1 | 历史注记 | CRT 子程序，声明收编 |
| 17 | `0x004074c0` | ProcessKeyboard | 2 | 历史注记 | 收编形 + 后续补注 |

复跑生成上表：

```bash
python3 - <<'PY'
import json
d=json.load(open('data/annotations/functions.json'))
for a,v in d.items():
    s=json.dumps(v,ensure_ascii=False)
    if 'declaration_only' in s: print(a, v.get('name'), s.count('declaration_only'))
PY
```

## 3. globals.json

`declaration_only` 字段 0 处，`grep -c` 0 行；同样 HEAD 为 0。无条目需要判定，也无「数据重叠」形需要改写字段（若未来出现，应按 `overlaps_with` / 宽窄视图表达，而不是 `declaration_only`）。

## 4. 门禁

```bash
python3 pipeline/check_annotations.py | tail -1
```

输出：`0 new errors + 22 frozen(advisory), 113 warnings — PASS`。

## 5. 保留项

无。字段级 0 处 ⇒ 不存在「本轮显式保留」的 `declaration_only` 条目；17 处 `source` 文字按 §2 原样保留（历史记录，不参与门禁判定）。


## 6. 按 lead 更正口径：清 17 行文本提及（本轮落地）

### 6.1 命令原文（本机）

```
$ python3 -c "import json;d=json.load(open('data/annotations/functions.json'));print('field', d.get('declaration_only'))"
field None
$ grep -c 'declaration_only' data/annotations/functions.json   # 改前
17
$ grep -c 'declaration_only' data/annotations/globals.json     # 改前/改后
0
```

### 6.2 改法（17 行，19 处 token）

只做 token 替换：`declaration_only` → `声明收编形（extern 兜底）`；行内其余文字、出处、日期、证据链不动。改后：

```
$ grep -c 'declaration_only' data/annotations/functions.json
0
$ git diff --numstat data/annotations/functions.json
17	17	data/annotations/functions.json
$ python3 -c "import json;json.load(open('data/annotations/functions.json'));print('json ok')"
json ok
```

### 6.3 行级对照（行号 | 原文片段（改前） | 改法）

| 行号 | 原文片段（改前） | 改法 |
|---|---|---|
| 422 | `...证据账目制）：类限定补全后本条=声明收编形 ⇒ declaration_only | [sig_model 回填 202...` | `declaration_only` → `声明收编形（extern 兜底）`，其余不动 |
| 792 | `...rtexNum | [函数19登记批 收编形] declaration_only（双注冲突按门禁处方声明收编=exter...` | `declaration_only` → `声明收编形（extern 兜底）`，其余不动 |
| 805 | `...tFreeID | [函数19登记批 收编形] declaration_only（双注冲突按门禁处方声明收编=exter...` | `declaration_only` → `声明收编形（extern 兜底）`，其余不动 |
| 880 | `...284 redefinition） | [修] declaration_only=真（声明收编形：d3dx9math.h...` | `declaration_only` → `声明收编形（extern 兜底）`，其余不动 |
| 900 | `... cc 对齐 WINAPI（同上） | [修] declaration_only=真（同上） | [sig_model ...` | `declaration_only` → `声明收编形（extern 兜底）`，其余不动 |
| 2573 | `...ions 同址=体排除面，本条=声明收编形 ⇒ declaration_only（check:748 判据面） | [s...` | `declaration_only` → `声明收编形（extern 兜底）`，其余不动 |
| 2636 | `...ticInit | [函数19登记批 收编形] declaration_only（双注冲突按门禁处方声明收编=exter...` | `declaration_only` → `声明收编形（extern 兜底）`，其余不动 |
| 2652 | `...ticInit | [函数19登记批 收编形] declaration_only（双注冲突按门禁处方声明收编=exter...` | `declaration_only` → `声明收编形（extern 兜底）`，其余不动 |
| 2668 | `...gr ctor | [函数19登记批 收编形] declaration_only（双注冲突按门禁处方声明收编=exter...` | `declaration_only` → `声明收编形（extern 兜底）`，其余不动 |
| 2684 | `...OpenSCE | [函数19登记批 收编形] declaration_only（双注冲突按门禁处方声明收编=exter...` | `declaration_only` → `声明收编形（extern 兜底）`，其余不动 |
| 2700 | `...nstance | [函数19登记批 收编形] declaration_only（双注冲突按门禁处方声明收编=exter...` | `declaration_only` → `声明收编形（extern 兜底）`，其余不动 |
| 2721 | `...ce_fd20 | [函数19登记批 收编形] declaration_only（双注冲突按门禁处方声明收编=exter...` | `declaration_only` → `声明收编形（extern 兜底）`，其余不动 |
| 2742 | `...0450A20 | [函数19登记批 收编形] declaration_only（双注冲突按门禁处方声明收编=exter...` | `declaration_only` → `声明收编形（extern 兜底）`，其余不动 |
| 2755 | `...ComboID | [函数19登记批 收编形] declaration_only（双注冲突按门禁处方声明收编=exter...` | `declaration_only` → `声明收编形（extern 兜底）`，其余不动 |
| 2768 | `...RolePos | [函数19登记批 收编形] declaration_only（双注冲突按门禁处方声明收编=exter...` | `declaration_only` → `声明收编形（extern 兜底）`，其余不动 |
| 2781 | `...0541490 | [函数19登记批 收编形] declaration_only（双注冲突按门禁处方声明收编=exter...` | `declaration_only` → `声明收编形（extern 兜底）`，其余不动 |
| 2799 | `...: “[函数19登记批 2026-10-16] declaration_only 兜底（j_ 跳板 VA 机械搜未果挂账...` | `declaration_only` → `声明收编形（extern 兜底）`，其余不动 |

### 6.4 check 尾部原文

```
0 new errors + 22 frozen(advisory), 114 warnings — PASS
```

注：warnings 由改前 113 变 114（本次只做 source 文本替换，不新增结构），如实记录；`0 new errors + 22 frozen` 未变。
