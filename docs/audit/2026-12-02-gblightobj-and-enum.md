# gbLightObj::ProcessFrame 与 UIPUSHBUTTON_STATE 枚举：两个 C 错误根因取证

只读取证。未跑 codegen/probe/match，未改 `pipeline/`、`data/annotations/`、`include/`、`pal3/src/`。

## 0. 结论摘要

**① `gbLightObj.cpp:18` 的 C2039 不是「类归属错」，也不是「SDK 头缺一个原程序里有的方法」。**
`0x00423880` 是 `0x00423860`（删除式析构）调用的**完整析构体**（dtor 对的伴生侧，319B，入口写两个 vptr，唯一调用者 `0x423863`），但注解把它命名为 `ProcessFrame`、且没有 `dtor` 身份标志。生成器因此按「普通成员方法」发射 cpp 定义（`:22`），而类声明来自 SDK 头（`include/gbengine/gbSceneGraph.h`），头里当然没有这个成员 ⇒ `C2039`，并由定义行引出 `C2373/C2673/C2227…` 级联。

**② `UIPUSHBUTTON_STATE` 的 C2065 不是「枚举没发射」。**
当前生成头 `pal3/src/Misc/UIPushButton.h:22-27` **已经有**嵌套枚举；`UIPushButton.cpp` 也编译通过（census `ok`）。真正报错的是 `pal3/src/Misc/UITitle_JDHY.cpp` 在**别的类成员函数里裸写** `PUSH_DOWN/PUSH_UP`（`:1567/:1569/:1576/:1578/…`），这些枚举值不在全局作用域 ⇒ `C2039/C2065`。二进制证据表明该字段就是整数枚举（写 0/1/2、按字节比较），不是 1 字节类。**根因 = 生成器未给嵌套枚举值加作用域限定**；另有一个副作用产物 `pal3/src/Misc/UIPUSHBUTTON_STATE.h`（把嵌套枚举又当成独立标量类发射），不是本次错误的直接来源，但应一并消除。

---

## 1. 问题①：`gbLightObj::ProcessFrame` 的 C2039

### 1.1 站点与错误原文

生成源 `pal3/src/Misc/gbLightObj.cpp:14-25`：

```cpp
void gbLightObj::~gbLightObj()
{
  char v2; // [esp+8h] [ebp+4h]

  this->gbLightObj::ProcessFrame();      // :18
  if ( (v2 & 1) != 0 )
    operator delete(this);
}

// 0x00423880
void gbLightObj::ProcessFrame()          // :22
{
```

当前 `probe_census.json`（generated_at `2026-12-02T15:40:48`）中 `pal3/src/Misc/gbLightObj.cpp` 的首批错误：

```
line 18 C2039 "'ProcessFrame' : is not a member of 'gbLightObj'"（×2）
line 22 C2039 "'ProcessFrame' : is not a member of 'gbLightObj'"
line 23 C2373 "'ProcessFrame' : redefinition; different type modifiers"
line 33 C2673 "'ProcessFrame' : global functions do not have 'this' pointers"
line 33 C2227 left of '->BINK' must point to class/struct/union
```

`C2373/C2673` 是「以为它是成员、按成员定义，但类里没有声明」的连锁反应，不是独立缺陷。

### 1.2 目标体形（A 级）

`data/status/_disasm_cache.txt`：

```
423860: 56                 push esi
423861: 8b f1              mov  esi,ecx
423863: e8 18 00 00 00     call 0x423880        <- 删除式析构，唯一调用点
423868: f6 44 24 08 01     test BYTE PTR [esp+0x8],0x1
42386f: 56                 push esi
423870: e8 9b e4 11 00     call 0x541d10        <- operator delete
...
423880: 6a ff              push 0xffffffff      <- SEH prologue
423882: 68 e8 f6 55 00     push 0x55f6e8
423887: 64 a1 00 00 00 00  mov  eax,fs:0x0
42389f: c7 06 34 ab 56 00  mov  DWORD PTR [esi],0x56ab34       <- vptr 主表
4238a5: c7 46 08 28 ab 56 00 mov DWORD PTR [esi+0x8],0x56ab28 <- vptr 次表（MI）
```

`function_identity.json`：`0x00423860` size=30、kind=`deleting_dtor`、mangled `??_GgbLightObj@@UAEPAXI@Z`；`0x00423880` size=319、kind=`method`。`0x423880` 不在任何 vtable 槽（`0x56ab28`/`0x56ab34` 的槽位是 `0x42c6a0/0x42c6e0/0x42c8d0/0x423860/0x42bee0/0x4af760`），全库调用点只有 `0x423863`。

**体形判读**：SEH 序言 + 写本类两个 vptr + 后续清理循环 —— 这是删除式析构调用的**完整析构体**，不是普通业务方法；与注解里已有的 `role: complete_dtor`、`product_of: 0x00423860` 一致。

### 1.3 归属与注解现状

`data/annotations/structs/gbLightObj.json`：

```json
"0x00423860": {"name":"~gbLightObj","flags":["dtor","deleting"], ...},
"0x00423880": {"name":"ProcessFrame","role":"complete_dtor",
               "product_of":"0x00423860","evidence_level":"unverified",
               "source":"[名账正名 2026-10-16] 体=清理/析构形 ⇒ 非 ctor；xref 零命中 ⇒ 保留现名 ProcessFrame"}
```

SDK 头 `include/gbengine/gbSceneGraph.h:97-123` 的类声明：

```cpp
class GBAPI gbLightObj : public gbVolumeModifier {
public:
    gbLightObj(void);
    gbLightObj(const gbLightObj& other);
    virtual ~gbLightObj(void);
    ...
    // PAL3-side methods (defined in pal3/src/Misc/gbLightObj.cpp — 非 dll 导出)
    BOOL IsIdle();  // 0x0042BEE0
    void GetAABBox(gbAABBox *p);  // 0x0042C6A0
    gbGfxManager * GetGfxManager(int nVal1);  // 0x0042C6E0
    int GetCGEntry(char a2);  // 0x0042C8D0
};
```

PAL3 侧手写方法白名单里没有 `ProcessFrame` —— 因为原程序里这个二进制实体本来就不是「方法」，而是 `~gbLightObj` 的完整形。

### 1.4 为什么生成器会发成普通成员

`pipeline/gen/dtor_intent.py:214-240` 的 `should_route_dtor()` 只认两类身份：

```python
if '_scalar_dtor' in method or '_vector_dtor' in method or method.startswith('_sdtor'):
    return True
if isinstance(ann_entry, dict):
    if 'dtor' in (ann_entry.get('flags') or []):
        return True
    if str(ann_entry.get('name') or '').startswith('~'):
        return True
return False
```

`0x00423880` 的注解名是 `ProcessFrame`、`flags` 缺失（只有 `role/product_of`），两条都不命中 ⇒ 走通用路径，按注解名发成 `gbLightObj::ProcessFrame` 普通成员；同时删除式 `0x00423860` 的兄弟集合里也没有它（`role` 不参与收集），所以它自己仍被发射，形成「定义了类里没有声明的成员」。

### 1.5 判定与落地清单

| 候选 | 证据 | 判定 |
|---|---|---|
| 类归属错（ProcessFrame 属别的类） | `0x423880` 写的是 `0x56ab34/0x56ab28` 两个 gbLightObj 表，唯一调用者是其删除式 dtor | **否** |
| SDK 头缺方法（原程序头里有 ProcessFrame） | 该类 vtable 6 槽无此函数；唯一调用者只有 dtor；体形是 SEH+双 vptr+清理 | **否** |
| 本类确有该方法但注解漏声明 | 非方法，是 dtor 对伴生侧 | **否** |
| **注解错：身份/名错（缺 dtor 身份）** | 体形=完整 dtor；`role/product_of` 已写对但 `name/flags` 未正名 | **是（主因）** |

**落地字段（给承宇，需另开落地卡）**——`data/annotations/structs/gbLightObj.json` 的 `methods["0x00423880"]`：

```json
"name": "~gbLightObj",
"flags": ["dtor"],
"role": "complete_dtor",
"product_of": "0x00423860"
```

`0x00423860` 保持 `name: "~gbLightObj"`、`flags: ["dtor","deleting"]`、`role: "scalar_deleting_dtor"`。预期效果：两条都进 dtor 仲裁，`resolve_dtor_intent` 选完整形为唯一定义源、删除形降为伴生声明，cpp 不再发射 `ProcessFrame` 成员定义，C2039 族消失。

**生成器侧改法（可选，二选一或并用）**：`should_route_dtor()` 增加 `role in ("complete_dtor","scalar_deleting_dtor")` 判据——这样即使注解只写 role、忘了 flags，也不会再按普通成员发射。需配 `pipeline/gen/test_dtor_intent.py` 的用例，并在落地卡按 `dtor_intent` 全量复跑确认 219 条 L1 不丢。

---

## 2. 问题②：`UIPUSHBUTTON_STATE` 枚举的 C2039/C2065

### 2.1 站点与错误原文

`probe_census.json` 中 `pal3/src/Misc/UIPushButton.cpp` = `ok`；错误全部在 `pal3/src/Misc/UITitle_JDHY.cpp`：

```
line 1567 C2039 "'PUSH_DOWN' : is not a member of 'UIPUSHBUTTON_STATE'"
line 1567 C2065 "'PUSH_DOWN' : undeclared identifier"
line 1567 C2440 "'=' : cannot convert from 'int' to 'enum UIPushButton::UIPUSHBUTTON_STATE'"
line 1569 同上（PUSH_UP）
line 1576/1578/2592/2594/2599/2607/2615/2617 同族
```

源 `pal3/src/Misc/UITitle_JDHY.cpp:1560-1580`（`// 0x004b1c00` 的函数体内）：

```cpp
this->m_unk_0x25DA4.m_state = PUSH_DOWN;
this->m_unk_0x25DA4.m_isDown = 1;
this->m_unk_0x25CAC.m_state = PUSH_UP;
```

`PUSH_DOWN/PUSH_UP` 是 `UIPushButton` 的**嵌套枚举值**，在 `UITitle_JDHY` 成员函数里裸写没有类作用域；`C2440` 是 `C2065` 的后果（编译器把未知名当 `int`）。

### 2.2 注解与生成头

`data/annotations/structs/UIPushButton.json`：

```json
"nested_types": {
  "UIPUSHBUTTON_STATE": {"kind":"enum","binary_size":4,
    "values":{"PUSH_UP":0,"PUSH_DOWN":1,"NUMSTATE":2}}
}
```

生成头 `pal3/src/Misc/UIPushButton.h:22-27`：

```cpp
enum UIPUSHBUTTON_STATE {
    PUSH_UP = 0,
    PUSH_DOWN = 1,
    NUMSTATE = 2,
};
```

另有 `pal3/src/Misc/UIPUSHBUTTON_STATE.h`（生成）：

```cpp
class UIPUSHBUTTON_STATE {
public:
    char _tail_000[1]; // +0x0
    UIPUSHBUTTON_STATE() {}
    UIPUSHBUTTON_STATE(int v) { *(char*)this = (char)v; }
};
```

即：**枚举并非「没发射」**；嵌套枚举已在类里，同时生成器又把同一个嵌套类型当成独立类单元，额外发了一个标量包装类。`UIPushButton.cpp` 的裸用（`:51/:105/:388/:395/:464`）在 `UIPushButton` 成员函数内，类作用域能找到枚举值，故 `ok`；`UITitle_JDHY.cpp` 在类外裸用，才报错。

### 2.3 二进制类型证据（A 级）

`data/status/_disasm_cache.txt` 中 `UITitle_JDHY` 的两个子对象状态字段（`0x25CAC`/`0x25DA4` + `m_state@0x44` = `0x25CF0`/`0x25DE8`）写的是**单字节整数**：

```
4b3825: c6 86 f0 5c 02 00 01   mov BYTE PTR [esi+0x25cf0],0x1
4b3832: 88 9e e8 5d 02 00      mov BYTE PTR [esi+0x25de8],bl   ; bl=0
4b388f: c6 86 e8 5d 02 00 01   mov BYTE PTR [esi+0x25de8],0x1
4b389c: 88 9e f0 5c 02 00      mov BYTE PTR [esi+0x25cf0],bl   ; bl=0
```

同函数还写相邻 dword 字段（`0x25cfc`/`0x25df4` = `1`/`0`），说明这些是普通成员变量，不是有 ctor 的 1 字节对象：

```
4b381b: c7 86 fc 5c 02 00 01   mov DWORD PTR [esi+0x25cfc],0x1
4b382c: 89 9e f4 5d 02 00      mov DWORD PTR [esi+0x25df4],ebx
```

对 `m_state` 的读取/比较也按字节整数：

```
428a66: 8a 46 50               mov  al,BYTE PTR [esi+0x50]
428a69: 3c 01                  cmp  al,0x1                 ; PUSH_DOWN
428adb: 80 7e 50 02            cmp  BYTE PTR [esi+0x50],0x2 ; NUMSTATE
428a9d: c6 46 50 02            mov  BYTE PTR [esi+0x50],0x2
```

**判读**：字段语义是 `0=PUSH_UP / 1=PUSH_DOWN / 2=NUMSTATE` 的整数枚举；二进制只写低字节（MSVC 对紧凑成员只写所需字节），与 `kind: enum` 一致，**不支持**「1 字节类 + 静态常量」的解释。注解 `nested_types` 正确，问题不在注解 kind。

`sizeof` 上界侧证：`UIPushButton.json` 的 `m_state@0x50` 之后是 `_gap_051[3]`、`m_texarray@0x54`，总 `size=0xF8`；若 `UIPUSHBUTTON_STATE` 是 1 字节类，`m_state` 只占 1 字节，不会出现 3 字节 gap，也不会在比较点用 `enum UIPushButton::UIPUSHBUTTON_STATE`（编译器报错文本已经把它识别为枚举类型）。

### 2.4 判定与落地清单

| 候选 | 证据 | 判定 |
|---|---|---|
| 注解本应是 class，PUSH_UP 应为静态常量 | 二进制写 0/1/2 并按字节比较；注解 kind=enum；生成头已有 enum | **否** |
| 枚举没发射（注解/生成器漏发） | `UIPushButton.h:22-27` 有枚举；`UIPushButton.cpp` ok | **否** |
| **生成器未给嵌套枚举值加作用域限定** | 错误只在别的类（`UITitle_JDHY`）裸用处；本类内用处 ok | **是（主因）** |

**生成器改法清单（给承宇）**：

1. **使用点限定**：发射 cpp 时，对注解 `nested_types` 中登记的枚举值（`PUSH_UP/PUSH_DOWN/NUMSTATE`）建立「值 → 所属类::枚举」映射；当使用点不在该类的成员函数作用域内，输出 `UIPushButton::UIPUSHBUTTON_STATE::PUSH_DOWN`（在类内也可统一限定，语义等价、无歧义）。落点建议 `pipeline/gen/stages/stage4_substitution.py` 的表达式后处理，或 `ast_transform` 的标识符改写；需避开声明处、字符串和注释。
2. **不再为嵌套枚举发独立类单元**：`UIPUSHBUTTON_STATE` 是 `UIPushButton` 的 `nested_types`，`collect`/`emit_headers` 不应把它当独立 `class` 生成 `UIPUSHBUTTON_STATE.h`。落点 `pipeline/gen/stages/collect.py` 的单元收集（跳过 `nested_types` 名字）与 `emit_headers.py` 的头文件发射；删除该独立头后，`UIPushButton.cpp:10` 的 include 需由发射器一并去掉。
3. **不改注解**：`kind: enum`、`values` 保留；`binary_size:4` 是枚举类型宽度，不是成员宽度（成员只写低字节），不要为本次错误改 `m_state` 的偏移或类型。

**风险提示**：`#296` 记录过「全库唯一值→`Enum::VALUE` 限定」试验使错误 687→705 并回退；本次只对 `nested_types` 且使用点跨类的枚举值做限定，范围小得多，落地卡必须先跑 `check`/`probe` 对照并保留回退点。

---

## 3. 复现命令（本轮实跑）

```bash
# Q1 站点 / 体形 / 注解
sed -n '14,25p' pal3/src/Misc/gbLightObj.cpp
sed -n '97,124p' include/gbengine/gbSceneGraph.h
grep -n '423860:\|423880:' data/status/_disasm_cache.txt
python3 - <<'EOF'
import json
d=json.load(open('data/status/probe_census.json'))['s2']['results']
for r in d:
    if 'gbLightObj' in (r.get('path') or '') or 'UIPushButton' in (r.get('path') or '') or 'UITitle_JDHY' in (r.get('path') or ''):
        print(r.get('path'), r.get('status'))
        for e in (r.get('errors') or [])[:6]: print(' ', e['line'], e['code'], e['msg'])
EOF

# Q2 生成头 / 独立类 / 二进制写点
sed -n '20,30p' pal3/src/Misc/UIPushButton.h
sed -n '1,16p' pal3/src/Misc/UIPUSHBUTTON_STATE.h
sed -n '1560,1580p' pal3/src/Misc/UITitle_JDHY.cpp
grep -nE '25cf0|25de8|428a66|428adb' data/status/_disasm_cache.txt
```

本轮输出摘要：`gbLightObj.cpp fail`（首条 `:18 C2039`）、`UIPushButton.cpp ok`、`UITitle_JDHY.cpp fail`（首条 `:1567 C2039 PUSH_DOWN`）；`UIPushButton.h:22` 有 `enum UIPUSHBUTTON_STATE`；`UIPUSHBUTTON_STATE.h:5` 是 `class`。

## 4. 边界与未覆盖

- 未跑 codegen/probe/match（按卡面只读约束），所有错误原文取自当前 `data/status/probe_census.json`（`generated_at 2026-12-02T15:40:48`）。
- Q1 的落地预期（改名+flags 后 C2039 消失、L1 不丢）需在落地卡按 `apply→export→codegen→probe→match` 验证；本卡未改注解。
- Q2 的生成器方案未实现；`#296` 的全库限定试验（687→705）是范围更大的反例，落地时必须做小范围 A/B。
- `gbLightObj` 其他 70+ 错误（`C2227/C2653/...`）属于同一成员定义失败的下游连锁，未逐条归类；根因消除后应整族消失，若仍有残留另开卡。
```
