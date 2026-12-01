# UIProgressBar `0x00439110.product_of` 非法地址修正（#257）

## 1. 问题

`data/annotations/structs/UIProgressBar.json` 的 `methods["0x00439110"].product_of` 原值 **`0x004439130`**（9 位十六进制）。IDA 地址固定 `0x`+8 位，9 位不是合法 VA，任何按 VA 查表的消费方都会解析失败或落到错误地址。

## 2. 真值（A 级）

`data/status/_disasm_cache.txt:76026`

```
  439110:	56                   	push   esi
  439111:	8b f1                	mov    esi,ecx
  439113:	e8 18 00 00 00       	call   0x439130
  439118:	f6 44 24 08 01       	test   BYTE PTR [esp+0x8],0x1
  43911d:	74 09                	je     0x439128
  43911f:	56                   	push   esi
  439120:	e8 eb 8b 10 00       	call   0x541d10
```

`rel32 = 0x18` ⇒ 目标 = `0x439118 + 0x18 = 0x439130`；`test [esp+8],1` + `call 0x541d10`（operator delete）是 `??_G`（scalar deleting dtor）的标准收尾，所以 `0x439110` 是 `UIProgressBar` 的 `??_G`，`product_of` 指向其完整形 `??1`。

`data/status/_disasm_cache.txt:76037`（`0x439130` 入口）

```
  439130:	6a ff                	push   0xffffffff
  439132:	68 ce fa 55 00       	push   0x55face
  439137:	64 a1 00 00 00 00    	mov    eax,fs:0x0
  43913d:	50                   	push   eax
  43913e:	64 89 25 00 00 00 00 	mov    DWORD PTR fs:0x0,esp
```

`push 0xffffffff` + SEH 状态字是 MSVC6 `??1`（complete dtor）入口形态，与 `??_G` 的 `product_of` 指向“完整形”的语义一致。

**为什么不是别的地址**：`call` 的 rel32 只有一处、就在 `0x439113`，目标唯一 `0x439130`；`0x004439130` 的首位多打了一个 `4`（原值把 `0x00439130` 写成 `0x004439130`），不存在第二个候选。

## 3. 改动

```
data/annotations/structs/UIProgressBar.json
  methods["0x00439110"].product_of: "0x004439130" → "0x00439130"
```

`git diff --numstat data/annotations/structs/UIProgressBar.json` = **`1	1`**（1 文件 1 行）。

## 4. 全库扫描

```
python3 - <<'PY'
import json,glob,re
bad=[]
for p in glob.glob('data/annotations/structs/*.json'):
    d=json.load(open(p,encoding='utf-8'))
    for va,m in (d.get('methods') or {}).items():
        po=m.get('product_of')
        if po is not None and not re.fullmatch(r'0x[0-9A-Fa-f]{8}',str(po)):
            bad.append((p,va,po))
print('bad',len(bad),bad[:3])
PY
→ bad 0 []
```

全库 `product_of` 现全部匹配 `0x[0-9A-Fa-f]{8}`。

## 5. 门禁（同一棵树）

- `python3 pipeline/gen/codegen.py all` → **RC=0**；`find pal3/src -name '*.cpp' | wc -l` = **229**（#253 已解释 cpp 文件数 ≠ 单元数）。
- `python3 pipeline/check_annotations.py` →
  ```
  0 new errors + 22 frozen(advisory), 113 warnings — PASS
  ```

## 6. 复跑

```bash
cd /home/peng/workspace/PAL3Decomp
git diff --numstat data/annotations/structs/UIProgressBar.json   # 1	1
python3 pipeline/gen/codegen.py all                              # rc=0
python3 pipeline/check_annotations.py                            # PASS 末两行
```
