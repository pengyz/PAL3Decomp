# 身份探针：UISceneMap 尺寸（P-USM）——访问点 + 对象来源双向取证（零落地）

> 本卡只做 **UISceneMap** 一条（#161 表候选 3，探针编号 **P-USM**），不做 CG_UI.m_pHP。
> 回读 #161 对应行：`docs/audit/2026-12-01-size-candidates-decisions.md`（本机现读 **85 行**，sha256 `74b32c1873e02ba634646295cc66f6fe187de924bbd68f3783304b605713c01d`，mtime 2026-11-30 03:41:24），表行 `:12` 候选 3 原文为「UISceneMap `binary_size` / 当前 1012 / 候选 1208 / A+B / … `2026-12-01-cgui-scenemap-gap.md:89,:92,:114,:130,:134` / 先裁 identity 归属 / 需补证据」。
> 版本说明：对影复核引用的 #161 终版是「81 行、`ed4c552c7f1a353a…`」。我在本机 `docs/audit/` 下按文件名与 sha 搜过，**盘上只有 85 行/`74b32c…` 这一份**（`git status` 显示它是未跟踪新文件；该目录无 81 行同名件，也没有 `ed4c552c` 前缀的文件）。两版在候选 3 这行文字一致（当前 1012 / 候选 1208 / A+B / 需补证据 / P-USM），故本卡引用的锚点按盘上实况取 `74b32c…`；若以 81 行件为准，行号需整体按那份重定位，本卡引用的表内容不变。

## 0. 定谳

**直证成立：UISceneMap = 1108 = 0x454（不是 1012，也不是 1208）。**

- A 级：`UIGameFrm` 构造函数把本类当内嵌成员构造，`0x44EFA6 lea ecx,[esi+0xf40]` → `0x44EFB1 call 0x450dc0`，紧接着 `0x44EFB6 lea ecx,[esi+0x1394]` 构造下一成员 ⇒ 槽宽 `0x1394-0xF40 = 0x454 = 1108`，这就是该类的 sizeof 上界与内嵌占位。
- A 级：本类构造函数在 `0x450E59 mov [esi],0x56b14c`（主 vtable）与 `0x450E5F mov [esi+0x48],0x56b140`（次基 vtable）写表；`0x450E6D mov [esi+0x448],0` 初始化最后一个字段。
- A 级：本类方法 `0x451235 mov [esi+0x44c],0`、`0x45123F mov [esi+0x450],0`、`0x451255 mov eax,[esi+0x448]`，访问上界到 `0x450+4=0x454`，**恰好等于槽宽**——不是「越界」，而是对象正好 1108B。
- 旁证：`UIGameFrm.json` 的 `0xf40` 成员现为 `unsigned char[1108]`，宽度与 ctor 内嵌占位一致（名字 `m_SceneMap`）。

> 结论一句话：`UISceneMap` 的真 sizeof 是 **1108（0x454）**；1012 太小、1208 太大，两者都被这一个内嵌槽宽同时否掉。

## 1. 机器码原文（A 级）

### 1.1 对象来源：UIGameFrm 内嵌槽

```
  44efa6:	8d 8e 40 0f 00 00    	lea    ecx,[esi+0xf40]        ; this = &UIGameFrm.m_SceneMap
  44efac:	c6 44 24 14 04       	mov    BYTE PTR [esp+0x14],0x4 ; 异常状态=子对象 4
  44efb1:	e8 0a 1e 00 00       	call   0x450dc0               ; UISceneMap::ctor
  44efb6:	8d 8e 94 13 00 00    	lea    ecx,[esi+0x1394]       ; 下一成员 m_pDialog
  44efc1:	e8 ca bb ff ff       	call   0x44ab90
```

`0x1394 - 0xF40 = 0x454 = 1108`，且 `UIGameFrm.json` 该槽是 `unsigned char[1108]`。

### 1.2 写表与初始化（ctor 0x450DC0）

```
  450ddd:	e8 8e ad fe ff       	call   0x43bb70               ; 基类 ctor
  450dea:	c7 46 4c 00 00 00 00 	mov    DWORD PTR [esi+0x4c],0x0
  450df1:	c7 46 48 c0 a9 56 00 	mov    DWORD PTR [esi+0x48],0x56a9c0
  450df8:	8d 4e 50             	lea    ecx,[esi+0x50]          ; 子对象链 0x50/0x110/0x1b4/0x250/0x2b8/0x350
  450e00:	e8 5b 41 ff ff       	call   0x444f60
  450e10:	e8 4b 93 fe ff       	call   0x43a160
  450e20:	e8 5b 25 ff ff       	call   0x443380
  450e30:	e8 9b 21 00 00       	call   0x452fd0
  450e40:	e8 9b 14 ff ff       	call   0x4422e0               ; UIFrameContainer
  450e50:	e8 9b e9 fe ff       	call   0x43f7f0
  450e59:	c7 06 4c b1 56 00    	mov    DWORD PTR [esi],0x56b14c ; 主 vtable
  450e5f:	c7 46 48 40 b1 56 00 	mov    DWORD PTR [esi+0x48],0x56b140
  450e6d:	c7 86 48 04 00 00 00 	mov    DWORD PTR [esi+0x448],0x0 ; 最后初始化字段
```

### 1.3 对象的使用上界（本类方法）

```
  451235:	c7 86 4c 04 00 00 00 	mov    DWORD PTR [esi+0x44c],0x0
  45123f:	c7 86 50 04 00 00 00 	mov    DWORD PTR [esi+0x450],0x0
  451255:	8b 86 48 04 00 00    	mov    eax,DWORD PTR [esi+0x448]
```

`0x450+4 = 0x454`，与 1.1 的槽宽严格闭合。

## 2. 归属推理（三向核对，满足两项）

| 核对向 | 证据 | 结论 |
|---|---|---|
| **分配点/内嵌尺寸** | UIGameFrm ctor 的 `lea [esi+0xf40]` → `call 0x450dc0` → 下一成员 `[esi+0x1394]` | 该对象 1108B |
| **vtable 拥有者** | ctor `0x450E59` 写主表 `0x56B14C`、`0x450E5F` 写次表 `0x56B140`；全库只有这两个写点（`grep 56B14C` 命中 2 条，均在 0x450E59/0x450ED1 的 ctor/dtor 链） | 该 ctor 就是 `0x56B14C` 的拥有者 |
| **字段访问范围** | 方法 `0x451235/0x45123F/0x451255` 访问到 +0x450，正好停在 0x454 | 与 1108 一致 |

三项全中，故不是「偏移吻合」的巧合。

## 3. 与旧结论的冲突与裁决

| 旧结论 | 出处 | 被什么推翻 |
|---|---|---|
| UISceneMap = **1012**（当前注解） | `UISceneMap.json` `binary_size=1012`；`2026-11-30-uiscenemap-verify.md:3` 记「证据不足·暂不改」 | 本卡 §1.1：内嵌槽 0x454=1108 > 1012，1012 装不下 0x448/0x44C/0x450 三个字段；#139 的 A 级写点已先给出 ≥1108 下界 |
| UISceneMap = **1208**（PDB / #139 候选） | `2026-12-01-cgui-scenemap-gap.md:130,:134`；#161 候选 3 把 1208 列为候选 | 本卡 §1.1：内嵌槽只有 1108；若类型是 1208，`UIGameFrm` 的下一成员会被压到 `0xF40+0x4B8=0x13F8`，与实测的 `0x1394` 冲突。**1208 是 PAL3A 的 PDB 值，不是 PAL3 的 sizeof。** |
| `0x44FFE0` 是 UISceneMap ctor | `function_identity.json` 记 `0x44FFE0 UISceneMap ctor` | 该函数 `0x450012 mov [esi],0x56b0b4` 后只写到 `+0x4C`（`0x450018` 写 +0x48、`0x45003c` 写 +0x8），对象最多 ~0x50B，与 1108 差一个量级 ⇒ 它是另一个小类（表 `0x56B0B4`），identity 归属需另裁，不能当 UISceneMap 尺寸见证 |
| #139 的「1208 或 232 二选一」 | `2026-12-01-cgui-scenemap-gap.md:130` | 本卡把第三个值 1108 钉死：既非 1208，也非 232（232=0xE8 是 `0x44FFE0` 那个小类的 new 尺寸，与 UIGameFrm 槽宽无关） |

## 4. 0 命中检查（CG_UI 侧）

`CG_UI` 类内对 `+0x4EB0` 的构造/访问仍为 0（`CG_UI.json` methods 为空；#136 §1.4 已扫 9+8 条全落 CCBUIPanel/CCBRoleState/PropUI/CIniFile）。本卡不重复该扫描，只记录：`CG_UI.m_SceneMap` 的类型应随本卡结论改为 `UISceneMap`（1108），但其自身的构造点仍无 A 级见证，是 **另一个未决项**（不属本卡）。

## 5. 下一步 3 条探针

1. **P-USM-1 类型落点**：读 `data/annotations/structs/UISceneMap.json` 的 `known_members`，确认 `0x3f0 m_state` 之后到 0x454 的 0x64 区域该由哪些字段填充；期望：现有成员偏移全部 ≤0x44C，且能解释 0x448/0x44C/0x450 三个 dword。
2. **P-USM-2 身份旁证**：读 `asm/pal3/decomp/UISceneMap*.json` 的 `Init`/`LoadCompass`（0x450DC0 段），找对 `m_mapbk/m_compass/m_icons` 的访问，确认 ctor 的子对象链（0x50/0x110/0x1b4/0x250/0x2b8/0x350）与现有成员名一一对应；期望：6 个子对象能对上 6 个成员。
3. **P-USM-3 小类身份**：读 `0x44FFE0` 的调用点（谁 `new` 它、`push` 多少），确认它是 UISceneBase 还是别的类；期望：`push 0x?` 的尺寸与 `0x44FFE0` 的写点范围闭合，从而把它从 `UISceneMap` 名下摘掉。

## 6. 零落地与复现

```bash
# 对象来源
grep -nE 'lea +ecx,\[esi\+0xf40\]|call +0x450dc0|lea +ecx,\[esi\+0x1394\]' data/status/_disasm_cache.txt
# → 104836/104838/104839
# 写表
grep -nE '56b14c|56b140' data/status/_disasm_cache.txt
# → 107578/107623（ctor/dtor 链，仅此两处）
# 使用上界
grep -nE '451235:|45123f:|451255:' data/status/_disasm_cache.txt
# → 107899/107901/107906
```

- 未改任何注解、未跑 apply/export/codegen/probe/match、未 rebaseline；`git status --porcelain data/annotations/` 只有旁观项（ScriptSystemData.json / UIButton.json）。
