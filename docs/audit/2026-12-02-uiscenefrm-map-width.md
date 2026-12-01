# UISceneFrm.m_map 槽宽 1012 vs UISceneMap 1108：三假说定谳

- 日期：2026-11-30
- 卡：#172
- 结论：**假说①成立（不是 UISceneMap 实例），维持 `unsigned char[1012]` 解耦（B 级），零落地。** 假说②（`m_face` 偏移标错）与假说③（空洞未建模）均被二进制否定。

---

## 1. 矛盾陈述（三句话，不含结论）

1. `UISceneMap` 真宽 = 1108（#164 三向闭合：UIGameFrm 槽宽 `0x1394−0xF40=0x454`、vtable `0x56B14C`、访问上界 `+0x450`），#168 已落到注解。
2. `UISceneFrm.m_map@0x48` 的可用跨度只有 **1012**：`m_face@0x43C` 是下一成员，`0x43C−0x48=0x3F4=1012`。
3. 两者不能同时成立为「同一个类的按值内联」——除非 `UISceneFrm` 里的 `m_map` 根本不是 `UISceneMap`，或 `m_face` 偏移本身错，或中间有未建模的空洞。

---

## 2. 假说①：`m_map` 不是 `UISceneMap`（窄类型/原始区块）

**判据（全库构造点）**：

```
grep -cE "call +0x450dc0" data/status/_disasm_cache.txt   → 1
  44efb1: call 0x450dc0     ; 唯一调用点，在 UIGameFrm ctor（0x44EFA6 lea ecx,[esi+0xf40]）
```

`0x450dc0` 是 `UISceneMap` 的构造函数（#164 已确认它写 vtable `0x56B14C`、`0x56B140`、初始化 `+0x44C..+0x450`）。**除 UIGameFrm 外没有任何类构造 UISceneMap 实例**。

**`UISceneFrm` 构造函数 `0x4590d0` 实际做的事**（指令原文）：

```
4590ee  call 0x43dcd0            ; UIFrameWnd 基类 ctor（base_size=72=0x48）
4590f5  lea ecx,[esi+0xa4]       ; UIPushButton
45912c  lea ecx,[esi+0x13c]      ; UIPushButton
45915e  lea ecx,[esi+0x4cc]
45916e  lea ecx,[esi+0x624]
45917e  lea ecx,[esi+0x77c]
45918e  lea ecx,[esi+0x8d4]
45919e  lea ecx,[esi+0xa30]
4591b4  lea ecx,[esi+0xb88]
4591c4  lea ecx,[esi+0xc20]
```

- **没有** `lea ecx,[esi+0x48]` 后接 `call 0x450dc0` 的构造序列；`0x48` 起 1012B 从未被当作对象构造。
- `0x48` 区块的实际用法是原始字段（`InitGameUI` `0x4593c0`）：
  ```
  4593e0  lea ebx,[esi+0x50]
  4593e8  mov [esi+0x54],0
  4593ef  mov [ebx],0
  4593f5  mov [esi+0x58],0x320     ; 800
  4593fc  mov [esi+0x5c],0x258     ; 600
  ```
  即 `0x50..0x5C` 是一个 RECT（left/top/right/bottom），不是带 vptr 的对象起始。
- 解压语料里 `m_map` 的最大下标是 **964**（`grep m_map\[(\d+)\]` 扫描全部 `asm/pal3/decomp/UISceneFrm_*.json`，最大 964 < 1012），第 1012 字节之后从未被当作数组元素使用。

**结论**：假说①成立。`UISceneFrm` 的 `0x48` 区块在 PAL3 二进制里不是 `UISceneMap` 实例；`UISceneMap` 类型来自 PAL3A PDB 的成员声明（`data/pdb/pdb_export.json` 中 `UISceneFrm.m_map: UISceneMap@0x48`，PDB 侧 `UISceneMap=1208`），PAL3 版本已改版。

---

## 3. 假说②：`m_face@0x43C` 偏移标错 —— **否定**

若 `m_face` 实际在 `0x49C`（`0x48+1108`）或更后，构造函数里 `UISceneFace` 的子对象偏移就对不上：

- `UISceneFace`（size 1780 = 0x6F4，base UIWnd 68）已知成员：`m_hp@0x44`、`m_mp@0x138`、`m_face UIStatic[3]@0x22C`、`m_bk@0x3F4`、`m_clicktime@0x48C`…
- ctor 里以 `0x43C` 为基的子对象依次是 `+0x90(0x4CC)`、`+0x1E8(0x624)`、`+0x340(0x77C)`、`+0x498(0x8D4)`、`+0x5F4(0xA30)`，均落在 `UISceneFace` 内部（`0x43C+0x6F4=0xB30 < 0xCD8` 类尾），间距 0x158/0x15C 与 `UIStatic` 数组步长一致。
- 若把 `m_face` 挪到 `0x49C`，第一个子对象 `0x4CC` 就变成 `m_face+0x30`，与 `UISceneFace` 的成员布局（`m_hp@0x44`）不符，且 `m_face` 结束会到 `0xB90`，与 ctor 里 `0xB88` 的 UIPushButton 重叠。

**结论**：`m_face@0x43C` 与 ctor 子对象序列自洽，不是标错。

---

## 4. 假说③：`m_map` 后有空洞未建模 —— **否定**

若 `0x48` 真是 1108 宽的 `UISceneMap` 且 `m_face` 仍在 `0x43C`，两者必然重叠（`0x48+0x454=0x49C > 0x43C`）；若在两者之间补 96B 空洞把 `m_face` 推到 `0x49C`，则与 §3 的 ctor 子对象偏移冲突，且没有任何指令访问 `0x43C..0x49C` 这段（见 §5 扫描 0 命中）。

**结论**：空洞方案不成立。

---

## 5. 「UISceneMap 的 +0x44C..+0x454 在 UISceneFrm 实例上是否被访问」

即绝对偏移 `0x48+0x44C=0x494` 到 `0x49C`。

| 扫描 | 命令 | 命中 |
|---|---|---|
| 解压语料 `m_map` 下标 | `python3` 扫描全部 `asm/pal3/decomp/UISceneFrm_*.json` 的 `m_map[(\d+)]` | 最大下标 **964**；`>=1012` 的 **0** 条 |
| 反汇编 UISceneFrm 代码段 `0x4590D0..0x45A700` | 取该区间全部指令，匹配 `0x49[0-9a-f]\]` | **0** 条 |
| 解压语料 `m_face` 越界写法 | `this->m_face + N` 的 N 全部 < 0x6F4（例：HideAll 用 `+544/+545/+546` dword 下标 = `+0x880..0x888`） | 0 条越界 |

**回答**：`UISceneFrm` 实例上 **没有** 观察到 `+0x494..+0x49C` 的访问，0 命中。按卡面要求给下一步探针：

- **P-172-1**：若后续有人把 `m_map` 改回 `UISceneMap`，先查 `0x48` 处是否被写 vptr（`mov [esi+0x48],0x56b14c`），全库应 0；有则说明存在第二个构造路径。
- **P-172-2**：查 `UISceneFrm` 的所有虚函数（`0x45a490 Render` / `0x45a4f0 Update` / `0x45a600 OnMessage`）里有没有 `call [eax+0x48]` 形式的间接调用，用以判定 `0x48` 是否被当作对象首 dword（vptr）使用——当前扫描未见。
- **P-172-3**：若拿到 PAL3 版符号（非 PAL3A），直接核对 `UISceneFrm` 的成员表；当前 PDB 只有 PAL3A。

---

## 6. 判定：A（维持 `unsigned char[1012]` 解耦）

**理由**：
1. 二进制没有第二个 `UISceneMap` 构造点（`call 0x450dc0` 全库 1 次，在 UIGameFrm）；
2. `UISceneFrm` 的 `0x48` 区块被当 RECT/指针/按钮使用，不是对象；
3. `m_face@0x43C` 与 ctor 子对象序列自洽，B 假说被否；
4. 无空洞访问证据，C 假说被否。

**最小 diff 草案**：无（当前注解已是 `0x48 m_map unsigned char[1012]`，`source` 已写解耦说明；本卡零落地）。

**若将来要升级为 A 级类型**：需要 PAL3 版 PDB 或对 `0x48` 区块逐字段做访问普查（当前只做到「不是 UISceneMap 实例」），属新卡。

---

## 7. 给 lead 的一句话问句（若需裁）

> `UISceneFrm.m_map@0x48` 已证明不是 `UISceneMap` 实例（全库仅 UIGameFrm 构造、区块内是 RECT/指针/按钮原始字段），我按 A 案维持 `unsigned char[1012]` 解耦并记 B 级；是否同意就此收口，还是要求先拿 PAL3 版 PDB 再做字段级普查？
