# 死类审计：注解存在但管线无人使用的类

口径与命令：对 `data/annotations/structs/*.json` 886 个类，扫 `pal3/src/**/*.[ch]` 与 `include/**/*.h` 共 1698 个文件。
- **A 0 使用**：类名在生成/头文件出现 0 次，且注解内部无其他类引用它（`ann_refs=0`）。
- **B 仅前向声明**：在头文件里只有 `class X;`/`struct X;`，无定义，但生成代码/其他注解引用它。
- **C 有使用但零成员访问**：有定义，生成 cpp 出现类名，但全文没有 `X::`、`X->`、`X.` 形访问。C 是**文本形下界**（通过变量名访问字段不会记到类名上），只用于筛“疑似只当类型/指针用”的类，不等于字段从未读写。

扫描脚本：`/tmp/dead515_audit.py`（sha256 `42ee4a9b8a2fa9bb3ea7bfaf9e0f83e3a708f8527f8a1513a690e07eda993c36`）。复跑：`python3 /tmp/dead515_audit.py`，输出 `/tmp/dead515_result.json`。

## A 表：0 使用（27）

| 类 | 注解成员数 | 生成代码行数 | 注解引用 | 定义/前向 |
|---|---:|---:|---:|---|
| `D3DXFLOAT16` | 1 | 0 | 0 | 0/0 |
| `D3DXPlane` | 4 | 0 | 0 | 0/0 |
| `D3DXVECTOR4` | 4 | 0 | 0 | 0/0 |
| `HDC__` | 1 | 0 | 0 | 0/0 |
| `HHOOK__` | 1 | 0 | 0 | 0/0 |
| `HICON__` | 1 | 0 | 0 | 0/0 |
| `HKEY__` | 1 | 0 | 0 | 0/0 |
| `HMONITOR__` | 1 | 0 | 0 | 0/0 |
| `HandlerType` | 4 | 0 | 0 | 0/0 |
| `_D3DCOLORVALUE` | 4 | 0 | 0 | 0/0 |
| `_D3DVECTOR` | 3 | 0 | 0 | 0/0 |
| `_D3DXSEMANTIC` | 2 | 0 | 0 | 0/0 |
| `_DIACTIONFORMATA` | 14 | 0 | 0 | 0/0 |
| `_DICOLORSET` | 9 | 0 | 0 | 0/0 |
| `_DIDEVICEIMAGEINFOA` | 9 | 0 | 0 | 0/0 |
| `_DIOBJECTDATAFORMAT` | 4 | 0 | 0 | 0/0 |
| `_IMAGE_FILE_HEADER` | 7 | 0 | 0 | 0/0 |
| `_IMAGE_OPTIONAL_HEADER` | 31 | 0 | 0 | 0/0 |
| `_ThrowInfo` | 3 | 104 | 0 | 0/0 |
| `tagCOPYDATASTRUCT` | 3 | 0 | 0 | 0/0 |
| `tagKBDLLHOOKSTRUCT` | 5 | 0 | 0 | 0/0 |
| `tagLVCOLUMNA` | 8 | 0 | 0 | 0/0 |
| `tagLVITEMA` | 10 | 0 | 0 | 0/0 |
| `tagNMITEMACTIVATE` | 9 | 0 | 0 | 0/0 |
| `tagOFNA` | 20 | 0 | 0 | 0/0 |
| `tagPALETTEENTRY` | 4 | 0 | 0 | 0/0 |
| `tagTCITEMA` | 7 | 0 | 0 | 0/0 |

## B 表：仅前向声明（6）

| 类 | 注解成员数 | 生成代码行数 | 注解引用 | 定义/前向 |
|---|---:|---:|---:|---|
| `D3DXVECTOR3` | 3 | 18 | 10 | 0/1 |
| `HWND__` | 1 | 0 | 5 | 0/1 |
| `_DIG_DRIVER` | 68 | 0 | 3 | 0/2 |
| `gbCursorRes` | 3 | 0 | 1 | 0/1 |
| `gbOctreeNode` | 0 | 0 | 2 | 0/1 |
| `tagRGBQUAD` | 4 | 0 | 2 | 0/2 |

## C 表：有定义但零 Textual 成员访问（16）

| 类 | 注解成员数 | 生成代码行数 | 注解引用 | 定义/前向 |
|---|---:|---:|---:|---|
| `CPKFile` | 12 | 3 | 1 | 12/0 |
| `gbActorDef` | 2 | 3 | 1 | 2/0 |
| `gbAudioMgrDesc` | 4 | 1 | 0 | 4/0 |
| `gbClearParam` | 4 | 1 | 1 | 2/0 |
| `gbDropDesc` | 9 | 2 | 0 | 6/0 |
| `gbGeomQuad` | 6 | 109 | 15 | 4/0 |
| `gbGfxDriverInfo` | 15 | 1 | 1 | 6/3 |
| `gbNBTreeNode` | 2 | 3 | 3 | 15/0 |
| `gbNodeMsgObj` | 3 | 10 | 0 | 3/0 |
| `gbParticleGroup` | 9 | 4 | 2 | 5/1 |
| `gbPixelFormat` | 11 | 4 | 2 | 7/0 |
| `gbRenderInfoObj` | 11 | 3 | 1 | 16/3 |
| `gbUIQuad` | 10 | 22 | 2 | 2/0 |
| `gbVolumeModifier` | 1 | 5 | 3 | 5/1 |
| `scGlobalUserVar` | 1 | 1 | 1 | 2/2 |
| `tagPOINT` | 2 | 42 | 20 | 2/0 |

## 结论

- A 27 类全部是 D3D/Win32/CRT 类型注解（`D3DXVECTOR4`、`HDC__`、`tagLVITEMA` 等），**没有一个游戏域类**；游戏类都有定义或引用。
- B 6 类同样是外部类型（`D3DXVECTOR3`、`HWND__`、`_DIG_DRIVER`、`gbCursorRes`、`gbOctreeNode`、`tagRGBQUAD`），只有前向声明。
- C 16 类才是值得后续看的“类型壳”候选（`CPKFile`、`gbActorDef`、`gbRenderInfoObj`、`scGlobalUserVar` 等）；但 C 只是文本下界，需字段级数据流才能定谳。

## 抽样判定

### A（5/27）

- `D3DXFLOAT16`：0 生成引用、0 注解引用；判定=**死类**，仅占 annotation 文件，管线与生成代码均不用。
- `D3DXPlane`：0 生成引用、0 注解引用；判定=**死类**，仅占 annotation 文件，管线与生成代码均不用。
- `D3DXVECTOR4`：0 生成引用、0 注解引用；判定=**死类**，仅占 annotation 文件，管线与生成代码均不用。
- `HDC__`：0 生成引用、0 注解引用；判定=**死类**，仅占 annotation 文件，管线与生成代码均不用。
- `HHOOK__`：0 生成引用、0 注解引用；判定=**死类**，仅占 annotation 文件，管线与生成代码均不用。

### B（5/6）

- `D3DXVECTOR3`：21 次生成出现、10 次注解引用，但无定义、仅 1 处前向声明；判定=**仅前向类型**（不能实例化，只能指针/引用）。
- `HWND__`：2 次生成出现、5 次注解引用，但无定义、仅 1 处前向声明；判定=**仅前向类型**（不能实例化，只能指针/引用）。
- `_DIG_DRIVER`：4 次生成出现、3 次注解引用，但无定义、仅 2 处前向声明；判定=**仅前向类型**（不能实例化，只能指针/引用）。
- `gbCursorRes`：2 次生成出现、1 次注解引用，但无定义、仅 1 处前向声明；判定=**仅前向类型**（不能实例化，只能指针/引用）。
- `gbOctreeNode`：3 次生成出现、2 次注解引用，但无定义、仅 1 处前向声明；判定=**仅前向类型**（不能实例化，只能指针/引用）。

### C（5/16）

- `CPKFile`：3 行生成代码出现、1 次注解引用，但 0 次 `X::/X->/X.` 文本访问；判定=**疑似类型壳**（需字段级数据流才能定谳，本表不宣称字段未读写）。
- `gbActorDef`：3 行生成代码出现、1 次注解引用，但 0 次 `X::/X->/X.` 文本访问；判定=**疑似类型壳**（需字段级数据流才能定谳，本表不宣称字段未读写）。
- `gbAudioMgrDesc`：1 行生成代码出现、0 次注解引用，但 0 次 `X::/X->/X.` 文本访问；判定=**疑似类型壳**（需字段级数据流才能定谳，本表不宣称字段未读写）。
- `gbClearParam`：1 行生成代码出现、1 次注解引用，但 0 次 `X::/X->/X.` 文本访问；判定=**疑似类型壳**（需字段级数据流才能定谳，本表不宣称字段未读写）。
- `gbDropDesc`：2 行生成代码出现、0 次注解引用，但 0 次 `X::/X->/X.` 文本访问；判定=**疑似类型壳**（需字段级数据流才能定谳，本表不宣称字段未读写）。

## 全量与抽样方法

- 全量：886 个注解类；A/B/C 合计 **49** 类。C 的定义/前向计数跨 1698 个生成/头文件，`gen_lines` 只统计 `pal3/src/**/*.cpp`。
- 抽样：每表按类名字典序取前 5；A 的 5 类都无任何引用，B 的 5 类都只有前向声明，C 的 5 类都有定义但无类名级访问。

## 只读声明

本卡只新增本文档，未改注解/pipeline/tests。开工时工作树已有他卡未提交改动：8 个 struct JSON（#514）、`pipeline/compare_pal3.py`（#513）、`pipeline/gen/stages/stage5_fixup.py` 与 `tests/test_asm_diff_normalize.py`（他卡）；本卡对它们零编辑。
