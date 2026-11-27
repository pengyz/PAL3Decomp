# C2DSpark 尺寸矛盾取证：真 22,640B vs 注解 24,688B（差 2,048B 归属）

卡：`tsk_01M8CX843ZPX6RVFGMW3H8`（#73）｜只读｜2026-11-27

## 0. 结论

**二进制真尺寸 = 22,640B（0x5870）；注解 24,688B（0x6070）多算 2,048B。**
差额的定量归属是**元素尺寸被写成 48B 而不是 44B**：`512 × (48−44) = 2,048`，落在注解数组 `m_Spark[512]` 的虚构延伸区间 `0x5800–0x6000`；不是「二进制少构造了一段」。注解尾部 19 个成员整体比真实偏移大 0x800，逐个可映射回真实位置（§5.2）。

施工建议：**把 C2DSpark 改成 22,640、把 tagSpark 改成 44B（11×dword + 0x29 byte 标志），所有尾部成员偏移 −0x800**。见 §7。

## 1. 复现命令与原样输出

```bash
grep -n "push    5870h" original/PAL3.exe.asm          # → 413627: push 5870h ; Size
grep -n "push    6070h" original/PAL3.exe.asm          # → （无输出）
grep -n "6070h" original/PAL3.exe.asm                  # → （无输出，全文无 0x6070 立即数）
grep -n "161Ch" original/PAL3.exe.asm                  # → 317760: mov ecx, 161Ch
grep -n "\[(e[a-z]+)\+60[0-6][0-9a-f]h\]" original/PAL3.exe.asm   # → （无输出：0x6000–0x606F 全库无任何基址访问）
python3 -c "print(0x161C*4, 0x200*0x2C, 512*44, 512*48, 512*48-512*44)"
# → 22640 22528 22528 24576 2048
python3 -c "print((22640-112)/44, (24688-112)/44)"
# → 512.0 558.5454545454545
```

（`0x161C = 5,660` 个 dword；`0x200 = 512`；尾部 112B = 0x70。）

## 2. 分配点（正反两侧）

### 2.1 推 22,640 的一侧

- 全库**唯一**一处 `push 5870h`：`asm:413627`，位于 `sub_5125E0` = `CCBSystem::ProcNormalAttack`（asm:413166，普攻流程；`413188 mov esi,ecx` ⇒ this=CCBSystem）内：
  - `413627 push 5870h` → `413630 call ??2@YAPAXI@Z`（operator new）→ `413641 call sub_4D5AB0`（C2DSpark ctor）→ `413651 mov [esi+34h], eax`（存 `CCBSystem.m_p2DSpark`）。
  - 同一流程随后 `413649 push 3E30h` 建下一个对象（15,920B，`[esi+38]`=m_p3DSpark），说明 `5870h` 就是 C2DSpark 的分配尺寸（`[esi+34]`=m_p2DSpark 的字段类型在 `CCBSystem.json` 中为 `C2DSpark *`）。
- 没有任何 `push 6070h`，也没有 24,688 的其它形式立即数。

### 2.2 推 24,688 的一侧

- 只有注解本身：`data/annotations/structs/C2DSpark.json` 的 `binary_size = 24688 (0x6070)`，成员表为 `m_Spark C2DSpark_tagSpark[512] @0x0` + 尾部 19 员从 `0x6000` 起。
- 它的算术来源是 `tagSpark.binary_size = 48`（`512×48 = 24,576 = 0x6000`，加尾部 112B 得 0x6070）；`C2DSpark_tagSpark.json` 的 `note` 自述「Size=48 from array stride (24576/512)」——**即 48 是从注解自己的数组跨度反推的，不是直接观测**。
- 该注解依赖一条被反证的前提：tagSpark 有 12 个成员，最后一个 `pRenderEffect @0x2c`。真实元素只有 44B，见 §4。

## 3. ctor / dtor 写界

### 3.1 ctor `sub_4D5AB0`（asm:317736–318002）

- 开头 `317760 mov ecx, 161Ch` + `317761 mov edi, esi` + `317764 rep stosd` ⇒ 从对象首字节起**清零 0x161C×4 = 0x5870 = 22,640B**，一次性覆盖整个真实对象。这是最直接的 sizeof 证据：构造方认为对象只有 22,640B。
- 随后写：
  - `317762 mov dword ptr [esi+586Ch], 0FFFFFFFFh`（末 dword）
  - `317763 mov [esi+5868h], ebx`；`317994 mov dword ptr [esi+5868h], 3F000000h`
  - `317765 fstp dword ptr [esi+5800h]`（arg0）、`317767 fstp [esi+5804h]`（arg4）
  - `317768 mov [esi+5818h], bl`（byte 字段）
  - `317774/317783/317801/317825/317843/317867/317884/317910/317928/317952/317970` 写纹理/效果指针 `0x581C–0x5844`
  - 尾部 `317988–317994` 写 `0x5858/0x585C/0x5860/0x5864/0x5868/0x586C`
- 最高写偏移 = `0x586F`（Render 里 `318459/318528 mov [esi+586Fh], al/dl`，属于 `m_Quad` 末字节），对象尾 = `0x586F+1 = 0x5870`。
- **ctor 没有任何一处写 ≥0x5870 的偏移。**

### 3.2 dtor `sub_4D5DC0`（asm:318010–318108）

- 按 `gbRefObject::Release` 依次释放 `[esi+581Ch]/[esi+5820h]/[esi+5830h]/[esi+5828h]/[esi+5838h]/[esi+5840h]`（`318017–318056`）；
- 对 `[esi+5824h]/[esi+5834h]/[esi+5844h]` 调 `operator delete` 并清零（`318059–318101`）；
- **没有对 0x5870 以后的任何读写**，也验证了尾部指针块在 `0x581C–0x5844` 而不是注解写的 `0x601C–0x6044`。

## 4. 元素尺寸 44B 的证据（5 条独立）

1. **线性扫描 stride**：`sub_4D5EC0`（CreateSingle）`318124 lea ecx,[ebx+29h]` → `318127 cmp byte ptr [ecx],0` → `318130 add ecx,2Ch` → `318131 cmp eax,200h`：在对象内按 **0x2C 步长找 512 个空闲槽**（标志位在元素 +0x29）。
2. **元素整体拷贝 44B**：`318143–318147`：`lea edx,[eax+ecx*2]` → `lea edx,[ebx+edx*4]`（索引×44 的地址计算）→ `mov ecx,0Bh` → `rep movsd` ⇒ **44 字节/元素**；随后 `318148 mov byte ptr [edx+29h],1`。
3. **计数初始化**：`sub_4D61A0`（CreateStars）`318375 lea eax,[ecx+29h]`、`318376 mov edx,200h`、`318379 mov byte ptr [eax],0`、`318380 add eax,2Ch`、`318381–318382 dec/jnz` ⇒ 512 次 ×0x2C。
4. **渲染循环**：`sub_4D6380`（Render）`318537 mov ecx,[esi+5808h]`、`318539 add edi,2Ch`、`318540 cmp eax,ecx`、`318742–318745 mov eax,[esi+5808h]; add ecx,2Ch; cmp edx,eax; jl` ⇒ 当前计数 × 44B 步进。
5. **尾部写入点**：`sub_4D5F40`（SetTrack）`318175 mov dword ptr [ecx+580Ch],0`、`318176 mov [ecx+5818h],al`，落在真实尾部（0x580C/0x5818）而非注解尾部（0x600C/0x6018）。

**整除判据**：真实对象 = 数组 `512×44 = 22,528 (0x5800)` + 尾部 112B；`(22,640−112)/44 = 512` 整数。注解 `(24,688−112)/44 = 558.545…` 不整，`24,576/44 = 558.5` 也不整 ⇒ 在 44B 元素口径下，24,688 **不可能**是「512 个元素 + 112B 尾」；只有 48B 元素才凑得出 24,576，而 48B 又被 §4 的 stride 直接否证。

## 5. 差 2,048B 的定量归属

### 5.1 数值

- `2,048 = 0x800 = 512 × 4`。
- 区间：注解把 `m_Spark` 写成 `0x0–0x6000`；真实的 `m_Spark` 只到 `0x5800`。虚构延伸段 = **`0x5800–0x6000`，共 2,048B**。
- 真实对象在 `0x5800` 之后是尾部 112B（`0x5800–0x5870`），没有任何构造缺段：ctor 的 `rep stosd 0x161C` 已把 `0x0–0x5870` 全部清零并随后写满尾部字段。

### 5.2 尾部 19 员逐个映射（注解偏移 −0x800 = 真实偏移）

| 注解成员（偏移） | 真实偏移 | 证据（asm 行） |
|---|---|---|
| m_fDisplayWidth 0x6000 | 0x5800 | ctor 317765 `fstp [esi+5800h]` |
| m_fDisplayHeight 0x6004 | 0x5804 | ctor 317767 |
| m_nCurrentSpark 0x6008 | 0x5808 | CreateSingle 318149/318155；Render 318537 |
| m_fBigLum 0x600c | 0x580c | SetTrack 318175 `[ecx+580Ch]=0` |
| m_nBigLumX 0x6010 | 0x5810 | SetTrack 318254 |
| m_nBigLumY 0x6014 | 0x5814 | SetTrack 318255 |
| m_bMouseTrack 0x6018 | 0x5818 | ctor 317768 |
| m_pAdditiveBlend 0x601c | 0x581c | ctor 317774；dtor 318017 |
| m_pRedBig 0x6020 | 0x5820 | ctor 317783；dtor 318024 |
| m_pRedBigArray 0x6024 | 0x5824 | ctor 317801；dtor 318059 |
| m_pBlue16 0x6028 | 0x5828 | ctor 317910；dtor 318038 |
| m_pBlue16Array 0x602c | 0x582c | ctor 317928；dtor 318077/318083 |
| m_pGreen16 0x6030 | 0x5830 | ctor 317867；dtor 318031 |
| m_pGreen16Array 0x6034 | 0x5834 | ctor 317884；dtor 318068/318074 |
| m_pRed16 0x6038 | 0x5838 | ctor 317825；dtor 318045 |
| m_pRed16Array 0x603c | 0x583c | ctor 317843；dtor 318086/318092 |
| m_pYellow16 0x6040 | 0x5840 | ctor 317952；dtor 318052 |
| m_pYellow16Array 0x6044 | 0x5844 | ctor 317970；dtor 318096 |
| m_Quad 0x6048 | 0x5848 | Render 318511 `lea eax,[esi+5848h]` |

19/19 全部一致偏移 `−0x800`，且 `0x5848 + 0x28(gbUIQuad) = 0x5870` 正好收敛到分配尺寸。这排除了「注解多算尾部成员」的可能：尾部成员数量/顺序都对，只是被数组多出的 2,048B 整体推后。

## 6. 正反两侧结论

- **推 22,640（本报告采纳）**：
 1) 唯一分配立即数 `push 5870h`（asm:413627，C2DSpark 是 `[CCBSystem+0x34]`）；
 2) ctor `rep stosd 0x161C` = 22,640B 全对象清零；最高写成 `0x586F`；
 3) dtor 释放的指针块在 `0x581C–0x5844`；
 4) 元素 stride 0x2C、计数 0x200、单元素拷贝 44B（CreateSingle）；三处循环互证；
 5) 尾部 19 员 19/19 与「−0x800」自洽。
- **推 24,688（不采纳）**：
 1) 仅有注解 `binary_size` 本身，且其 48B 元素来自「24,576/512」的反推；
 2) `tagSpark` 第 12 员 `pRenderEffect@0x2c` 是反推的产物：真实元素 44B，`0x2c` 属于下一个元素；
 3) 全库不存在 `push 6070h`，也不存在任何基址对 `0x6000–0x606F` 的访问（`grep` 0 命中）；
 4) `24,688−112` 不被 44 整除，无法与 512 个元素 + 112B 尾自洽。

## 7. 可判定的施工建议

**改 22,640**（不是「需先补证」）：

1. `C2DSpark.json`：`binary_size 24688 → 22640`；`m_Spark` 保持 `C2DSpark_tagSpark[512]`；尾部 19 员偏移各 `−0x800`（0x6000→0x5800 … 0x6048→0x5848）。
2. `C2DSpark_tagSpark.json`：`binary_size 48 → 44`；删除 `pRenderEffect @0x2c`（或在 note 写明它属于下一元素）；`nRenderEffect` 保持在 `0x28`，并新增 `0x29` 的 byte 标志（CreateSingle 置 1、CreateStars 清 0）。
3. 编译风险：sizeof 与偏移修正**不改变任何指令字节**（代码按成员名生成，字段宽度不变），但若其它注解/生成源引用 `0x6000+` 的旧偏移，会一次性错位 0x800 ⇒ 实施卡需 `grep` 全库 `C2DSpark` 的成员引用与 `m_Spark` 跨度断言，并跑一次 loop 验证 S2/L1 不回退。
4. 不改的风险（维持 24,688）：任何按注解尺寸的落位/对拍都会把该对象后续内存算进 C2DSpark，后续对象的洞面/归属结论会被污染 2,048B。

## 8. 未决 / 已知边界

1. `tagSpark` 11×dword 的成员语义（pTexture1…pTextureWrap5 等的配对关系）本次只证「44B + 0x29 标志」，未逐字段正名。
2. `0x29` 标志字节的语义是「占用/有效」由 CreateSingle 扫描空槽的写法强推，未找到读取该字节的消费点（消费点可能在 `CreateMore` 的 `rep movsd` 之后由其它逻辑判断）。
3. 未核对 IDA UDT 的 tagSpark 原始定义；本报告只以 asm 行为与注解/分配闭合为准。

## 9. 只读自证

- 本卡只新增 `docs/audit/2026-11-27-c2dspark-size-evidence.md`；未改 `data/annotations/`、`pal3/src`、`data/status`。
- 未运行任何 `pipeline/cli.py` 子命令（无 apply/export/codegen/probe/match）。
- 所有引用行号来自 `original/PAL3.exe.asm` 当前工作树，可用 §1 命令逐条复现。
