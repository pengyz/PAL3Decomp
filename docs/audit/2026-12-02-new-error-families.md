# 真新增错误族归因（C2094 / C2102 / C2107 / C2440 与 6 条新错误）

> 卡 #284，只读。基线 = `docs/audit/2026-12-03-probe-baseline-refresh.md` §1/§4 所记的 11-30 基线（`data/status/baselines/latest.json`，2026-11-30T14:35:17，`results[*].errors[*]` 含 code+msg，基线总 665 条）。当前读数 = `data/status/probe_census.json`（`generated_at 2026-12-02T03:12:07`，229/168/61/0，500 errors）。

## 0. 口径与数字对账

| 项 | 11-30 基线 | 当前 12-02 | 差 |
|---|---|---|---|
| `RoleSystem.cpp` | 45 err | 29 err | −16 |
| `SaleUI.cpp` | 35 err | 33 err | −2 |
| `UIGameFrm.cpp` | 12 err | 10 err | −2 |
| 全局 C2094 | 0 | 4 | **+4** |
| 全局 C2102 | 3（同 msg `'&' requires l-value`） | 5 | **+2**（同 msg 计数增长：SaleUI L756/L757 各 +1；其余 3 条在同 msg 内不变：PAL3.cpp:1466 / PalScript.cpp:4532 / PalScriptMgr.cpp:3208） |
| 全局 C2107 | 3（`llegal index` 同 msg 共 3） | 7 | **+4** |
| 全局 C2440 | 173 | 137 | **−36**；其中 UIGameFrm:737 的 `'=' char * → unsigned long *` 是**该 msg 首次出现**（基线 0→当前 1，见下方命令），不是全局净增 |

「6 条新错误」按 occurrence 净增计数 = **RoleSystem 4×C2094 + SaleUI 2×C2102**（这两个都是同码计数增长；C2094 的 4 个 label msg 各不相同）；另外 5 条是 occurrence 增长（SaleUI C2107 3→7 共 +4；UIGameFrm:737 的 C2440 msg 基线 0→当前 1，是该 msg 首次出现，但全局 C2440 仍净 −36），即卡面「四个净增码」`C2094+4 / C2102+2 / C2107+4 / C2440+1` 合计 11 条净增。

四个净增码的来源单元（当前 census 全量计数）：

```
C2094 4  ：pal3/src/Role/RoleSystem.cpp（4，L811）
C2102 2  ：pal3/src/Misc/SaleUI.cpp（同 msg 计数 3→5；L756/L757）
C2107 4  ：pal3/src/Misc/SaleUI.cpp（同 msg 3→7；L756/L757/L9276/L9286/L9290/L9294/L9444）
C2440 1  ：pal3/src/Misc/UIGameFrm.cpp（L737，该 msg 基线 0→当前 1；全局 173→137 净 −36）
```

基线/当前逐条 Counter（本卡实跑，两文件都只读）：

```bash
$ python3 - <<'PY'
import json,collections
def load(rs):
    n=0;code=collections.Counter();msg=collections.Counter()
    for k,r in rs.items():
        for e in r.get('errors',[]):
            n+=1;code[e['code']]+=1;msg[(e['code'],e['msg'])]+=1
    return n,code,msg
b=json.load(open('data/status/baselines/latest.json'))['results']
c={r['unit']:r for r in json.load(open('data/status/probe_census.json'))['s2']['results']}
bn,bc,bm=load(b); cn,cc,cm=load(c)
print(bn,cn); print({x:(bc[x],cc[x]) for x in ('C2094','C2102','C2107','C2440')})
print(bm[('C2102',"'&' requires l-value")], cm[('C2102',"'&' requires l-value")])
print(bm[('C2440',"'=' : cannot convert from 'char *' to 'unsigned long *'")], cm[('C2440',"'=' : cannot convert from 'char *' to 'unsigned long *'")])
PY
665 500
{'C2094': (0, 4), 'C2102': (3, 5), 'C2107': (3, 7), 'C2440': (173, 137)}
3 5
0 1
```

> 与 thread 复核意见的差异：对影说「C2440 该 msg 基线已有 5 条」，按 `latest.json` 逐条 Counter 实测是 **0→1**（该 msg 在基线 0 命中）；同一条命令也确认 C2102 基线 3（同 msg），净增 +2 是计数增长。结论按上表实测口径写。

命令（本卡实跑，census 只读）：

```bash
python3 - <<'PY'
import json,collections
c=json.load(open('data/status/probe_census.json'))['s2']
for u in ('pal3/src/Role/RoleSystem.cpp','pal3/src/Misc/SaleUI.cpp','pal3/src/Misc/UIGameFrm.cpp'):
    r=[x for x in c['results'] if x['unit']==u][0]
    print(u, r['status'], len(r['errors']))
    for e in r['errors']:
        if e['code'] in ('C2094','C2102','C2107','C2440'):
            print('  ', e['line'], e['code'], e['msg'])
PY
```

## 1. 逐条归因

### 1.1 RoleSystem：4×C2094 `label 'var_18/var_4/var_8/var_C' was undefined`（L811）

生成代码（`pal3/src/Role/RoleSystem.cpp`，`ApplyMoveStep` 内内联汇编透传）：

```cpp
// L721
fstp    [esp+0x1C+var_C]
// L752-754
fld     [esp+0x1C+var_18]
...
fstp    [esp+0x1C+var_18]; pB
```

对应 decomp（`asm/pal3/decomp/RoleSystem_ApplyMoveStepdouble_int_float_char_00411e00.json`）是同一段 `__asm { ... [esp+1Ch+var_18.x] ... }`；但函数体声明的临时变量是 `gbVec3D v15; float v16/v17/v18;`，**没有任何 `var_18/var_4/var_8/var_C` 声明**——`var_*` 是 Hex-Rays 的栈槽占位名，`__asm` 文本没有做名字替换就被写进 `.cpp`。probe 把错误行记在 L811（`ApplyMoveStep` 函数边界），实际引用点是同函数内 L721/752–785 的 `__asm` 文本。

- 归因桶：**发射规则（内联汇编文本未做 lvar 名替换）**
- 落点：`pipeline/gen/stages/emit_cpp.py:930` / `:1146` 的 `_apply_lvar_overrides()`（已有数据驱动入口，`annotation_view.lvar_overrides(addr)`）；本卡只读，未补覆盖
- 结论：**可修**——为 `0x00411e00` 补 4 条 lvar_override（`var_18→v15`、`var_C/var_8/var_4→v18/v17/v16` 类），并加「asm 文本内 var_* 必须能在本函数声明中找到」的生成期检查。需要逐条对照证据，不能盲改。

### 1.2 SaleUI：2×C2102 `'&' requires l-value` + 4×C2107 `illegal index, indirection not allowed`（L756/757、L9276/9286/9290/9294/9444）

生成代码（`pal3/src/Misc/SaleUI.cpp:756-758`）：

```cpp
(*(void (**)(UIFrameContainer *, int, _DWORD *, SaleUI *))(*(_DWORD *)((UIWnd *)&this->m_unk_0x6394[v36]) + 16))(
  &this->m_unk_0x6394[v36],
  0x118[v36],
```

`0x118[v36]` 是**整数字面量当数组名**——`&` 不能作用于它，索引也不合法。同一调用在 decomp（`asm/pal3/decomp/SaleUI_InitCombatUIint_0045b990.json`）里是 `this->m_PageItemFrames[48 * *(_DWORD *)&this->m_unk_0x150_view[20]]` 这类合法成员访问；生成端把「成员基址+偏移」降级成了字面量下标。

- 归因桶：**发射规则（stage5 的下标/取址重写把成员基址表达式退化成整数字面量）**
- 落点：`pipeline/gen/stages/stage5_fixup.py` 的 `_fix_forward_addr_reg_uses` / `reg_X[` 规则族（#146 已覆盖 `reg_EDI[38]` 形；此处是 `0xOFFS[idx]` 形，未覆盖）
- 结论：**可修**——扩展同一规则：`0xHEX[expr]` → `(&(*(char*)base + 0xHEX))[expr]` 需要基址上下文，先按调用点参数类型推导；风险中等，建议单独小卡+2 条样张。

### 1.3 UIGameFrm：1×C2440 `'=' cannot convert from 'char *' to 'unsigned long *'`（L737）

```cpp
_DWORD *i;
for ( i = &this->m_aEmotesBytes[52]; *i; i += 568 )
```

注解 `data/annotations/structs/UIGameFrm.json` 的 `m_aEmotesBytes` 是 `unsigned char[13628]`（0x38d4，unverified），`&...[52]` 是 `unsigned char*`；decomp（`asm/pal3/decomp/UIGameFrm_FindActiveSlotvoid_0044ff20.json`）原文也是 `i = &this->m_aEmotesBytes[52]`，`i` 声明为 `_DWORD *` —— **decomp/注解类型不一致**，生成端没有补 cast。

- 归因桶：**注解签名/类型宽度（成员字节占位 vs 本地变量宽度）**，不是发射规则
- 落点：`data/annotations/structs/UIGameFrm.json:170-175`（`unsigned char[13628]`）；decomp 侧 `_DWORD*` 由反编译推断
- 结论：**需人拍**——要么把本地变量声明改成 `unsigned char *`（但循环体 `*i`/`i += 568` 按 DWORD 步进，会改语义），要么给该成员补 `int[3407]` 视图（需 IDA 证据），要么接受一条 cast 警告。属于「字节占位 vs 真实类型」的既有债，不建议在只读卡拍板。

## 2. 结论表

| # | 单元:行 | 码 | 归因桶 | 落点 | 可修 / 需人拍 / 不修 |
|---|---|---|---|---|---|
| 1–4 | RoleSystem.cpp:811 | C2094 ×4 | 发射规则（asm 文本未替换 var_*） | `emit_cpp.py:930/1146 _apply_lvar_overrides` + decomp 0x00411e00 | 可修（需逐条 lvar_override 证据） |
| 5–6 | SaleUI.cpp:756/757 | C2102 ×2 | 发射规则（字面量下标） | `stage5_fixup.py` 的 `0xHEX[expr]` 规则族 | 可修（小卡+样张） |
| 7–10 | SaleUI.cpp:756/757/9276/9286/9290/9294/9444 | C2107 ×4（同 msg 3→7） | 同上 | 同上 | 可修（同上） |
| 11 | UIGameFrm.cpp:737 | C2440 ×1 | 注解签名/宽度（uchar[13628] vs _DWORD*） | `structs/UIGameFrm.json:170-175` + decomp 0x0044ff20 | 需人拍（三种方案各有代价） |

不修项：无（本卡没有把任何条目判为「不修」；UIGameFrm 一条是「需人拍」，不是 CRT 边界）。

## 3. 边界

- 只读：未跑 codegen/probe/match，未改注解/源码/基线；本 doc 是唯一写入。
- 基线口径：`latest.json` 的 `results[*].errors[*]` **有 code+msg**，本 doc 的基线计数是直接对它做 `Counter` 实跑（基线总 665），不是只读 error_count；全局码计数同样对当前 census 实跑。
- 卡面「6 条」与「11 条净增」的差异已在本 doc §0 拆开写清：6 条 = occurrence 净增（RoleSystem 4×C2094 + SaleUI 2×C2102），其余 5 条 = SaleUI C2107 同 msg +4 与 UIGameFrm:737 的 C2440 该 msg 首次出现 +1。
