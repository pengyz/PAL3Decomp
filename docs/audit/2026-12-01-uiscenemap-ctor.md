# UISceneMap 真 ctor 定位与尺寸直证补齐（#133，零落地）

日期：2026-12-01　范围：`0x44F8D0` 工厂 switch 全部 case + 全库 `push 0x3F4` / `push 0x4B8` 站点扫描
对象：`UISceneMap`（注解 `binary_size=1012`、vtable `0x56B0B4`）

## 1 结论

1. **UISceneMap 的真 ctor 是 `0x44FFE0`**（工厂 `0x44F8D0` 的 case 15，`push 0xE8` 后 `call 0x44FFE0`）。
   直证：`0x450012 c7 06 b4 b0 56 00 mov DWORD PTR [esi],0x56B0B4`（写 UISceneMap 的 vtable）；
   同函数 `0x450090` 的 dtor 也在 `0x4500AD` 写同一 vtable。
2. **它的 new 尺寸是 `0xE8 = 232`**，不是 1012，也不是 1208：
   `0x44F98C e8 4F 06 00 00 call 0x44FFE0` 之前是 `0x44F96D 68 E8 00 00 00 push 0xE8`。
3. **1012 不成立**：全 `.text` 字节级扫 `68 F4 03 00 00`（`push 0x3F4`）**命中 0 条**，
   二进制里没有 1012B 的分配点；1012 只出现在注解/PDB 推导里。
4. **1208 不成立（对 UISceneMap 而言）**：1208=`0x4B8` 是 **UIListBox** 的尺寸
   （`0x519D05 push 0x4B8` → `operator new(0x55353B)` → `call 0x43DFC0`，见 #129），与 UISceneMap 无关。
5. 反证用「方法自身访问的最大偏移」独立做了一遍：ctor / `Update(0x4501A0)` / `Render(0x450230)` /
   `dtor(0x450070/0x450090)` 的成员访问最大都是 **`+0xE4`**（`d9 86 E4 00 00 00 fld [esi+0xE4]`），
   `+0xE8` 正好是对象末尾 ⇒ **真 sizeof = 0xE8** 与分配尺寸一致。
6. **注解 1012 的成员表与真类不自洽**：`m_probe@0x44 / m_base@0x19C / m_compass@0x234 /
   m_mapbk@0x2EC / m_icons@0x3AC / m_state@0x3F0` 全部 >0xE8，而真类自己的方法一次都没访问过这些偏移；
   同时注解挂在 UISceneMap 上的 `Init(0x450DC0)` 访问到 `+0x448`（1,096）——
   说明 **1012B 布局与 `Init`/`LoadCompass` 属于另一个更大的类**，被错挂在 UISceneMap 名下。
   本卡不裁这个归属，只把它列为 §4 待裁项。

## 2 工厂 switch 全 case 反查（16 个 case，逐 case 列出）

`0x44F8D0` 入口：`cmp eax,0xF; ja 0x44FEC7`，`jmp DWORD PTR [eax*4+0x44FEDC]`。
跳表 16 项（PE `.rdata` 直读，镜像基址 0x400000）：

| case | 跳表目标 | 分配 `push` | 分配后 ctor | 归属类 | 归属证据 |
|---|---|---|---|---|---|
| 0 | 0x44FA43 | —（无分配） | — | 返回缓存 `[edi+0x6E10]` | `8B 87 10 6E 00 00 mov eax,[edi+0x6E10]` |
| 1 | 0x44FEC7 | — | — | 返回 0（越界/无效） | `33 C0 xor eax,eax; ret 4` |
| 2 | 0x44FA78 | `0xCD8`(3288) | `0x4590D0` | **UISceneFrm** | `0x4591F0 c7 06 94 b3 56 00 mov [esi],0x56B394`（UISceneFrm vtable） |
| 3 | 0x44FB16 | `0xFA4`(4004) | `0x47BBF0` | **UITitle_ArcSave** | `0x47BC9B c7 06 50 b8 56 00 mov [esi],0x56B850` |
| 4 | 0x44F9DD | `0x379C`(14236) | `0x44BA60` | **UIScenePanel** | `0x44BDBD c7 06 18 b0 56 00 mov [esi],0x56B018` |
| 5 | 0x44FB6D | —（无分配） | — | 复用 `[edi+0x6E14]`，调 `0x4A4780/0x4A5010` | `8B 8F 14 6E 00 00 mov ecx,[edi+0x6E14]` |
| 6 | 0x44FA5C | —（无分配） | — | 返回 `[0xBFDA74]+4` | `8B 0D 74 DA BF 00 mov ecx,ds:0xBFDA74` |
| 7 | 0x44FB9E | `0x6EC`(1772) | `0x523130` | **CUtil** | `0x5231A4 c7 06 f4 05 57 00 mov [esi],0x5705F4`（CUtil vtable） |
| 8 | 0x44FC45 | `0x6E0`(1760) | `0x527950` | **UICoverFrm** | `0x5279AE c7 06 ec 06 57 00 mov [esi],0x5706EC` |
| 9 | 0x44FCA3 | `0x89C`(2204) | `0x5295F0` | **UIRoleSelectDialog** | `0x5296E3 c7 06 6c 07 57 00 mov [esi],0x57076C` |
| 10 | 0x44FCF3 | `0x414`(1044) | `0x52B1E0` | 类名未定（存 `g_0xBFDA80`） | `0x44FD33 mov ds:0xBFDA80,esi`；ctor 前 0x200B 内无 vtable 写 |
| 11 | 0x44FD41 | `0x130`(304) | `0x52EC90` | 类名未定（存 `g_0xBFDA7C`） | `0x44FD88 mov ds:0xBFDA7C,esi`；同上 |
| 12 | 0x44FDA4 | `0x40`(64) | `0x534F50` | 类名未定（存 `g_0xBFDA84`，单例） | `0x44FE1F mov ds:0xBFDA84,eax`；同上 |
| 13 | 0x44FE65 | `0x5660`(22112) | `0x4460D0` | **CCBUIPanel** | `0x446175 c7 06 80 af 56 00 mov [esi],0x56AF80` |
| 14 | 0x44F8FD | `0x14C`(332) | `0x450710` | **UILoadingFrm** | `0x450746 c7 06 00 b1 56 00 mov [esi],0x56B100` |
| 15 | 0x44F96D | **`0xE8`(232)** | **`0x44FFE0`** | **UISceneMap** | `0x450012 mov [esi],0x56B0B4`（UISceneMap vtable） |

case 10/11/12 的 vtable 写点在 ctor 前 0x200B 内未出现（这三类不在 `structs/*.json` 的 `vtables` 表里），
按卡面要求标「类名未定」，不猜；它们与本卡结论无关。

## 3 new 站点扫描（字节级，覆盖全 `.text`）

搜索形态：在 PE `.text`（`VA 0x401000..0x569000`，按节表 raw 直读）里找**精确 imm32 编码**
`68 <imm32 LE>`，即 `push imm32`；不使用反汇编文本匹配，避免 `0x3F4CCCCD` 这类浮点常量（`push 0x3f4ccccd`）
被误当 `0x3F4`。`push` 后紧跟 `call 0x55353B`（`operator new`）的站点再人工核 ctor。

| 目标尺寸 | 命中数 | 站点（VA） | 说明 |
|---|---|---|---|
| `0x3F4`(1012) | **0** | — | 全库无 1012B 分配点 ⇒ 1012 不能由 new 直证 |
| `0x4B8`(1208) | **9** | `0x4E11A9` `0x4E9D20` `0x4EA038` `0x4EBD50` `0x4EBFB0` `0x4EC212` `0x519D05` `0x51A558` `0x51AEAA` | 全部是 UIListBox 构造（`call 0x43DFC0`，见 #129）；`0x519D05` 是直证锚点 |
| `0xE8`(232) | **2** | `0x44F96D`（case15 工厂）、`0x51B252` | `0x44F96D` 后接 `call 0x44FFE0`；`0x51B252` 是另一处 `push 0xE8`（`call [edx+0x10]` 虚工厂，非本文对象） |
| 其它（`0x414`/`0x130`/`0x40`/`0xCD8`/`0x379C`/`0xFA4`/`0x6EC`/`0x6E0`/`0x89C`/`0x5660`/`0x14C`） | 见 §2 | — | 均为工厂 case 内的分配，已逐 case 列表 |

**覆盖范围**：`.text` 全节（`0x401000..0x569000`，1,482,240B），字节精确匹配；不含 `.data` 里的 `operator new` 间接调用。
命中 0 的结论仅指「没有以 `push imm32` 形式出现的 1012 分配」；间接尺寸（寄存器计算）未排除，
但 UISceneMap 的构造路径（工厂 case15）已确证是 `push 0xE8`。

## 4 两个宿主成员：`UISceneFrm.m_map` 与 `CG_UI.m_SceneMap`

| 成员 | 现注解 | 本卡结论 | 缺的探针 |
|---|---|---|---|
| `UISceneFrm.m_map@0x48` | `UISceneMap`（size 1012） | **证据不足，保持现值** | ①`UISceneFrm` ctor（`0x4590D0`）里没有对 `+0x48` 的构造调用（ctor 只构造 `0xA4/0x13C/0x1D4[5]/0x4CC/0x624/0x77C/0x8D4/0xA30/0xB88/0xC20`）；②全库 `call 0x44FFE0` 只有工厂一处，嵌入值构造不存在 ⇒ 需要「谁读 `[this+0x48]` 并按 UISceneMap 成员访问」的调用点探针 |
| `CG_UI.m_SceneMap@0x4EB0` | `UISceneMap`（size 1012） | **证据不足，保持现值** | 同上；另需 `CG_UI` ctor 内 `+0x4EB0` 的写点（memset/lea）与首次使用点 |
| 类型本身 `UISceneMap.binary_size` | 1012 | **建议改 232（0xE8）**，但本卡零落地：改尺寸会牵动两个宿主的成员偏移与 `Init/LoadCompass` 归属，须并入身份裁决卡 | `Init(0x450DC0)` 访问 `+0x448` 的类归属（它不可能是 232B 对象的方法）；`m_probe@0x44` 等成员的真正宿主 |

**为什么不直接把 1012 改成 232**：`binary_size` 一改，`UISceneFrm.m_map` 后面的 `m_face@0x43C` 仍然合法（`0x48+232=0x130 < 0x43C`），
但 `CG_UI.m_SceneMap@0x4EB0` 之后若还有按 1012 排布的成员会整体位移；更关键的是 `Init/LoadCompass`
（访问 `+0x2EC..+0x448`）会被留在一个 232B 的类里，编译/反编译都会产生越界成员访问。必须先裁「这个大布局属于谁」，再改尺寸。

## 5 复现命令

```bash
# 1) 工厂 switch 跳表（PE .rdata 直读，镜像基址 0x400000）
python3 - <<'EOF'
import struct
b=open('original/PAL3.exe','rb').read()
e=struct.unpack_from('<I',b,0x3C)[0]; n=struct.unpack_from('<H',b,e+6)[0]; opt=struct.unpack_from('<H',b,e+20)[0]
sec=e+24+opt; base=0x400000; secs=[]
for i in range(n):
    o=sec+i*40; vs,va,rs,ra=struct.unpack_from('<IIII',b,o+8); secs.append((b[o:o+8].rstrip(b'\0').decode(),base+va,rs,ra))
def off(va):
    for name,v,rs,ra in secs:
        if v<=va<v+rs: return ra+(va-v)
vals=struct.unpack_from('<16I',b,off(0x44FEDC))
print([hex(x) for x in vals])
EOF

# 2) 尺寸站点扫描（字节精确 68 imm32）
#    见 §3；关键三行：
grep -n "44f96d:" data/status/_disasm_cache.txt   # 68 e8 00 00 00  push 0xe8
grep -n "450012:" data/status/_disasm_cache.txt   # c7 06 b4 b0 56 00  mov [esi],0x56b0b4
grep -n "519d05:" data/status/_disasm_cache.txt   # 68 b8 04 00 00  push 0x4b8

# 3) 方法自身访问上界（反证 232）
python3 - <<'EOF'
import re,bisect
lines=open('data/status/_disasm_cache.txt',encoding='utf-8',errors='replace').read().splitlines()
addr=sorted((int(m.group(1),16),l) for l in lines for m in [re.match(r'\s*([0-9a-fA-F]{6,8}):',l)] if m)
for va in (0x44ffe0,0x4501a0,0x450230,0x450070,0x450090):
    i=bisect.bisect_left(addr,(va,'')); b=[l for a,l in addr[i:] if a<va+0x400]
    offs=[int(x,16) for l in b for x in re.findall(r'\[e[sd]i\+(0x[0-9a-f]+)\]',l)]
    print(hex(va), hex(max(offs)) if offs else '-')
EOF
```

## 6 待裁项（不属本卡写域）

1. **1012B 大布局属于谁**：`m_probe/m_base/m_compass/m_mapbk/m_icons/m_state`（0x44..0x3F0）与
   `Init(0x450DC0)`、`LoadCompass(0x451200)` 应整体迁到另一个类（候选：`UISceneFrm` 的某个子对象，或另一张表）；
   需按 vtable/构造点另开卡。
2. **注解 method 表的污染**：`UISceneMap.methods` 里 `SetCurrentMapID(0x52FBA0)`、`SetColorIfValid(0x535960)` 等
   远离 0x450xxx 的方法疑似错挂（与 #129 的 `UISceneFrm` 方法簇重叠），需归属审计。
3. `UISceneFrm.m_map` / `CG_UI.m_SceneMap` 的嵌入构造点缺失（§4），需专门调用点探针。

## 7 零落地声明

本卡只新增本文件与 `data/status/uiscenemap_ctor_sites_20261201.json`；
**未改任何 `data/annotations/structs/*.json`**，未跑 apply/export/codegen/probe/match。
`git status --porcelain data/annotations/structs` 唯一 `M` 是 #123 遗留的 `UIButton.json`（0x5C BYTE→char）。
