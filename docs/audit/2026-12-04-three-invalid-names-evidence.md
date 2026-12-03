# 三条非法名取证：二进制真值、应发形态与责任方（#392）

只读取证。三条都不是“名字起得不好”，而是把 **adjustor thunk / 已归属的 dtor** 当成了普通成员函数或构造函数：
- `_ArraySlots`：0x44AB40 是 `UICaption` 第二基子对象的析构 adjustor thunk（8B），不是 `PalScriptWaitObj` 方法；
- `_ParticleEffect_0`：0x4BD850/0x4BD870 是 `RenderTargetNode` 的 deleting/complete 析构器，被 `ParticleEffect` 抢注；
- `gbLightObj` 两参 ctor：0x42C8D0 是 `gbLightObj` 的析构 adjustor thunk（8B），目标 0x423860 是 **deleting dtor**，不是 ctor。

## 1. `_ArraySlots`（PalScriptWaitObj.cpp:14）

### 1.1 错误原文与生成码
```
pal3/src/Misc/PalScriptWaitObj.cpp:14: C2039: '_ArraySlots' : is not a member of 'PalScriptWaitObj'
pal3/src/Misc/PalScriptWaitObj.cpp:16: C2673: '_ArraySlots' : global functions do not have 'this' pointers
```
```cpp
// pal3/src/Misc/PalScriptWaitObj.cpp:13-17
// 0x0044ab40
CCBAIWindow *PalScriptWaitObj::_ArraySlots(int a2)
{
  return (CCBAIWindow *)sub_44A7D0((char *)&this[-1] + 28, a2);
}
```

### 1.2 二进制
```
44ab40: 83 e9 44        sub  ecx,0x44
44ab43: e9 88 fc ff ff  jmp  0x44a7d0
44ab48: cc              int3
```
8 字节，无 ret、无局部变量；**未读到本函数出口**，出口在目标函数。
目标 0x44A7D0（30B，读到 `ret 4`）：
```
44a7d0: 56              push esi
44a7d1: 8b f1           mov  esi,ecx
44a7d3: e8 18 00 00 00  call 0x44a7f0        ; complete dtor
44a7d8: f6 44 24 08 01  test BYTE PTR [esp+0x8],1
44a7dd: 74 09           je   0x44a7e8
44a7df: 56              push esi
44a7e0: e8 2b 75 0f 00  call 0x541d10        ; operator delete
44a7e5: 83 c4 04        add  esp,0x4
44a7e8: 8b c6           mov  eax,esi
44a7ea: 5e              pop  esi
44a7eb: c2 04 00        ret  0x4
```
0x44A7F0 写双 vptr 并转基类 dtor：
```
44a7f9: c7 01 b0 af 56 00  mov [ecx],0x56afb0
44a801: c7 02 a4 af 56 00  mov [edx],0x56afa4   ; edx = ecx+0x44
44a80d: e9 2e b3 ff ff     jmp 0x445b40
```
⇒ 0x44A7D0 = **UICaption 的 scalar deleting dtor**；0x44AB40 = 该 dtor 在 `PalScriptWaitObj` 第二基子对象（+0x44）上的 adjustor thunk。

### 1.3 注解现状 vs 真值
- `data/annotations/structs/ArraySlots.json` `methods["0x0044ab40"] = {"name":"~ArraySlots","flags":["dtor","deleting"]}` —— 把同一个 thunk 抢注成 ArraySlots 的删除析构器，**错归属**。
- `data/annotations/structs/PalScriptWaitObj.json` `vtables[0x56afa4].slots[0] = {"addr":"0x0044ab40","name":"~UICaption","flags":["dtor"]}` —— vtable 侧归属正确。
- `asm/pal3/function_identity.json`：0x44AB40 `ann_class=ArraySlots, kind=deleting_dtor, mangled=??_GArraySlots@@UAEPAXI@Z` —— 同一处被错标为 ArraySlots。
- 真值：类 = **UICaption**（主表 0x56AFB0），thunk 只出现在 PSWO 型第二基表 0x56AFA4；`PalScriptWaitObj` 不是它的类，`ArraySlots` 也不是。
- 归类：**注解错类型/错归属**（ArraySlots 条目）叠加 **生成器错发**（decomp 名 `PalScriptWaitObj::_ArraySlots` 被原样发射为成员定义，覆盖了 vtable 里的 `~UICaption`）。

### 1.4 应发形态与责任方
源码里**不应存在** `PalScriptWaitObj::_ArraySlots`；只应存在 UICaption 的虚析构声明：
```cpp
class UICaption {
public:
    virtual ~UICaption();   // 0x44A7F0 complete; 0x44A7D0 deleting
    // 0x44AB40: compiler-generated adjustor thunk for this-0x44 (secondary base)
};
// PalScriptWaitObj / ArraySlots 均不声明 _ArraySlots，也不声明 0x44AB40 的成员体
```
责任方：**生成器**（主因：发射依据取 decomp 名 `_ArraySlots`，未遵循注解 vtable 的 `~UICaption`/thunk 身份）+ **注解**（ArraySlots 0x44AB40 条目应删/改 product_of UICaption dtor）。修法：把 0x44AB40 标为 compiler_product/declaration_only 并让发射跳过 adjustor thunk；ArraySlots 侧删除该条目。

## 2. `_ParticleEffect_0`（RenderTargetNode.cpp:17）

### 2.1 错误原文与生成码
```
pal3/src/Misc/RenderTargetNode.cpp:17: C2039: '_ParticleEffect_0' : is not a member of 'RenderTargetNode'
pal3/src/Misc/RenderTargetNode.cpp:21: C2352: 'ParticleEffect::GetManagedTexture' : illegal call of non-static member function
pal3/src/Misc/RenderTargetNode.cpp:23: C2673: '_ParticleEffect_0' : global functions do not have 'this' pointers
```
```cpp
// pal3/src/Misc/RenderTargetNode.cpp:16-24
// 0x004bd850
int RenderTargetNode::_ParticleEffect_0(int a2)
{
  int v4;
  /* [MISATTRIBUTED] ... */ ParticleEffect::GetManagedTexture(v4);
  if ( (a2 & 1) != 0 )
    operator delete(this);
  return (int)this;
}
```

### 2.2 二进制
```
4bd850: 56              push esi
4bd851: 8b f1           mov  esi,ecx
4bd853: e8 18 00 00 00  call 0x4bd870
4bd858: f6 44 24 08 01  test BYTE PTR [esp+0x8],1
4bd85d: 74 09           je   0x4bd868
4bd85f: 56              push esi
4bd860: e8 ab 44 08 00  call 0x541d10        ; operator delete
4bd865: 83 c4 04        add  esp,0x4
4bd868: 8b c6           mov  eax,esi
4bd86a: 5e              pop  esi
4bd86b: c2 04 00        ret  0x4              ; 读到出口
```
complete dtor 0x4BD870：
```
4bd870: c7 01 b0 f4 56 00  mov [ecx],0x56f4b0
4bd876: e9 35 97 ff ff     jmp 0x4b6fb0
```
0x4B6FB0 是基类 dtor（写 0x56F37C），读到 SEH 尾声。ctor 0x4BD830 也写 0x56F4B0：
```
4bd833: e8 38 97 ff ff  call 0x4b6f70
4bd838: c7 06 b0 f4 56 00  mov [esi],0x56f4b0
```
⇒ 0x4BD850/0x4BD870 是 **RenderTargetNode** 的 deleting/complete dtor，不是 ParticleEffect。

### 2.3 注解现状 vs 真值
- `RenderTargetNode.json`：`vtables[0x56F4B0].slots[0] = {"addr":"0x004bd850","name":"_scalar_dtor_D850","flags":["dtor"]}`，但 `methods` **没有** 0x4BD850/0x4BD870 条目。
- `ParticleEffect.json`：`methods["0x004bd850"] = ~ParticleEffect`（deleting）、`methods["0x004bd870"] = GetManagedTexture` 且 `role=complete_dtor`；把 RenderTargetNode 的析构器抢注为 ParticleEffect，且 complete 名字错。
- ParticleEffect 自己的 dtor 在 0x4BC790/0x4BC7B0（vtable 0x56F4A0），与 0x56F4B0 无关。
- 归类：**注解错类型/错归属**（ParticleEffect 抢注 + RenderTargetNode 缺 methods）→ 生成器无正确名可用，只能取 decomp 名 `RenderTargetNode::_ParticleEffect_0`。

### 2.4 应发形态与责任方
```cpp
class RenderTargetNode : public PAL3VisNode {   // 0x4BD830 ctor 写 0x56F4B0
public:
    virtual ~RenderTargetNode();                // 0x4BD870 complete
    // 0x4BD850: scalar deleting dtor (call 0x4BD870 + flag + operator delete)
};
class ParticleEffect {                          // dtor 在 0x4BC790/0x4BC7B0, vtable 0x56F4A0
    virtual ~ParticleEffect();
    // 不声明 0x4BD850/0x4BD870
};
```
责任方：**注解**（ParticleEffect 侧两条删除/改名，RenderTargetNode 侧补 methods 与正确 vtable 槽名；本卡不改）。修法：0x4BD850 `~RenderTargetNode` deleting、0x4BD870 `~RenderTargetNode` complete_dtor，ParticleEffect 删除两条，生成器即可按注解发名。

## 3. `gbLightObj` 两参 ctor（gbLightObj.cpp:93）

### 3.1 错误原文与生成码
```
pal3/src/Misc/gbLightObj.cpp:93: C2661: 'gbLightObj::gbLightObj' : no overloaded function takes 2 parameters
```
```cpp
// pal3/src/Misc/gbLightObj.cpp:91-95
// 0x0042c8d0
int gbLightObj::GetCGEntry(char a2)
{
  return (int)gbLightObj((gbLightObj *)((char *)this - 8), a2);
}
```
源码里**没有两参 ctor 定义**；这是生成器把 thunk 目标 0x423860（dtor）按 decomp 名 `gbLightObj` 当构造函数调用。

### 3.2 二进制
```
42c8d0: 83 e9 08        sub  ecx,0x8
42c8d3: e9 88 6f ff ff  jmp  0x423860
42c8d8: cc              int3
```
8 字节，无 ret；**未读到本函数出口**。目标 0x423860（30B）是 deleting dtor：
```
423860: 56              push esi
423861: 8b f1           mov  esi,ecx
423863: e8 18 00 00 00  call 0x423880
423868: f6 44 24 08 01  test BYTE PTR [esp+0x8],1
42386d: 74 09           je   0x423878
42386f: 56              push esi
423870: e8 9b e4 11 00  call 0x541d10
423875: 83 c4 04        add  esp,0x4
423878: 8b c6           mov  eax,esi
42387a: 5e              pop  esi
42387b: c2 04 00        ret  0x4
```
0x423880 complete 写 0x56AB34 vptr（MI 第二表）。
⇒ 0x42C8D0 是 **`~gbLightObj` 在 +8 第二基子对象上的 adjustor thunk**，不是 `GetCGEntry`，更不是 ctor。

### 3.3 注解现状 vs 真值
- `gbLightObj.json`：`methods["0x0042c8d0"] = {"name":"GetCGEntry","sig_model":{"return":"int","cc":"thiscall","params":[{"type":"char"}]}}`；`vtables[0x56AB28].slots[2]` 也登记 `0x42c8d0/GetCGEntry`。
- 同类 dtor 条目正确：0x423860 `~gbLightObj` deleting、0x423880 `~gbLightObj` complete。
- 真值：0x42C8D0 是 thunk，归 `~gbLightObj`；`GetCGEntry` 应另有实现（本卡不追），不能挂在 thunk 上。
- 归类：**注解错类型**（thunk 登记为方法 GetCGEntry）叠加 **生成器错发**（decomp 把目标 dtor 名写成 `gbLightObj`，发射成两参 ctor 调用）。

### 3.4 应发形态与责任方
```cpp
class gbLightObj : public gbVolumeModifier {   // ctor 0x??? 与 dtor 0x423880 已有
public:
    virtual ~gbLightObj();                     // 0x423880 complete; 0x423860 deleting
    // 0x42C8D0: compiler-generated adjustor thunk for ~gbLightObj on +8 secondary base
    // GetCGEntry 若存在，应指向真实行为函数，而不是 0x42C8D0
};
```
责任方：**注解**（主因：0x42C8D0 不是 GetCGEntry，应从 methods/vtable 槽名中移除或标 thunk product_of 0x423860）+ **生成器**（次因：把 dtor 目标名当 ctor 发射）。修法：0x42C8D0 标 `compiler_product`/adjustor thunk，生成器遇到 thunk→dtor 不发射 ctor 调用；GetCGEntry 另找真实地址后补。

## 4. 复跑命令

```bash
# 错误原文
python3 - <<'PY'
import json
s=json.load(open('data/status/probe_census.json'))['s2']['results']
for r in s:
    if r['unit'] in ('pal3/src/Misc/PalScriptWaitObj.cpp','pal3/src/Misc/RenderTargetNode.cpp','pal3/src/Misc/gbLightObj.cpp'):
        print(r['unit'])
        for e in r.get('errors',[]): print(' ',e['line'],e['code'],e['msg'])
PY
# 反汇编（cache 内为小写地址）
grep -n "  44ab40:" data/status/_disasm_cache.txt
grep -n "  4bd850:" data/status/_disasm_cache.txt
grep -n "  42c8d0:" data/status/_disasm_cache.txt
# 注解
python3 - <<'PY'
import json
for c,ks in [('PalScriptWaitObj',['0x0044ab40']),('UICaption',['0x0044a7d0']),('RenderTargetNode',['0x004bd850','0x004bd870']),('ParticleEffect',['0x004bd850','0x004bd870']),('gbLightObj',['0x0042c8d0','0x00423860','0x00423880'])]:
    p=json.load(open(f'data/annotations/structs/{c}.json'))
    print(c,{k:p.get('methods',{}).get(k) for k in ks})
PY
# PE 直读表 0x56F4B0/0x56AB28
python3 - <<'PY'
import struct
b=open('original/PAL3.exe','rb').read()
for va in (0x56f4b0,0x56ab28):
    print(hex(va),[hex(x) for x in struct.unpack_from('<8I',b,va-0x400000)])
PY
```

## 5. 边界

- 本卡只读：只新增本 doc，未改任何注解，未跑 codegen/probe/match。
- 0x42C8D0 的 `GetCGEntry` 真实实现未定位（可能不存在于本类）；0x56AB28 表布局（slot2 为 dtor thunk）本身可疑，留给表归属卡。
- 三条的“应发形态”均为 C++ 源级形态；生成器实际发射路径分别涉及 decomp 名优先级、methods 缺失回退、thunk 未识别，后续修卡按此分工。
