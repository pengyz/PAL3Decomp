# #742 globals 伪影第二批：asm 操作数面复扫 + off_ptr/function_static 余量

## §1 口径

- 人口：`data/status/ghost_globals.json`（population 2,440）与 `data/status/globals_artifact_progress.json` 的 `removed.rows`（218 条，第一批已删）。
- 本批写域：`data/annotations/globals.json`、`data/annotations/literal_pool.json`、`data/status/globals_artifact_progress.json`、本 doc。
- 三类处置：① asm 操作数面复扫（恢复误删）；② off_ptr 余量（仍被引用则保留，给整词证据）；③ function_static 46（需扩写域，否则如实 not_done）。

## §2 asm 操作数面复扫

方法：对 218 条已删项，各生成 12 个名形（注解名、`ida_structs` 导出名、`dword/byte/word/flt/off/unk/asc/stru` × 8 位与无前导零 hex），在 `pal3/src/**/*.cpp` 的 `__asm` 块内做整词匹配（`(?<![A-Za-z0-9_])NAME(?![A-Za-z0-9_])`）。

结果：

| 项 | 值 |
|---|---|
| 已删项 | 218 |
| 含 `__asm` 的 cpp | 7 |
| `__asm`/`_asm` 块总数 | 323 |
| 块内出现的全局标识符去重 | 45 |
| **218 已删项命中数** | **0** |
| 45 个 asm 引用全局中仍被注解者 | 45（全部，含 `dword_D8BEC4`、`flt_56A610` 等） |

| cpp | asm 块 |
|---|---|
| `pal3/src/Misc/ScriptVM.cpp` | 167 |
| `pal3/src/Role/RoleSystem.cpp` | 75 |
| `pal3/src/Combat/CCBStage.cpp` | 38 |
| `pal3/src/GameBase/PAL3.cpp` | 22 |
| `pal3/src/UI/UIScene.cpp` | 16 |
| `pal3/src/Script/ScriptSystem.cpp` | 4 |
| `pal3/src/Combat/CCBSystem.cpp` | 1 |

结论：218 条删除项没有任何一条仍被 `__asm` 块按名引用 ⇒ 无恢复项。

样本说明（卡面点名 `g_fScriptTileSize`/`0x00d8c17c`）：

- 该 VA **不在 218 条已删名单**里；`data/annotations/globals.json:5563` 仍保留 `0x00d8c17c`（`name: g_fScriptTileSize2`、`type: const unsigned int`）。
- 它的使用是 decomp 里的 float 位形读取（`*(float*)&`，`PalScriptMgr_ExecuteFrame 0x0042f460`），不是 `__asm` 操作数；当前树中 `pal3/src` 无该名引用。
- 结论：卡面样本与盘上不符（「已删 + asm 引用」两条都不成立），本批按盘上事实记录，不做恢复。

## §3 off_ptr 余量

- 当前 `globals.json` 中 `off_` 前缀条目 **36 条**（`len([k for k,v in g.items() if v['name'].startswith('off_')])`）。
- 逐条整词 grep `asm/pal3/decomp/**/*.json`：**36/36 引用 ≥1**（0 条零引用）⇒ 全部保留，不删。
- 与第一批对账：第一批删 `off_ptr 69` 条（全 0 引用）；余下 36 条即「仍被引用」集合。

## §4 function_static 46

- 台账口径：`ghost_globals.json` 分类 `function_static=41`；第一批 not_done 记 46（含后续新增）。
- 处置：**not_done**。原因：这些名是函数体内 static，去注解/改名必须扩写域到 `data/annotations/functions.json` 并在生成器侧发 `static` 声明；本卡写域不含该文件，按卡面要求如实报 not_done，不伪造落地。

## §5 删除 2 条 phantom（本批唯一删除）

判据（与第一批同源）：注解名 + 导出名 + 8 种前缀 × 两种 hex 全 0 引用，且 decomp 裸地址也 0 引用，且 IDA 导出无条目。

| VA | 注解名 | 类型 | 证据 |
|---|---|---|---|
| `0x00dba118` | `dword_DBA118` | int | decomp 全库 0 引用（名字与 `0x00DBA118`）；IDA 导出无此条目；`source` 自述 phantom_auto |
| `0x00dd553c` | `dword_DD553C` | int | 同上（`0x00DD553C`） |

其余 22 条零引用条目**不删**：6 条是无名 `skip` 墓碑（C2 删除须留墓碑）、5 条带 G7「零引用≠可删（表片段）」裁决、其余为 `const_data` 表/状态类，删除会违反既有裁决。

## §6 对账

| 类别 | 计数 |
|---|---|
| 删除（batch1 218 + batch2 2） | **220** |
| 保留（off_ptr 仍引用） | 36 |
| 保留（零引用但按墓碑/G7/表状态裁决不删） | 22 |
| 恢复（asm 命中） | 0 |
| not_done（function_static，需 functions.json 写域） | 46 |
| `globals.json` 条数 | 2400 → **2398**（batch1=2400 / batch2=2398） |

`data/status/globals_artifact_progress.json` 的对账字段：`after.total_keys=2398`、`after.batch1=2400`、`after.batch2=2398`、`removed.total=220`（`by_batch` 218+2）、`restored=0`、`kept.count=22`（含定义与三类构成）；`batch2` 子键含 `asm_rescan`/`off_ptr`/`function_static`/`removed.rows`/`before_count`/`after_count`。

## §7 门禁读数

| 门 | 结果 | 出处 |
|---|---|---|
| S2 | **231/231 ok**（own-fail 0） | `/tmp/cg742.log:324` |
| link unresolved | **293**（≤294） | `/tmp/lp742.log:7` |
| check | **0 new errors, 8 warnings — PASS** | `/tmp/check742.log:91` |
| match L1 | **537→537**、semantic 47、population 3490/3866、coverage 172 | `/tmp/match742.log:268-271` |

复跑顺序：`run_apply_export_idalib.py` → `cli.py codegen all` → `link_probe --check` → `cli.py check --no-write` → `cli.py match`。

## §8 复现

```bash
python3 - <<'PY'
import re,glob,json
# 1) 抽取 asm 块
files=glob.glob('pal3/src/**/*.cpp',recursive=True)
blocks=[];per={}
for f in files:
    txt=open(f,encoding='utf-8',errors='replace').read();n=0
    for m in re.finditer(r'(?<![A-Za-z0-9_])_*\s*__?asm\b', txt):
        k=txt.find('{',m.end())
        if k>=0 and k-m.end()<40:
            d=0;e=k
            while e<len(txt):
                if txt[e]=='{': d+=1
                elif txt[e]=='}':
                    d-=1
                    if d==0: break
                e+=1
            blk=txt[m.start():e+1]
        else:
            e=txt.find('\n',m.start()); blk=txt[m.start():e]
        blocks.append((f,blk)); n+=1
    if n: per[f]=n
ids=set()
for f,b in blocks:
    ids|={m.group(0) for m in re.finditer(r'(?<![A-Za-z0-9_])(g_|dword_|byte_|off_|unk_|asc_|stru_|flt_|word_)[A-Za-z0-9_]+',b)}
print('blocks',len(blocks),'files',len(per),'ids',len(ids))
# 2) 218 已删项 × 12 名形
d=json.load(open('data/status/globals_artifact_progress.json'))
rows=d['removed']['rows']
ida=json.load(open('asm/pal3/ida_structs.json'))['_globals']
hit=[]
for r in rows:
    v=int(r['va'],16); s={r['name']}
    e=ida.get(r['va']) or {}
    if isinstance(e,dict): s.add(e.get('name'))
    for p in ('dword','byte','word','flt','off','unk','asc','stru'):
        s.add(f'{p}_{v:08X}'); s.add(f'{p}_{v:X}')
    s={x for x in s if x}
    if s & ids: hit.append((r['va'],sorted(s & ids)))
print('deleted hits',len(hit),hit[:5])
PY
```

# off_ 整词计数
grep -rhoF -w -f <(python3 -c "import json;print('\\n'.join(v['name'] for v in json.load(open('data/annotations/globals.json')).values() if v['name'].startswith('off_')))") asm/pal3/decomp/*.json | sort | uniq -c
# 四门
python3 tools/run_apply_export_idalib.py && python3 pipeline/cli.py codegen all
python3 pipeline/link_probe.py --check && python3 pipeline/cli.py check --no-write && python3 pipeline/cli.py match
```
