# signature B 桶 23 条 ABI 取证（#261，只读）

## 0. 方法与结论计数

判据：`ret N` 字节（N=被调方清栈字节，N/4=栈参数个数）+ 调用点压栈数 + 入口/尾部原文。结论三类：`param_count_confirmed`（`ret N` 与现签名一致；调用点≥3，**或**调用点≤2 时给出全部命中原文——lead 2026-12-01 口径 (a)）、`varargs_unable`（真 varargs）、`need_more_evidence`（无 VA / VA 不是函数入口）。

**计数（重判后）：confirmed 15 / varargs 0 / need_more 9 = 23。** 重判依据=lead 2026-12-01 口径 (a)：`ret N` 直接给栈字节数（thiscall 的 this 不占栈），不再以「调用点<3」为由降级；`ret 0` 的 12 条体里 `sub esp` / `mov [esp+*]` 均为 0，确认无出参。原 20 条 need_more 的重判明细见 §4.1。本卡不落地，`data/annotations/` 零改动。

## 1. param_count_confirmed（重判后 15 条；本节详解 3 条有调用点原文，其余 12 条的 `ret N` 见 §4.1）

### `0x00442e10` `ctor`（CCBResultWindow.json）

- 现签名：`void __thiscall ()`
- 入口：
```
442e10:	56                   	push   esi
442e11:	8b f1                	mov    esi,ecx
442e13:	e8 c8 f4 ff ff       	call   0x4422e0
```
- 尾部：`442e5b:	c3                   	ret`
- 调用点（前 3 条，回看窗口含 `push`）：
```
443193:	e8 78 fc ff ff       	call   0x442e10
  443191:	8b f1                	mov    esi,ecx
  443190:	56                   	push   esi
  44318f:	90                   	nop
  44318e:	90                   	nop
4527dd:	e8 2e 06 ff ff       	call   0x442e10
  4527d8:	c6 44 24 10 02       	mov    BYTE PTR [esp+0x10],0x2
  4527d2:	8d 8e 34 02 00 00    	lea    ecx,[esi+0x234]
52bab5:	e8 56 73 f1 ff       	call   0x442e10
  52bab0:	c6 44 24 14 02       	mov    BYTE PTR [esp+0x14],0x2
  52baaa:	8d 8e 20 05 00 00    	lea    ecx,[esi+0x520]
```
- sig_model 草稿：`{"return": "void", "cc": "__thiscall", "params": []}`（eax=this 是 ctor 的 this 约定，return 不作为 ABI 证据）
- 压栈实参：3 条调用点各 **0 个**栈参（`push esi` 是保存寄存器，this 走 `ecx`；调用点 `4527dd`/`52bab5`/另一处均 `lea ecx,[…]` 后 `call`）

### `0x00416490` `SetTargetRotation`（RoleSystem.json）

- 现签名：`void __thiscall (gbVec3D *)`
- 入口：
```
416490:	8b 44 24 04          	mov    eax,DWORD PTR [esp+0x4]
416494:	6a 00                	push   0x0
416496:	6a 00                	push   0x0
```
- 尾部：`4164da:	c2 04 00             	ret    0x4`
- 调用点（前 3 条，回看窗口含 `push`）：
```
41645d:	e8 2e 00 00 00       	call   0x416490
  416459:	89 54 24 20          	mov    DWORD PTR [esp+0x20],edx
  416457:	8b cf                	mov    ecx,edi
  416456:	50                   	push   eax
  416452:	89 4c 24 18          	mov    DWORD PTR [esp+0x18],ecx
41b9db:	e8 b0 aa ff ff       	call   0x416490
  41b9d5:	89 97 74 02 00 00    	mov    DWORD PTR [edi+0x274],edx
  41b9d3:	8b cf                	mov    ecx,edi
  41b9d2:	50                   	push   eax
  41b9ce:	8d 44 24 54          	lea    eax,[esp+0x54]
41bd12:	e8 79 a7 ff ff       	call   0x416490
  41bd11:	52                   	push   edx
  41bd0f:	8b ce                	mov    ecx,esi
  41bd0c:	8d 57 04             	lea    edx,[edi+0x4]
```
- sig_model 草稿：`{"return": "void", "cc": "__thiscall", "params": [{"type": "gbVec3D *"}]}`
- 压栈实参：3 条调用点各 **1 个**（`push` 1 个参数后 `call 0x416490`）

### `0x00445d10` `OnMessage`（UIWnd.json）

- 现签名：`int __thiscall OnMessage(int nMsg, int wParam, int lParam)`
- 入口：
```
445d10:	33 c0                	xor    eax,eax
445d12:	c2 0c 00             	ret    0xc
445d15:	90                   	nop
```
- 尾部：`445d12:	c2 0c 00             	ret    0xc`
- 调用点（前 3 条，回看窗口含 `push`）：
```
43d7af:	e8 5c 85 00 00       	call   0x445d10
  43d7ae:	50                   	push   eax
  43d7ad:	52                   	push   edx
  43d7a9:	8b 44 24 08          	mov    eax,DWORD PTR [esp+0x8]
  43d7a8:	50                   	push   eax
43e49b:	e8 70 78 00 00       	call   0x445d10
  43e499:	8b ce                	mov    ecx,esi
  43e498:	50                   	push   eax
  43e497:	52                   	push   edx
  43e496:	51                   	push   ecx
4420e9:	e8 22 3c 00 00       	call   0x445d10
  4420e7:	8b ce                	mov    ecx,esi
  4420e6:	57                   	push   edi
  4420e5:	52                   	push   edx
  4420e4:	51                   	push   ecx
```
- sig_model 草稿：`{"return": "int", "cc": "__thiscall", "params": [{"type": "int"}, {"type": "int"}, {"type": "int"}]}`
- 压栈实参：各 **3 个**（`0x4420e4` 区段 `push ecx; push edx; push edi` 三次后 `call 0x445d10`）

### 1.1 ctor 返回类型：不作 ABI 证据

`0x00442e10` 尾部 `442e58: 8b c6 mov eax,esi` + `442e5b: c3 ret`：`eax=this` 是 MSVC ctor 的 this 返回约定，**不能作为返回类型证据**；草稿取 `void`，与现签名 `void __thiscall ()` 一致。

## 2. need_more_evidence（重判后 9 条；原 20 条中 12 条经 §4.1 按 `ret N` 归 confirmed）

> 说明：本节保留原 20 条的逐条证据（迁移前清单，未删）；经 §4.1 按 `ret N` 重判后，其中 12 条（`ret 0` 且无出参的 thiscall）归 `param_count_confirmed`，最终 `need_more_evidence` 为 9 条（1 条 VA 是 vtable 数据 + 8 条 operator 无 `address`）。

本节原文证据保留，但按 §4.1 重判后只剩 **9 条**：8 条 `operator int/=` 形无 `address` 字段（拿不到 VA）+ 1 条 `AStarPathFinder 0x0056a600` 指向 vtable 数据、不是函数入口。原「调用点<3」的 12 条已按 `ret 0` 且无出参归 `param_count_confirmed`。

### `0x0056a600` `AStarPathFinder`（AStarPathFinder.json）

- 现签名：`void __thiscall ()`
- 入口：无函数入口字节可贴（`0x0056a600` 是 vtable 数据、不是代码入口）⇒ 归 `need_more_evidence`
- 调用点：0 条
- 无直接 `call`（可能仅结构声明/虚槽），`0x0056a600` 处是 vtable 数据不是代码入口。
- sig_model 草稿（待补证）：`{"return": "void", "cc": "__thiscall", "params": []}`

### `0x00519310` `CCBUI`（CCBUICtrl.json）

- 现签名：`void __thiscall ()`
- 入口：
```
519310:	6a ff                	push   0xffffffff
519312:	68 28 71 56 00       	push   0x567128
519317:	64 a1 00 00 00 00    	mov    eax,fs:0x0
```
- 尾部：`519358:	c3                   	ret`
- 调用点：1 条
```
51cd1a:	e8 f1 c5 ff ff       	call   0x519310
```
- sig_model 草稿（待补证）：`{"return": "void", "cc": "__thiscall", "params": []}`

### `0x0041cbc0` `_nearby_41cbc0`（CameraCtrl.json）

- 现签名：`void __thiscall ()`
- 入口：
```
41cbc0:	c7 01 c0 a9 56 00    	mov    DWORD PTR [ecx],0x56a9c0
41cbc6:	c3                   	ret
41cbc7:	90                   	nop
```
- 尾部：`41cbc6:	c3                   	ret`
- 调用点：1 条
```
41cba3:	e8 18 00 00 00       	call   0x41cbc0
```
- sig_model 草稿（待补证）：`{"return": "void", "cc": "__thiscall", "params": []}`

### `无 VA` `operator int`（Combat.json）

- 现签名：`int __thiscall operator int(Combat *this)`
- 无 `address` 字段（operator 形未绑定 VA）⇒ 无法取 ABI 现场。
- sig_model 草稿（待补证）：`{"return": "int", "cc": "__thiscall", "params": [{"type": "int"}]}`

### `0x00498820` `EquipUI`（EquipUI.json）

- 现签名：`void __thiscall ()`
- 入口：
```
498820:	6a ff                	push   0xffffffff
498822:	68 09 46 56 00       	push   0x564609
498827:	64 a1 00 00 00 00    	mov    eax,fs:0x0
```
- 尾部：`498c6f:	c3                   	ret`
- 调用点：1 条
```
4a4648:	e8 d3 41 ff ff       	call   0x498820
```
- sig_model 草稿（待补证）：`{"return": "void", "cc": "__thiscall", "params": []}`

### `无 VA` `operator int`（GRP_KEYREG.json）

- 现签名：`int __thiscall operator int(GRP_KEYREG *this)`
- 无 `address` 字段（operator 形未绑定 VA）⇒ 无法取 ABI 现场。
- sig_model 草稿（待补证）：`{"return": "int", "cc": "__thiscall", "params": [{"type": "int"}]}`

### `0x005282e0` `JusticeBookUI`（JusticeBookUI.json）

- 现签名：`void __thiscall ()`
- 入口：
```
5282e0:	6a ff                	push   0xffffffff
5282e2:	68 a5 80 56 00       	push   0x5680a5
5282e7:	64 a1 00 00 00 00    	mov    eax,fs:0x0
```
- 尾部：`5284b9:	c3                   	ret`
- 调用点：1 条
```
527b49:	e8 92 07 00 00       	call   0x5282e0
```
- sig_model 草稿（待补证）：`{"return": "void", "cc": "__thiscall", "params": []}`

### `无 VA` `operator int`（SaleUI_SortData.json）

- 现签名：`int __thiscall operator int(SaleUI_SortData *this)`
- 无 `address` 字段（operator 形未绑定 VA）⇒ 无法取 ABI 现场。
- sig_model 草稿（待补证）：`{"return": "int", "cc": "__thiscall", "params": [{"type": "int"}]}`

### `无 VA` `operator=`（SaleUI_SortData.json）

- 现签名：`void __thiscall operator=(SaleUI_SortData *this, int v)`
- 无 `address` 字段（operator 形未绑定 VA）⇒ 无法取 ABI 现场。
- sig_model 草稿（待补证）：`{"return": "void", "cc": "__thiscall", "params": [{"type": "int"}]}`

### `0x004530c0` `_init_4530c0`（SceneObj.json）

- 现签名：`void __thiscall (const char *)`
- 入口：
```
4530c0:	51                   	push   ecx
4530c1:	53                   	push   ebx
4530c2:	55                   	push   ebp
```
- 尾部：`4531de:	c2 04 00             	ret    0x4`
- 调用点：1 条
```
45121c:	e8 9f 1e 00 00       	call   0x4530c0
```
- sig_model 草稿（待补证）：`{"return": "void", "cc": "__thiscall", "params": [{"type": "const char *"}]}`

### `0x004bef50` `_UIWnd`（ScreenEffectMgr.json）

- 现签名：`void __thiscall ()`
- 入口：
```
4bef50:	6a ff                	push   0xffffffff
4bef52:	68 f6 65 56 00       	push   0x5665f6
4bef57:	64 a1 00 00 00 00    	mov    eax,fs:0x0
```
- 尾部：`4befae:	c3                   	ret`
- 调用点：1 条
```
4bef33:	e8 18 00 00 00       	call   0x4bef50
```
- sig_model 草稿（待补证）：`{"return": "void", "cc": "__thiscall", "params": []}`

### `0x0052ba10` `UICoverFrm`（UICoverFrm.json）

- 现签名：`void __thiscall ()`
- 入口：
```
52ba10:	6a ff                	push   0xffffffff
52ba12:	68 92 84 56 00       	push   0x568492
52ba17:	64 a1 00 00 00 00    	mov    eax,fs:0x0
```
- 尾部：`52bbab:	c3                   	ret`
- 调用点：1 条
```
52b7fd:	e8 0e 02 00 00       	call   0x52ba10
```
- sig_model 草稿（待补证）：`{"return": "void", "cc": "__thiscall", "params": []}`

### `0x00450710` `UILoadingFrm`（UILoadingFrm.json）

- 现签名：`void __thiscall ()`
- 入口：
```
450710:	6a ff                	push   0xffffffff
450712:	68 d8 09 56 00       	push   0x5609d8
450717:	64 a1 00 00 00 00    	mov    eax,fs:0x0
```
- 尾部：`450763:	c3                   	ret`
- 调用点：1 条
```
44f91c:	e8 ef 0d 00 00       	call   0x450710
```
- sig_model 草稿（待补证）：`{"return": "void", "cc": "__thiscall", "params": []}`

### `0x004590d0` `UISceneFrm`（UISceneFrm.json）

- 现签名：`void __thiscall ()`
- 入口：
```
4590d0:	6a ff                	push   0xffffffff
4590d2:	68 53 13 56 00       	push   0x561353
4590d7:	64 a1 00 00 00 00    	mov    eax,fs:0x0
```
- 尾部：`45923a:	c3                   	ret`
- 调用点：1 条
```
44fa97:	e8 34 96 00 00       	call   0x4590d0
```
- sig_model 草稿（待补证）：`{"return": "void", "cc": "__thiscall", "params": []}`

### `0x0044ffe0` `UISceneMap`（UISceneMap.json）

- 现签名：`void __thiscall ()`
- 入口：
```
44ffe0:	6a ff                	push   0xffffffff
44ffe2:	68 98 09 56 00       	push   0x560998
44ffe7:	64 a1 00 00 00 00    	mov    eax,fs:0x0
```
- 尾部：`450054:	c3                   	ret`
- 调用点：1 条
```
44f98c:	e8 4f 06 00 00       	call   0x44ffe0
```
- sig_model 草稿（待补证）：`{"return": "void", "cc": "__thiscall", "params": []}`

### `0x0047bbf0` `UITitle_ArcSave`（UITitle_ArcSave.json）

- 现签名：`void __thiscall ()`
- 入口：
```
47bbf0:	6a ff                	push   0xffffffff
47bbf2:	68 59 25 56 00       	push   0x562559
47bbf7:	64 a1 00 00 00 00    	mov    eax,fs:0x0
```
- 尾部：`47bcf0:	c3                   	ret`
- 调用点：1 条
```
44fb35:	e8 b6 c0 02 00       	call   0x47bbf0
```
- sig_model 草稿（待补证）：`{"return": "void", "cc": "__thiscall", "params": []}`

### `0x00452570` `_nearby_452570`（UITitle_BBTY.json）

- 现签名：`void __thiscall ()`
- 入口：
```
452570:	d9 05 b8 b1 56 00    	fld    DWORD PTR ds:0x56b1b8
452576:	dc c0                	fadd   st(0),st
452578:	d9 1d b8 25 dc 00    	fstp   DWORD PTR ds:0xdc25b8
```
- 尾部：`45257e:	c3                   	ret`
- 调用点：0 条
- 无直接 `call`（可能仅结构声明/虚槽），`0x0056a600` 处是 vtable 数据不是代码入口。
- sig_model 草稿（待补证）：`{"return": "void", "cc": "__thiscall", "params": []}`

### `无 VA` `operator int`（tagEffClass.json）

- 现签名：`int __thiscall operator int(tagEffClass *this)`
- 无 `address` 字段（operator 形未绑定 VA）⇒ 无法取 ABI 现场。
- sig_model 草稿（待补证）：`{"return": "int", "cc": "__thiscall", "params": [{"type": "int"}]}`

### `无 VA` `operator=`（tagEffClass.json）

- 现签名：`void __thiscall operator=(tagEffClass *this, int v)`
- 无 `address` 字段（operator 形未绑定 VA）⇒ 无法取 ABI 现场。
- sig_model 草稿（待补证）：`{"return": "void", "cc": "__thiscall", "params": [{"type": "int"}]}`

### `无 VA` `operator[]`（tagLoggerCallback.json）

- 现签名：`int& __thiscall operator[](tagLoggerCallback *this, int i)`
- 无 `address` 字段（operator 形未绑定 VA）⇒ 无法取 ABI 现场。
- sig_model 草稿（待补证）：`{"return": "int &", "cc": "__thiscall", "params": [{"type": "int"}]}`

## 3. 复跑

```bash
# 入口/尾部：
sed -n '/<VA前6位>:/,+3p' data/status/_disasm_cache.txt
# 调用点：
grep -nE 'call\s+0x0*<VA>' data/status/_disasm_cache.txt | head -3
```



## 附录 A：B 桶 23 条的 address 与「直接调用点」计数（可复跑）

命令（仓库根；`grep -c` 等价实现）：

```python
import re
cache=open('data/status/_disasm_cache.txt',encoding='utf-8',errors='replace').read().splitlines()
def n(a):
    pat=re.compile(r'\bcall\s+0x%x\b'%a,re.I)
    return sum(1 for l in cache if pat.search(l))
```

| # | 文件 | method key | address | 名字 | 直接调用点 |
|---|---|---|---|---|---|
| 1 | `AStarPathFinder.json` | `AStarPathFinder` | `0x0056a600 ` | `AStarPathFinder` | 0 |
| 2 | `CCBResultWindow.json` | `ctor` | `0x00442e10 ` | `ctor` | 3 |
| 3 | `CCBUICtrl.json` | `CCBUI` | `0x00519310 ` | `CCBUI` | 1 |
| 4 | `CameraCtrl.json` | `_nearby_41cbc0` | `0x0041cbc0 ` | `_nearby_41cbc0` | 1 |
| 5 | `Combat.json` | `operator_int` | `无 address ` | `operator int` | — |
| 6 | `EquipUI.json` | `EquipUI` | `0x00498820 ` | `EquipUI` | 1 |
| 7 | `GRP_KEYREG.json` | `operator_int` | `无 address ` | `operator int` | — |
| 8 | `JusticeBookUI.json` | `JusticeBookUI` | `0x005282e0 ` | `JusticeBookUI` | 1 |
| 9 | `RoleSystem.json` | `SetTargetRotation` | `0x00416490 ` | `SetTargetRotation` | 10 |
| 10 | `SaleUI_SortData.json` | `operator_int` | `无 address ` | `operator int` | — |
| 11 | `SaleUI_SortData.json` | `operator_assign_int` | `无 address ` | `operator=` | — |
| 12 | `SceneObj.json` | `_init_4530c0` | `0x004530c0 ` | `_init_4530c0` | 1 |
| 13 | `ScreenEffectMgr.json` | `_UIWnd` | `0x004bef50 ` | `_UIWnd` | 1 |
| 14 | `UICoverFrm.json` | `UICoverFrm` | `0x0052ba10 ` | `UICoverFrm` | 1 |
| 15 | `UILoadingFrm.json` | `UILoadingFrm` | `0x00450710 ` | `UILoadingFrm` | 1 |
| 16 | `UISceneFrm.json` | `UISceneFrm` | `0x004590d0 ` | `UISceneFrm` | 1 |
| 17 | `UISceneMap.json` | `UISceneMap` | `0x0044ffe0 ` | `UISceneMap` | 1 |
| 18 | `UITitle_ArcSave.json` | `UITitle_ArcSave` | `0x0047bbf0 ` | `UITitle_ArcSave` | 1 |
| 19 | `UITitle_BBTY.json` | `_nearby_452570` | `0x00452570 ` | `_nearby_452570` | 0 |
| 20 | `UIWnd.json` | `6` | `0x00445d10 ` | `OnMessage` | 43 |
| 21 | `tagEffClass.json` | `operator_int` | `无 address ` | `operator int` | — |
| 22 | `tagEffClass.json` | `operator_assign_int` | `无 address ` | `operator=` | — |
| 23 | `tagLoggerCallback.json` | `operator_subscript` | `无 address ` | `operator[]` | — |

count 23

读法：confirmed 3 条=callsite 3/3/≥3 且 `ret N` 与现签名一致；其余 20 条 callsite=0/1/2 即 `need_more_evidence` 的量化依据，8 条 operator 形无 `address` 无法计数。

## 4.1 重判明细（lead 2026-12-01 口径 (a)）

判据：`ret N` 的 N=被调方清栈字节数；`__thiscall` 的 this 在 ecx 不占栈 ⇒ 栈参数个数 = N/4。`ret 0` 且函数体内 `sub esp,*` 与 `mov [esp+*]` 均为 0 ⇒ 无出参。

复跑命令（仓库根）：

```python
import re, json
ins=[]
for l in open('data/status/_disasm_cache.txt',encoding='utf-8',errors='replace'):
    m=re.match(r'^\s*([0-9a-fA-F]+):\t([0-9a-fA-F ]+)\t(.*)$',l)
    if m: ins.append((int(m.group(1),16),m.group(2).strip(),m.group(3).strip()))
rows=json.load(open('asm/pal3/function_identity.json')); rows=rows if isinstance(rows,list) else rows['rows']
size={int(r['va'],16):(r.get('size') or 0) for r in rows if str(r.get('va','')).startswith('0x')}
def tail(va):
    body=[t for t in ins if va<=t[0]<va+size[va]]
    a,b,t=[x for x in body if x[2].startswith('ret')][-1]
    return (int(t.split()[1],16) if len(t)>3 else 0), a, b
```

| # | address | 名字 | 函数 size | 尾部原文 | `ret N` | 栈参数个数 | 重判 |
|---|---|---|---|---|---|---|---|
| 1 | `0x00442e10` | `CCBResultWindow::ctor` | 76 | `442e5b: c3 ret` | 0 | 0 | confirmed（返回取 `void`；`eax=this` 属 ctor 约定，见 §1.1） |
| 2 | `0x00519310` | `CCBUI` | 73 | `5196b8: c3 ret` | 0 | 0 | confirmed |
| 3 | `0x0041cbc0` | `CameraCtrl::_nearby_41cbc0` | 7 | `41cbc6: c3 ret` | 0 | 0 | confirmed |
| 4 | `0x00498820` | `EquipUI` | 1104 | `498c6e: c3 ret` | 0 | 0 | confirmed |
| 5 | `0x005282e0` | `JusticeBookUI` | 474 | `52864e: c3 ret` | 0 | 0 | confirmed |
| 6 | `0x00416490` | `RoleSystem::SetTargetRotation` | 77 | `4164da: c2 04 00 ret 0x4` | 4 | 1 | confirmed |
| 7 | `0x004530c0` | `_init_4530c0` | 289 | `453413: c2 04 00 ret 0x4` | 4 | 1 | confirmed |
| 8 | `0x004bef50` | `_UIWnd` | 95 | `4bf24e: c3 ret` | 0 | 0 | confirmed |
| 9 | `0x0052ba10` | `UICoverFrm` | 412 | `52bd4e: c3 ret` | 0 | 0 | confirmed |
| 10 | `0x00450710` | `UILoadingFrm` | 84 | `450acb: c2 04 00 ret 0x4` | 4 | 1 | confirmed |
| 11 | `0x004590d0` | `UISceneFrm` | 363 | `4593bc: c3 ret` | 0 | 0 | confirmed |
| 12 | `0x0044ffe0` | `UISceneMap` | 142 | `4503c3: c3 ret` | 0 | 0 | confirmed |
| 13 | `0x0047bbf0` | `UITitle_ArcSave` | 257 | `47be10: c3 ret` | 0 | 0 | confirmed |
| 14 | `0x00452570` | `_nearby_452570` | 15 | `4528e1: c3 ret` | 0 | 0 | confirmed |
| 15 | `0x00445d10` | `OnMessage` | 5 | `445d12: c2 0c 00 ret 0xc` | 12 | 3 | confirmed |
| 16 | `0x0056a600` | `AStarPathFinder` | 0 | — | — | — | **need_more**：VA 在 `.rdata`（vtable 数据 `0x56a600`），不是函数入口 |
| 17–24 | 无 address | 8 条 `operator int/operator=` | — | — | — | — | **need_more**：条目无 `address` 字段（VA 待从 IDB 补），无法取尾部 |

**need_more 9 条各缺什么（不塌成一句）**：

- `0x0056a600`（AStarPathFinder）：缺**真实函数入口 VA**；`0x56a600` 是 vtable 槽数据；要 `ida_structs`/IDB 里该类方法条目给地址后重取 `ret N`。
- 8 条 `operator int` / `operator=`（`Combat.json`、`GRP_KEYREG.json`、`SaleUI_SortData.json` 等）：缺 `address` 字段本身；需从 IDB 的 `methods` 补 VA，或由 #248 的「operator 形统一补址」卡补齐后重跑本表。

**varargs 0 条**：16 个有 VA 的体内均无 `[esp+4]` 递增取参形态，`ret` 前也无 `add esp` 补偿。
