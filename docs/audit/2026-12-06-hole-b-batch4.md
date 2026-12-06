# B 类洞第 4 批（91–120 名）：identity 口径三桶判定与落地

## 0. identity 口径与行数

- `asm/pal3/function_identity.json`：**3508 行**（`rows`，含 ctor/dtor；#353 当时 3513 行，差 5 是后续树刷新）。
- 洞表：`pal3/src/**/*.h` 中 `_gap_/_tail_`，`start>0`、`bytes≤128`、排除 `_ns_udts/_inline_`：**1070 条 / 15,150B**（按 `(-bytes,class,offset)` 降序，本轮取 91–120）。
- 访问计数：逐行扫 `data/status/_disasm_cache.txt`，只取 `[reg+disp]`、`reg≠esp`；VA 落在 identity 的 `[va,va+size)` 区间（取覆盖该 VA 的最小 size 行）后，按该函数 `ann_class` 归属；`disp` 落在洞 `[off,off+bytes)` 内即计 1。三桶判据：
  - `real_padding`：0 次类内访问；
  - `type_error`：有类内访问，洞内需按宽度拆成员（本卡落地）；
  - `non_member`：访问基址不是本对象（数组元素/别的对象），不能当成员。

复跑脚本（放在 /tmp 可重跑）：

```bash
python3 - <<'PY'
import json,re,glob,os,collections,bisect
ident=json.load(open('asm/pal3/function_identity.json'))['rows']
iv=sorted((int(r['va'],16),int(r['va'],16)+r['size'],r['ann_class'],r['size'])
          for r in ident if r.get('size') and r.get('ann_class') and r['va'].startswith('0x'))
starts=[x[0] for x in iv]
holes=[]
for p in glob.glob('pal3/src/**/*.h',recursive=True):
    cls=os.path.basename(p)[:-2]
    if cls.startswith('_ns_udts') or cls.startswith('_inline_'): continue
    for line in open(p,encoding='utf-8',errors='replace'):
        m=re.search(r'char\s+(_gap_[0-9a-fA-F]+|_tail_[0-9a-fA-F]+)\[(\d+)\]',line)
        if m:
            off=int(m.group(1).split('_')[-1],16); n=int(m.group(2))
            if off>0 and n<=128: holes.append({'class':cls,'off':off,'bytes':n,'kind':m.group(1).split('_')[1]})
holes.sort(key=lambda h:(-h['bytes'],h['class'],h['off']))
hc=collections.defaultdict(list)
for h in holes: hc[h['class']].append(h)
acc=collections.Counter(); ex=collections.defaultdict(list)
pat=re.compile(r'^  ([0-9a-f]+):\s+([0-9a-f ]+?)\s{2,}(.+)$')
for line in open('data/status/_disasm_cache.txt',encoding='utf-8',errors='replace'):
    m=pat.match(line)
    if not m: continue
    va=int(m.group(1),16); ins=m.group(3)
    mm=re.search(r'\[(e[a-z]{2})\+(0x[0-9a-f]+)\]',ins,re.I)
    if not mm or mm.group(1).lower()=='esp': continue
    off=int(mm.group(2),16)
    i=bisect.bisect_right(starts,va)-1; cand=[]
    while i>=0 and va-iv[i][0]<20000:
        a,b,cls,sz=iv[i]
        if a<=va<b: cand.append((sz,cls))
        i-=1
    if not cand: continue
    cls=min(cand)[1]
    for h in hc.get(cls,()):
        if h['off']<=off<h['off']+h['bytes']:
            k=(cls,h['off']); acc[k]+=1
            if len(ex[k])<3: ex[k].append(f"0x{va:08x} d=+0x{off-h['off']:x}  {ins}")
print('identity rows',len(ident),'holes',len(holes),'sum bytes',sum(h['bytes'] for h in holes))
for i,h in enumerate(holes[90:120],91):
    k=(h['class'],h['off']); print(i,h['class'],hex(h['off']),h['bytes'],h['kind'],acc[k]); [print(' ',e) for e in ex[k]]
PY
```

输出：`identity rows 3508 holes 1070 sum bytes 15150`。

## 1. 91–120 名 30 行三桶表

| # | 类 | 偏移 | 字节 | kind | 类内访问 | 判定 |
|---:|---|---:|---:|---|---:|---|
| 91 | `TextureLib` | `0x51` | 46 | `_gap_` | 0 | real_padding |
| 92 | `Actor` | `0x2d8` | 45 | `_gap_` | 16 | type_error |
| 93 | `CCBTaskGroup` | `0xa18` | 44 | `_gap_` | 0 | real_padding |
| 94 | `PalScript` | `0x738` | 44 | `_gap_` | 0 | real_padding |
| 95 | `PalScriptMgr` | `0x24c` | 44 | `_gap_` | 5 | non_member |
| 96 | `PropUI` | `0x2a4` | 44 | `_gap_` | 0 | real_padding |
| 97 | `ScreenEffectNode` | `0xb0` | 44 | `_tail_` | 16 | type_error |
| 98 | `ScriptSystemData` | `0xc0c` | 44 | `_gap_` | 0 | real_padding |
| 99 | `ScriptSystemData` | `0xe68` | 44 | `_gap_` | 0 | real_padding |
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
| 113 | `CCBTaskSlot208` | `0x94` | 36 | `_gap_` | 0 | real_padding |
| 114 | `Camera` | `0xb8` | 36 | `_gap_` | 0 | real_padding |
| 115 | `GeomNode` | `0xdc` | 36 | `_gap_` | 0 | real_padding |
| 116 | `PalScriptMgr` | `0x94c` | 36 | `_gap_` | 0 | real_padding |
| 117 | `PalScriptMgr` | `0x1470` | 36 | `_gap_` | 1 | non_member |
| 118 | `RoleSystem` | `0x668` | 36 | `_gap_` | 0 | real_padding |
| 119 | `RoleSystem` | `0xfc0` | 36 | `_gap_` | 0 | real_padding |
| 120 | `ScriptSystemData` | `0x654` | 36 | `_gap_` | 0 | real_padding |

说明：`PalScriptMgr 0x24c` 的 5 次命中都在 `+0x28`（`0x420b55/0x42afbc/0x42b467/0x42f680/0x42f6d3`），基址是 `ebp/edi/esi` 指向数组元素/其他对象，不能证明 `0x274` 是 `PalScriptMgr` 成员；`0x1470` 的单次命中是 `[ecx+0x1490]`，同样非本对象，均判 non_member。

## 2. 落地 6 成员（2 个 type_error 洞）

| 类 | 偏移 | 成员 | 类型 | 证据等级 | 证据（≥3 条原文） |
|---|---:|---|---|---|---|
| `Actor` | `0x2e4` | `m_dwMaterialBlinkInterval` | `unsigned int` | B | `0x530ba5 mov [esi+0x2e4],edx`；`0x531789 mov edi,[ebp+0x2e4]`；`0x5317ec mov [ebp+0x2e4],edx` |
| `Actor` | `0x2e8` | `m_dwMaterialBlinkStartTick` | `unsigned int` | B | `0x53179f mov [ebp+0x2e8],eax`；`0x5317c2 mov [ebp+0x2e8],eax`；与 `0x2ec` last tick 成对更新 |
| `Actor` | `0x2ec` | `m_dwMaterialBlinkLastTick` | `unsigned int` | B | `0x5317a5 mov [ebp+0x2ec],eax`；`0x5317b8 mov ecx,[ebp+0x2ec]`；`0x5317cc mov [ebp+0x2ec],eax` |
| `Actor` | `0x2f0` | `m_bMaterialBlinkTimerStarted` | `unsigned char` | B | `0x5317ab mov BYTE [ebp+0x2f0],1`；`0x5317d2 mov BYTE [ebp+0x2f0],0`；`0x531789` 前读取判断 |
| `Actor` | `0x300` | `m_aMaterialBlinkFlags` | `unsigned char[3]` | B | `0x530b09 mov BYTE [esi+0x300],bl`；`0x530b9f mov BYTE [esi+0x301],bl`；`0x530c59 mov BYTE [esi+0x302],al` |
| `ScreenEffectNode` | `0xb0` | `m_afEffectParams` | `float[11]` | B | `0x4b7dd3 mov [esi+0xb0],ecx`；`0x4b7dd9 mov [esi+0xb4],edx`；`0x4b7e14 mov [esi+0xd8],edx`（0xB0..0xD8 连续 11 dword，常量 2.0/1.0/40.0/-0.1） |

生成头核验：`Actor.h:155-160` 出现 `m_dwMaterialBlinkInterval/+0x2E4`、`m_dwMaterialBlinkStartTick/+0x2E8`、`m_dwMaterialBlinkLastTick/+0x2EC`、`m_bMaterialBlinkTimerStarted/+0x2F0`、`m_aMaterialBlinkFlags[3]/+0x300`；`ScreenEffectNode.h:21 float m_afEffectParams[11]; // +0xB0`。

## 3. binary_size

- `Actor.json binary_size=820`、`ScreenEffectNode.json binary_size=220`，前后未变；`git diff` 中无 `"binary_size"` 行。
- diff：`Actor.json +36/−1`、`ScreenEffectNode.json +8/−1`（只新增成员条目）。

## 4. 两态读数

| 状态 | check | census |
|---|---|---|
| 落地前（06:27:50） | `0 new errors + 17 frozen(advisory), 44 warnings — PASS` | 229/195/34，sum **114** |
| 落地后（06:52:21） | `0 new errors + 17 frozen(advisory), 44 warnings — PASS` | 229/195/34，sum **114** |

- `ok→fail`：0；`sum` 不增（114→114）；`ok` 不降（195→195）。
- 流程：`run_apply_export_idalib.py` RC=0 → `codegen all --skip-probe`（229 cpp，rc1 仅链尾旧基线闸）→ `probe_compile.py all`（RC=0，census 06:52:21）。

## 5. 边界

- 只改两个 structs JSON 的 `known_members`；未改 type/offset 已有成员、未改 pipeline/tests/检查器。
- 28/30 洞本轮零类内访问，按 real_padding 记录；2 个 non_member 不落名。
- `m_afEffectParams` 的“effect”是对象用途级命名，具体 11 个 float 的分量语义未证，按 B 级记。
