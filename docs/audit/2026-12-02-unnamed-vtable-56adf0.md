# `0x56ADF0` 未命名类的类名取证与 7 槽定谳（#304 只读）

日期：2026-12-02　范围：`0x0056ADF0` 7 槽 vtable 与构造/析构链　落地：否（本卡只读，写域仅本文档）

## 0. 结论

- **类名三方证据均不足**，本卡结论是「先证名、暂不登记」：
  - IDB UDT：`asm/pal3/ida_structs.json` 里 156B 类只有 `UIStaticCB` / `UIStaticFlip`，两者的 `vtables` 都是空数组；没有任何 UDT 认领 `0x56ADF0`。
  - PDB：`data/pdb/pdb_export.json` 里没有 `UIFrameContainer` 记录；`UIStaticCB`/`UIStaticFlip` 是 PAL3A 的 164B 版本（`m_showct@160` / `flipMode@160`），与 PAL3 的 156B（`@152`）差 4B，且 PDB 不含 vtable 符号，只能作参考。
  - RTTI：全文件只有 2 处出现 `0x56ADF0`，都是 ctor/dtor 的写表指令（`0x442d0a`、`0x442d42`）；vtable 前一格 `0x56ADEC` 是 `0x41400000`（12.0f，上一张表的尾），没有 COL（complete object locator）指针，也没有任何 `. ?AV...@@` 类型串能回指这张表。
- **语义上最接近的是 `UIStaticCB`**（156B + `m_showct@0x98`，ShowClipped 正好写 `[this+0x98]` 计数），但它的 IDB 基类是 `UIStatic`，而本表 slot1 Render=`0x442890`（现注解为 `UIFrameContainer::Render`）与 `UIStatic` 家族不一致 ⇒ 只作为候选，**不能据此登记 vtable**。
- 本表属「`UIFrameContainer` 派生、只覆盖 ShowClipped 与 dtor、+0x98 有一个 int 的未命名类」这一判断有 ctor/dtor/尺寸三条硬证据；类名缺失是独立问题。
- **临时/推导名不得写进 `data/annotations/structs/<新类>.json` 的 `vtables` 归属表**；正式登记必须先补 §5 的证据之一。

## 1. 表本身（二进制直读）

PE 文件偏移 = VA − `0x400000`；`0x56ADF0` 起 8 个 dword：

```
va 0x0056adf0: 0x00442d50 0x00442890 0x00442ad0 0x00442420
va 0x0056ae00: 0x00445b90 0x00442d20 0x00445d10 0x41400000(12.0f)
```

- 7 槽后是 float 12.0，判断槽长 7。
- 表前 `0x56ADEC` 是 `0x41400000`（上一张表 `0x56ADD0` 的尾），因此 `0x56ADF0` 之前**没有 COL**。

复现：

```bash
python3 - <<'EOF'
import struct
b=open('original/PAL3.exe','rb').read()
for va in (0x56ade8,0x56adf0,0x56ae30):
    print(hex(va),[hex(x) for x in struct.unpack_from('<8I',b,va-0x400000)])
EOF
```

## 2. 7 槽逐槽（VA / 首两条指令 / 归属）

首两条指令取自 `data/status/_disasm_cache.txt`（objdump 全文，471544 行）：

| 槽 | VA | 前两条指令 | 归属方法（现注解） | 形态 |
|---|---|---|---|---|
| 0 | `0x00442d50` | `8b 54 24 04 mov edx,[esp+4]`；`33 c0 xor eax,eax` | `UIPushButton.json:0x00442d50` 记为 `SetVisible`（证据不足；#301 判为 ShowClipped 覆盖） | 67B；写 `[ecx+0x98]` 计数，尾调基类 `0x445e70` |
| 1 | `0x00442890` | `83 ec 74 sub esp,0x74`；`53 push ebx` | `UIFrameContainer::Render`（identity: UIFrameContainer, size568） | 渲染 |
| 2 | `0x00442ad0` | `83 ec 08 sub esp,8`；`56 push esi` | `UIFrameContainer::Update`（size395） | 更新 |
| 3 | `0x00442420` | `53 push ebx`；`56 push esi` | `CCBPanelSlot::HideAll`（size87） | 隐式共享实现 |
| 4 | `0x00445b90` | `8b 44 24 04 mov eax,[esp+4]`；`56 push esi` | `UIWnd::Create`（size87） | 创建 |
| 5 | `0x00442d20` | `56 push esi`；`8b f1 mov esi,ecx` | `UIFrameWnd.json:0x00442d20` 记为 `~UIFrameWnd`（deleting，mangled `??_GUIFrameWnd@@UAEPAXI@Z`） | 30B deleting 析构：`call 0x442d40`；`test [esp+8],1`；`call 0x541d10`（operator delete）；`mov eax,esi`；`ret 4`；无 adjustor |
| 6 | `0x00445d10` | `33 c0 xor eax,eax`；`c2 0c 00 ret 0xc` | `UIWnd::OnMessage` | 空消息 |

槽0 形态原文（`0x442d50`）：

```
442d50: 8b 54 24 04   mov edx,[esp+0x4]        ; 新值
442d54: 33 c0         xor eax,eax
...
        (比较 [ecx+0x98]，必要时调用 0x445e70，再更新 [ecx+0x98])
```

槽5 形态原文（`0x442d20`）：

```
442d20: 56            push esi
442d21: 8b f1         mov esi,ecx
442d23: e8 18 00 00 00 call 0x442d40          ; 完整析构
442d28: f6 44 24 08 01 test byte ptr [esp+0x8],1
442d2d: 74 09         je +9
442d2f: 56            push esi
442d30: e8 db ef 0f 00 call 0x541d10          ; operator delete
442d35: 83 c4 04      add esp,4
442d38: 8b c6         mov eax,esi
442d3a: 5e            pop esi
442d3b: c2 04 00      ret 4
```

## 3. 构造/析构链（为什么判为 UIFrameContainer 派生）

- `0x00442D00`（identity: ann_class `UIPushButton`, 28B）头两条 `56 push esi`；`8b f1 mov esi,ecx`，随后：

```
442d05: e8 d6 f5 ff ff  call 0x4422e0        ; UIFrameContainer 基类 ctor
442d0a: c7 06 f0 ad 56 00 mov dword ptr [esi],0x56ADF0   ; 写本表
442d12: c7 46 98 01 00 00 00 mov dword ptr [esi+0x98],1  ; 唯一新增字段
442d19: 8b c6           mov eax,esi
442d1b: 5e             pop esi
442d1c: c2 04 00       ret 4
```

- `0x4422E0` 写基类表 `0x56ADD0`（`0x442332: c7 06 30 ad 56 00`，#301 已核），说明 `0x442D00` 是派生类 ctor，不是独立类。
- `0x00442D40`（11B）：`c7 01 f0 ad 56 00 mov [ecx],0x56ADF0`；`e9 ... jmp 0x442390`（`UIFrameContainer` 完整析构，136B，mangled `??1UIFrameContainer`），即派生析构先写回本表再跳基类析构。
- `CCBUI::Reset`（`0x5177B0`，decomp `asm/pal3/decomp/CCBUI_Resetvoid_005177b0.json`）两次 `operator new(0x9C)` 后 `call 0x442D00`，把对象存进 `this->m_pRoleStateGP[2]/[3]`；0x9C=156B 与 §3 的 +0x98 int 字段一致。
- 对比 `0x56ADD0`（UIFrameContainer，7 槽）：`[0x445e70,0x442890,0x442ad0,0x442420,0x445b90,0x442370,0x445d10]`；本表只有槽0（ShowClipped）与槽5（析构）不同，其余 5 槽逐值相同 ⇒ 本表是 `UIFrameContainer` 的**派生覆盖表**，不是邻居表复制。

## 4. 候选类名与判断

| 候选 | 支持证据 | 反对证据 | 判定 |
|---|---|---|---|
| `UIStaticCB` | IDB UDT 156B；字段 `m_showct@0x98`；ShowClipped 写 `[this+0x98]` 计数，语义吻合 | IDB 基类 `UIStatic`，而本表 slot1 Render 是 `0x442890`（`UIFrameContainer::Render`），`UIStatic` 家族不应继承该实现；UIStaticCB 的 `vtables` 在 IDB 为空 | **不足，待证** |
| `UIStaticFlip` | IDB UDT 156B；字段在 +0x98 | 字段语义 `flipMode`（翻转模式）与 ShowClipped 的计数/显隐语义不符；同样基类冲突 | 不足 |
| `UIFrameContainer` 派生匿名类 | ctor 先调 `0x4422E0`、对象 156B、表顺序 7 槽中 5 槽与基类表逐值相同、析构跳 `0x442390` | IDB UDT 无此 156B 派生类；无名称证据 | **当前证据下最合理，但无名** |

因此**不建议**为了消警告把这张表挂到 `UIFrameWnd`/`UIPushButton`/`UIStaticCB` 任一名下：前两者是错归属，后者基类与 Render 槽冲突。

## 5. 还差什么证据（先证名清单）

按优先级：

1. **IDB UDT 交叉引用**：在 IDB 里对 `0x56ADF0` 做数据 xref，看是否有 UDT/结构体字段指向它（本卡只读，未跑 IDB 查询；`asm/pal3/ida_structs.json` 的 `vtables` 导出对 `UIStaticCB`/`UIStaticFlip` 为空，说明 IDB 尚未把表挂到这两个 UDT）。
2. **工厂/模板字符串**：`CCBUI::Reset` 用 `aUiCombatTrickn` / `aUiCombatTrickn_0` 创建这两个对象；若能证明该模板资源只由 `UIStaticCB` 解析，即可把类名钉到 CB。
3. **RTTI**：当前 `.rdata` 无 COL；若后续在别的构建/符号文件里找到 `??_R4...` 指向 `0x56ADF0`，直接定名。
4. **PDB 参考**：PAL3A 的 `UIStaticCB`/`UIStaticFlip` 尺寸 164B（+160 字段）与 PAL3 的 156B（+152）差 4B，不能直接搬名，需同布局证明。

## 6. 若将来证名为 `UIStaticCB`：登记片段（本卡不执行）

先证名、后登记；顺序不能反。片段仅作模板，`<Class>` 必须替换为已证名：

```json
{
  "class_name": "<Class>",
  "binary_size": 156,
  "bases": [{"name": "UIFrameContainer", "offset": 0}],
  "vtables": [{
    "addr": "0x0056adf0",
    "base": "UIFrameContainer",
    "evidence_level": "binary_ctor_write",
    "source": "ctor 0x442d00 写 [esi]=0x56ADF0；dtor 0x442d40 写回；7 槽 .rdata 直读",
    "slots": [
      {"addr": "0x00442d50", "name": "ShowClipped"},
      {"addr": "0x00442890", "name": "Render"},
      {"addr": "0x00442ad0", "name": "Update"},
      {"addr": "0x00442420", "name": "HideAll"},
      {"addr": "0x00445b90", "name": "Create"},
      {"addr": "0x00442d20", "name": "~<Class>"},
      {"addr": "0x00445d10", "name": "OnMessage"}
    ]
  }]
}
```

注意：`bases` 若最终证名为 `UIStaticCB`，应为 `UIStatic`，而不是本模板的 `UIFrameContainer`——这正是 §4 的冲突点，必须先解决再登记。

## 7. 复现命令

```bash
cd /home/peng/workspace/PAL3Decomp

# 表直读
python3 - <<'EOF'
import struct
b=open('original/PAL3.exe','rb').read()
print([hex(x) for x in struct.unpack_from('<8I',b,0x56adf0-0x400000)])
EOF

# 7 槽首两条指令
for a in 442d50 442890 442ad0 442420 445b90 442d20 445d10; do
  n=$(grep -n "^  $a:" data/status/_disasm_cache.txt | cut -d: -f1)
  sed -n "${n},$((n+1))p" data/status/_disasm_cache.txt
done

# 表引用只有 ctor/dtor 两处
python3 - <<'EOF'
import struct
b=open('original/PAL3.exe','rb').read(); p=struct.pack('<I',0x56ADF0)
i=0
while True:
    j=b.find(p,i)
    if j<0: break
    print(hex(j+0x400000)); i=j+1
EOF

# UDT/PDB 侧
python3 - <<'EOF'
import json
ida=json.load(open('asm/pal3/ida_structs.json'))
print([k for k,v in ida.items() if v.get('size')==156])
p=json.load(open('data/pdb/pdb_export.json'))['classes']
print([(c['name'],c.get('size')) for c in p if c['name'] in ('UIStaticCB','UIStaticFlip','UIFrameContainer')])
EOF
```
