# B 类洞第 4 批（91–120 名）：三桶判定与 Actor 两洞落地

日期：2026-12-03
卡片：#377；写域：`data/annotations/structs/`、本文件。
结论：30 处中 27 处为本类函数内 0 访问的真填充；2 处是 `Actor` 的方向停步/材质闪烁状态洞，已按指令宽度落地 9 个成员；1 处 `PalScriptMgr 0x1470` 洞内有 `GetData` 读取的 DWORD，但语义未定，列待证据。`binary_size` 全部不变，check 尾行 PASS。

## 0 基线与口径

- 开工时 `git status --porcelain data/annotations/structs/Actor.json` 为空；Actor `binary_size=820`。
- 候选来源：当前生成头 `pal3/src/**/*.h` 中 `char _gap_/_tail_[N]; // +0x...` 声明，排除 `_ns_udts`/`_inline_*`，只取 `N ≤ 128` 且 `start > 0`；按 `(−N, 类名, 偏移)` 排序后的第 91–120 名，共 30 条。
- 本窗口该过滤口径读到 **1,068 条 / 15,197B**。与 #353 的 1,064 条相差 4 条：那之后 #368（CCBStage 0xA8 数组）、#371（5 类 dtor 元数据）以及并发卡都改过生成头，条数不是固定常量。
- 访问聚类：读 `asm/pal3/function_identity.json` 的 `rows` **3,513 行（含 ctor/dtor）**，建 `[va, va+size) → ann_class` 区间；扫 `data/status/_disasm_cache.txt`，凡内存操作数含 `+0xOFF`、基址非 esp 且指令地址落在该类区间内的存取计数。函数头缺失的 18 行 `size=None` 不参与。
- 口径限定：本计数只保证“该类的函数里出现了这个偏移”，不保证基址一定是 `this`；命中后逐条回读函数前几条指令确认基址寄存器。表里的“类内访问”是命中总数，“精确起点”在 §1.1 单列。

## 1 三十处三桶表

| # | 类 | 偏移 | 字节 | kind | 类内访问 | 判定（三桶） |
|---:|---|---:|---:|---|---:|---|
| 91 | `tagRoleTaskData` | `0x18` | 48 | `_gap_` | 0 | real_padding |
| 92 | `TextureLibDataBase` | `0x215` | 47 | `_gap_` | 0 | real_padding |
| 93 | `TextureLib` | `0x51` | 46 | `_gap_` | 0 | real_padding |
| 94 | `Actor` | `0x2d8` | 45 | `_gap_` | 16 | type_error（已落地 4 成员） |
| 95 | `CCBTaskGroup` | `0xa18` | 44 | `_gap_` | 0 | real_padding |
| 96 | `PalScript` | `0x738` | 44 | `_gap_` | 0 | real_padding |
| 97 | `PalScriptMgr` | `0x24c` | 44 | `_gap_` | 5 | real_padding（+0x274 基址非 this） |
| 98 | `PropUI` | `0x2a4` | 44 | `_gap_` | 0 | real_padding |
| 99 | `ScriptSystemData` | `0xc0c` | 44 | `_gap_` | 0 | real_padding |
| 100 | `TextureLib` | `0x104` | 44 | `_gap_` | 0 | real_padding |
| 101 | `UICamera` | `0xe4` | 44 | `_gap_` | 0 | real_padding |
| 102 | `CG_UI` | `0x2164` | 40 | `_gap_` | 0 | real_padding |
| 103 | `JusticeBookUI` | `0xd24` | 40 | `_gap_` | 0 | real_padding |
| 104 | `JusticeBookUI` | `0x1044` | 40 | `_gap_` | 0 | real_padding |
| 105 | `PalScriptMgr` | `0x1604` | 40 | `_gap_` | 0 | real_padding |
| 106 | `PropUI` | `0x230` | 40 | `_gap_` | 0 | real_padding |
| 107 | `PropUI` | `0x4ff8` | 40 | `_gap_` | 0 | real_padding |
| 108 | `PropUI` | `0x6954` | 40 | `_gap_` | 0 | real_padding |
| 109 | `ScriptSystem` | `0x280` | 40 | `_gap_` | 0 | real_padding |
| 110 | `ScriptSystemData` | `0x8ac` | 40 | `_gap_` | 0 | real_padding |
| 111 | `ScriptSystemData` | `0x924` | 40 | `_gap_` | 0 | real_padding |
| 112 | `ScriptSystemData` | `0xbdc` | 40 | `_gap_` | 0 | real_padding |
| 113 | `Actor` | `0x2ad` | 39 | `_gap_` | 25 | type_error（已落地 5 成员） |
| 114 | `CCBTaskSlot208` | `0x94` | 36 | `_gap_` | 0 | real_padding |
| 115 | `Camera` | `0xb8` | 36 | `_gap_` | 0 | real_padding |
| 116 | `GeomNode` | `0xdc` | 36 | `_gap_` | 0 | real_padding |
| 117 | `PalScriptMgr` | `0x94c` | 36 | `_gap_` | 0 | real_padding |
| 118 | `PalScriptMgr` | `0x1470` | 36 | `_gap_` | 1 | type_error（0x1490 DWORD，待语义） |
| 119 | `RoleSystem` | `0x668` | 36 | `_gap_` | 0 | real_padding |
| 120 | `RoleSystem` | `0xfc0` | 36 | `_gap_` | 0 | real_padding |

### 1.1 命中明细与基址核对

```
# Actor 0x2ad（this=esi/ebp，已由函数头 `mov esi,ecx` / `mov ebp,ecx` 证实）
0x530b03  mov BYTE PTR [esi+0x2ad],al
0x531c5d  mov BYTE PTR [ebp+0x2ad],0
0x531bf6  mov al,BYTE PTR [ebp+0x2ad]
# Actor 0x2d8
0x530ba5  mov DWORD PTR [esi+0x2e4],edx
0x531789  mov al,BYTE PTR [ebp+0x2f0]
0x53179f  mov DWORD PTR [ebp+0x2e8],eax
0x5317a5  mov DWORD PTR [ebp+0x2ec],eax
0x5317ab  mov BYTE PTR [ebp+0x2f0],1
# PalScriptMgr 0x1470
0x525080  mov eax,DWORD PTR [ecx+0x1490]; ret
# PalScriptMgr 0x24c —— 命中基址不是 this，剔除
0x420b55  mov esi,DWORD PTR [ebp+0x274]   ; ebp = 函数参数 a2
0x42afbc  mov eax,DWORD PTR [edi+0x274]   ; edi = g_pRoleSystem
```

**hidden_member_ctor_init：0 条。** 3,513 行 identity 里 `ann_kind=ctor`/`flags` 含 `ctor` 的函数全部在区间内；再对 30 个洞区间筛 `[reg+off]`，没有一条命中落在构造器函数里。因此本批没有可填“构造器地址 + 写入指令”的条目，不是漏扫。

## 2 落地 9 个成员（2 个洞，`binary_size` 820 不变）

| 洞 | 偏移 | 成员名 | 类型 | 证据等级 | 证据 |
|---|---:|---|---|---|---|
| Actor 0x2ad | `0x2ad` | `m_bDirStopDistancePending` | `unsigned char` | A | `0x530b03/0x531c5d/0x531bf6`；decomp 372 `if (*(&m_bDirFlag+1))`、389 清零、ResetTransformState 置 1 |
| Actor 0x2ad | `0x2b0` | `m_fDirStopDistance` | `float` | A | `0x531b7f/0x531c10`；decomp 398 存 `m_fDistAccum`、388 以 float 读入 ValidateRange |
| Actor 0x2ad | `0x2b4` | `m_dwDirStopTickCurrent` | `unsigned int` | A | `0x531c10/0x531c33`；decomp 376-383 GetTickCount 存当前 |
| Actor 0x2ad | `0x2b8` | `m_dwDirStopTickLast` | `unsigned int` | A | `0x531c16/0x531c29`；decomp 377/386 上一 tick |
| Actor 0x2ad | `0x2bc` | `m_bDirStopTimerStarted` | `unsigned char` | A | `0x531c1c/0x531c47`；decomp 374 惰性初始化、379 置 1、387 清零 |
| Actor 0x2d8 | `0x2e4` | `m_nMaterialBlinkInterval` | `int` | A | `0x530ba5/0x531789`；decomp 243 `rand()%2600+1000`、235 超时阈值 |
| Actor 0x2d8 | `0x2e8` | `m_dwMaterialBlinkStartTick` | `unsigned int` | A | `0x53179f/0x5317c2`；decomp 228 初始化 GetTickCount |
| Actor 0x2d8 | `0x2ec` | `m_dwMaterialBlinkLastTick` | `unsigned int` | A | `0x5317a5/0x5317b8`；decomp 229/233/241 GetTickCount 差值 |
| Actor 0x2d8 | `0x2f0` | `m_bMaterialBlinkTimerStarted` | `unsigned char` | A | `0x5317ab/0x5317d2`；decomp 225/230/242 置位/清零 |

- 证据等级 A：写入/读取由指令宽度（BYTE/DWORD）和 decomp 行号共同确定；不是按“同字节档”补洞。
- `Actor.json` `binary_size` 前后均为 **820**；`known_members` 127 条（新增 9 条）。落点只新增成员，不改既有成员。
- 已在 `Actor.json` 内保留原 `m_bDirFlag@0x2ac`、`m_nAnimCounter@0x2d4`；新增成员填在两者之后的空档，0x2bd–0x2e3、0x2f1–0x304 仍有填充未动。

## 3 门禁

```
$ python3 pipeline/cli.py check 2>&1 | tail -n 3
0 new errors + 19 frozen(advisory), 519 warnings — PASS
```

- check 尾行必须按 `0 new errors + 19 frozen(advisory)` 读；`519 warnings` 是并发 `pipeline/gen` 改动后的当前警告总数，本卡只动 `Actor.json`，未新增 warning。
- 未跑 codegen/probe/match（卡片未要求，写域也不含 `pal3/src`）。

## 4 待证据

| 类 | 偏移 | 命中 | 结论 |
|---|---:|---|---|
| `PalScriptMgr` | `0x1470` | `0x525080 GetData: mov eax,[ecx+0x1490]; ret` | 洞内 `0x1490` 是真实 DWORD，但 GetData 只是透传、无调用点可判用途；没有名字/类型之外的证据，未落地 |
| `PalScriptMgr` | `0x24c` | `0x420b55 [ebp+0x274]`、`0x42afbc [edi+0x274]` | 基址分别是函数参数和全局 `g_pRoleSystem`，不是本类 `this`；判真填充 |

## 5 复跑命令

```bash
# 1) 候选与排序（过滤 ≤128B、start>0、排除 _ns_udts/_inline_）
python3 - <<'PY'
import glob,re
D=re.compile(r"char\s+(_gap_|_tail_)([0-9A-Fa-f]+)\s*\[\s*(\d+)\s*\]\s*;\s*//\s*\+0x([0-9a-fA-F]+)")
rows=[];seen=set()
for p in glob.glob('pal3/src/**/*.h',recursive=True):
    if '_ns_udts' in p or '_inline_' in p: continue
    cls=None
    for line in open(p,encoding='utf-8',errors='replace'):
        m=re.match(r'\s*(?:class|struct)\s+([A-Za-z_]\w*)',line)
        if m: cls=m.group(1)
        d=D.search(line)
        if d and cls:
            off=int(d.group(4),16); n=int(d.group(3))
            if n<=128 and off>0 and (cls,off,n) not in seen:
                seen.add((cls,off,n)); rows.append((cls,off,n,d.group(1)))
rows.sort(key=lambda x:(-x[2],x[0],x[1]))
for i,x in enumerate(rows[90:120],91): print(i,x)
PY

# 2) 类内访问（identity 3513 行含 ctor/dtor；命中的 `(unit,(code,line))` 计数）
python3 - <<'PY'
import json,re,bisect
rows=json.load(open('asm/pal3/function_identity.json'))['rows']
iv=sorted((int(r['va'],16),int(r['va'],16)+r['size'],r) for r in rows if r.get('size'))
st=[a for a,b,r in iv]
MEM=re.compile(r'\[\s*(?!esp\b)(e?[abcd]x|e?[sd]i|e?[sb]p)\s*(?:\+\s*[a-z]{2,3}\*\d)?\+\s*0x([0-9a-fA-F]+)\s*\]')
LINE=re.compile(r'^\s*([0-9a-fA-F]+):\s*([0-9a-fA-F ]+)\s+(.+)$')
# 30 个 (cls,start,bytes) 从步骤 1 抄入
cands=[('Actor',0x2ad,39),('Actor',0x2d8,45),('PalScriptMgr',0x24c,44),('PalScriptMgr',0x1470,36)]
for ln in open('data/status/_disasm_cache.txt',errors='replace'):
    m=LINE.match(ln)
    if not m: continue
    a=int(m.group(1),16); i=bisect.bisect_right(st,a)-1
    if i<0 or not(iv[i][0]<=a<iv[i][1]): continue
    cls=iv[i][2].get('ann_class')
    for mm in MEM.finditer(m.group(3)):
        off=int(mm.group(2),16)
        for c,s,n in cands:
            if cls==c and s<=off<s+n: print(c,hex(s),hex(a),m.group(3).strip())
PY
```
