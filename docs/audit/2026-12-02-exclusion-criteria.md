# 非游戏逻辑排除列表：二进制判据包（零落地）

> 卡：#181 · 2026-12-02 · 只产本文件 + `data/status/exclusion_criteria_20261202.json`
> 结论：**20 条抽样里 13 条仅凭「段 + import 表 + 体形态」即可定性（13/20 = 65%），7 条必须靠注解 reason/名或人工（35%）**；反证「这是游戏逻辑」在本仓规模下不可行（见 §5），排除表只能走白名单正判据。

## 1 现场与范围

```text
ps aux | grep -E 'cli.py|idat|compare_pal3'  →  pipeline/cli.py match + compare_pal3.py 正在跑（他人启动，10:41）
git status --porcelain data/annotations | wc -l →  9 行：8 个既存 M（globals/CEffGroupNode/CEffObj/EffBinkNode/MagicUI/ParticleVisNode/RenderTargetNode/UI3DModelNode/UICursor）+ 1 个 ?? archive/
skip_functions.json     1909 条（sha256 adc11792…）
declaration_only        128 条（structs/*.json methods 里 declaration_only=true）
function_identity       3501 行，其中 3483 行带 size；但 skip 列表只有 64 条能在 identity 里找到 ⇒ 96.6% 的 skip 条目没有权威 size
```

**本卡不写仓库注解、不跑 apply/export/codegen/probe/match**（上面 match 是他人进程）。所有抽取、扫描、分类脚本都在 `/tmp`（复跑命令见 §8）。

## 2 五类可判定特征（判据 + 反例 + 误判后果）

| # | 类 | 可判定特征（机械） | 反例（会误判） | 误判后果 |
|---|---|---|---|---|
| ① | CRT / 编译器运行时 | 体落在 `.text`；无 IAT 引用；体形为大函数/尾跳/`__chkstk`；名 `sub_`/`crt_`/`unknown_libname_` | 游戏侧自写的大函数同样无 IAT、同形；CRT 函数被 relink 后地址已换 | 多发射 CRT 符号 ⇒ 与 libc 重定义；少发射 ⇒ 链接缺符号 |
| ② | Win32 / DX / D3DX | 体内出现 `call/jmp dword ptr [0x56a0xx]`（IAT 槽），或 `jmp` 到只做 IAT 跳转的 thunk | 游戏封装层（wrapper）与 thunk 同形；运行时 patch 导入 | 把真实游戏方法当外部 API 排除 |
| ③ | Miles / Bink | IAT 命中 + DLL 名（`mss32.dll`/`binkw32.dll`）与专有导出名 | 静态链接或改名导出 | 同上；或把 Miles 当游戏逻辑发射 |
| ④ | 第三方库 | 段分布（自有 `.text` 连续块）+ PDB 无对应类名 + 导出名风格 | 自研共享库外观完全一致（本仓 `gbVisNode`/`gbGeomNode` 就是引擎导入） | 排除依据写成「第三方」但实际是引擎契约 ⇒ SoT 归类错 |
| ⑤ | 紧贴 CRT 的编译器产物 | `jmp` 单条转发；`sub ecx,N; jmp target`（adjustor）；deleting dtor（`call operator delete` + `ret 4`）；只写 vptr + `ret` 的空 ctor；`nop`/`int 3` 对齐 | 手写的小转发函数、手写虚表调整器、只做 vptr 初始化的游戏 ctor | 少发射伴生 ⇒ 删除/虚分派路径错；多发射 ⇒ 重复符号 |

**关键限制**：①②③④ 的判定都依赖「IAT / DLL / PDB」这些**外部表**，不是纯字节；⑤ 才是纯体形。所以「只看字节」实际只能是「字节 + PE 导入表 + 注解里已存在的 reason」。

## 3 20 条抽查（skip 10 + declaration_only 10）

抽样方式：skip 列表按地址排序后取下标 `0,190,…,1710`（10 条）；declaration_only 按文件名排序后取 `3,15,…,111`（10 条）。
`size` 列：identity 有权威 size 的用原值，否则给体扫描估算（到 ret + 对齐填充为止），标 `~`。

| # | 来源 | VA | 当前名 | 段 | IAT 命中 | size | 首指令 | 尾指令 | 应落类别 | 仅字节可判 | 判错后果 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | skip | `0x00401070` | `sub_401070` | .text | — | ~500 | `sub    esp,0x8` | `jmp    0x401247` | CRT_RUNTIME | 否 | 多发射 CRT 符号 ⇒ 与 libc 重定义冲突 |
| 2 | skip | `0x00420250` | `sub_420250` | .text | — | ~20 | `mov    eax,ecx` | `ret    ` | CRT_RUNTIME | 否 | 少发射游戏 getter ⇒ 链接缺符号 |
| 3 | skip | `0x0044eb70` | `UISceneMap::_nearby_44eb70` | .text | — | ~5 | `jmp    0x44eb80` | `jmp    0x44eb80` | COMPILER_PRODUCT | 是 | 把一个游戏转发函数当 thunk 跳过 |
| 4 | skip | `0x004b4670` | `RenderTarget::_nearby_4b4670` | .text | — | ~5 | `jmp    0x4b4680` | `jmp    0x4b4680` | COMPILER_PRODUCT | 是 | 同上 |
| 5 | skip | `0x004cd9f0` | `sub_4CD9F0` | .text | — | 8 | `sub    ecx,0xc` | `jmp    0x4cbfc0` | COMPILER_PRODUCT | 是 | 少发射虚表调整器 ⇒ 多继承调用错位 |
| 6 | skip | `0x00506340` | `sub_506340` | .text | — | ~48 | `mov    eax,DWORD PTR [ecx+0x68fd0]` | `jmp    0x506372` | UNKNOWN | 否 | 错判成 thunk 跳过 ⇒ 少发射 getter |
| 7 | skip | `0x00534d50` | `unknown_libname_500` | .text | — | ~25 | `mov    cl,BYTE PTR ds:0x189598e` | `jmp    0x534d70` | UNKNOWN | 否 | 错判类别 ⇒ 排除依据写错 |
| 8 | skip | `0x005432ce` | `crt_sub_005432CE` | .text | — | ~13 | `push   0x1` | `jmp    DWORD PTR ds:0x60913c` | CRT_RUNTIME | 否 | 把游戏调用当 CRT |
| 9 | skip | `0x0054e2de` | `sub_54E2DE` | .text | — | ~2563 | `push   ebp` | `ret    0x1c` | CRT_RUNTIME | 否 | 少发射真实函数 |
| 10 | skip | `0x00556bf2` | `__output` | .text | — | ~44 | `push   ebp` | `jmp    0x556c26` | CRT_RUNTIME | 否 | 同上 |
| 11 | decl | `0x00401030` | `~AStarPathFinder` | .text | — | 30 | `push   esi` | `ret    0x4` | COMPILER_PRODUCT | 是 | 少发射析构伴生 ⇒ 删除路径错 |
| 12 | decl | `0x004c88b0` | `_todo_88B0` | .text | — | 8 | `sub    ecx,0xc` | `jmp    0x4c7150` | COMPILER_PRODUCT | 是 | 虚表调整错位 |
| 13 | decl | `0x0054211a` | `VisUpdate` | .text | ?Update@gbVisNode@@UAEXXZ | 6 | `jmp    DWORD PTR ds:0x56a3ac` | `jmp    DWORD PTR ds:0x56a3ac` | EXT_ENGINE | 是 | 把真实游戏方法当插件接口 |
| 14 | decl | `0x0054209c` | `WeatherEffectNode_adjthunk8` | .text | ?RenderShadowVolume@gbGeomNode@@UAEXPAUgbRenderInfoObj@@@Z | 6 | `jmp    DWORD PTR ds:0x56a5c8` | `jmp    DWORD PTR ds:0x56a5c8` | EXT_ENGINE | 是 | 同上 |
| 15 | decl | `0x0041cbc0` | `_nearby_41cbc0` | .text | — | 7 | `mov    DWORD PTR [ecx],0x56a9c0` | `ret    ` | COMPILER_PRODUCT | 是 | 少发射 ctor 伴生 |
| 16 | decl | `0x004c34b0` | `~EffCallBackNode` | .text | — | 30 | `push   esi` | `ret    0x4` | COMPILER_PRODUCT | 是 | 同上 |
| 17 | decl | `0x004cda00` | `dtor_thunk` | .text | — | 8 | `sub    ecx,0xc` | `jmp    0x4cb4a0` | COMPILER_PRODUCT | 是 | 同上 |
| 18 | decl | `0x0051a390` | `~CCBItemWindow` | .text | — | 30 | `push   esi` | `ret    0x4` | COMPILER_PRODUCT | 是 | 同上 |
| 19 | decl | `0x00446200` | `~CCBUIPanel` | .text | — | 188 | `push   0xffffffff` | `ret    ` | COMPILER_PRODUCT | 是 | 少发射 SEH 析构 |
| 20 | decl | `0x005420ea` | `TextureLib_adjthunk_20EA` | .text | ?Reset@gbParticleEffect@@UAEXM@Z | 6 | `jmp    DWORD PTR ds:0x56a278` | `jmp    DWORD PTR ds:0x56a278` | EXT_ENGINE | 是 | 同上 |

### 3.1 逐条判据（摘要）

- **1. `0x00401070` sub_401070**（CRT_RUNTIME，需人工）：reason=crt_init + 5 段首尾(FPU 初始化, 198 条指令)；反例：名与 reason 来自注解; 体形本身与普通大函数同形。
- **2. `0x00420250` sub_420250**（CRT_RUNTIME，需人工）：reason=between_std_methods + 体 mov eax,ecx;ret；反例：同名同形可出现在游戏类(返回 this 的 getter)。
- **3. `0x0044eb70` UISceneMap::_nearby_44eb70**（COMPILER_PRODUCT，字节可判）：体=jmp 0x44eb80 单条无回边；反例：手写跳转小函数同形。
- **4. `0x004b4670` RenderTarget::_nearby_4b4670**（COMPILER_PRODUCT，字节可判）：体=jmp 0x4b4680 单条；反例：同上。
- **5. `0x004cd9f0` sub_4CD9F0**（COMPILER_PRODUCT，字节可判）：体=sub ecx,0xc;jmp 0x4cbfc0(MSVC adjustor thunk 标准形)；反例：非 MSVC 编译的手写调整器。
- **6. `0x00506340` sub_506340**（UNKNOWN，需人工）：体=mov eax,[ecx+0x68fd0];jmp(尾调用 getter, 目标偏移 0x68fd0 远超 UIWnd 族尺寸)；反例：归属类未知: 可能是引擎大对象 getter。
- **7. `0x00534d50` unknown_libname_500**（UNKNOWN，需人工）：体=mov cl,ds:0x189598e; jmp 0x534d70(读 .rsrc 段字节后尾跳)；反例：名 unknown_libname 但体形不稳定。
- **8. `0x005432ce` crt_sub_005432CE**（CRT_RUNTIME，需人工）：体=push 1;jmp ds:0x60913c(经函数指针尾跳)；反例：0x60913c 是指针槽, 目标未解析。
- **9. `0x0054e2de` sub_54E2DE**（CRT_RUNTIME，需人工）：体 2563B / 596 条指令, ret 0x1c(大函数, 无 IAT 命中)；反例：大函数体形与游戏函数同形。
- **10. `0x00556bf2` __output**（CRT_RUNTIME，需人工）：体=push ebp;...;jmp 0x556c26(尾跳)；反例：尾跳形普遍。
- **11. `0x00401030` ~AStarPathFinder**（COMPILER_PRODUCT，字节可判）：deleting dtor 形: call operator delete(0x55353b)+ret 4；反例：游戏函数若同样以 delete+ret4 结尾。
- **12. `0x004c88b0` _todo_88B0**（COMPILER_PRODUCT，字节可判）：sub ecx,0xc;jmp 0x4c7150；反例：手写调整器。
- **13. `0x0054211a` VisUpdate**（EXT_ENGINE，字节可判）：体=jmp DWORD PTR ds:0x56a3ac, IAT 符号 ?Update@gbVisNode@@UAEXXZ；反例：IAT 槽可被运行时 patch(导入转发)。
- **14. `0x0054209c` WeatherEffectNode_adjthunk8**（EXT_ENGINE，字节可判）：jmp DWORD PTR ds:0x56a5c8, IAT=?RenderShadowVolume@gbGeomNode@@；反例：同上。
- **15. `0x0041cbc0` _nearby_41cbc0**（COMPILER_PRODUCT，字节可判）：体=mov [ecx],0x56a9c0;ret(vptr 写入后直接返回, 空 ctor 形)；反例：手写 vptr 初始化函数。
- **16. `0x004c34b0` ~EffCallBackNode**（COMPILER_PRODUCT，字节可判）：deleting dtor 形 call operator delete+ret 4；反例：同上反例。
- **17. `0x004cda00` dtor_thunk**（COMPILER_PRODUCT，字节可判）：sub ecx,0xc;jmp 0x4cb4a0；反例：手写调整器。
- **18. `0x0051a390` ~CCBItemWindow**（COMPILER_PRODUCT，字节可判）：deleting dtor 形 call operator delete+ret 4；反例：同上。
- **19. `0x00446200` ~CCBUIPanel**（COMPILER_PRODUCT，字节可判）：SEH dtor 形: push 0xffffffff; __EH_prolog; call operator delete; ret；反例：带 SEH 的游戏函数。
- **20. `0x005420ea` TextureLib_adjthunk_20EA**（EXT_ENGINE，字节可判）：jmp DWORD PTR ds:0x56a278, IAT=?Reset@gbParticleEffect@@UAEXM@Z；反例：同上。

## 4 量化：仅凭字节能判多少

> **本节的汇总数由 `data/status/exclusion_criteria_20261202.json` 聚合生成，禁止手改。** 复核用：
>
> ```bash
> python3 -c "import json,collections;d=json.load(open('data/status/exclusion_criteria_20261202.json'));r=d['samples'];print(collections.Counter(x['category'] for x in r));print('auto',sum(x['byte_only_decidable'] for x in r),'skip',sum(x['byte_only_decidable'] for x in r if x['source']=='skip_functions'),'decl',sum(x['byte_only_decidable'] for x in r if x['source']=='declaration_only'))"
> ```

- 20 条里 **13 条**仅凭「段 + IAT + 体形」可定性（**13/20 = 65%**）；**7 条必须人工**（35%）。
- 分侧：skip 10 条中 **3 条（30%）**可判、7 条人工；declaration_only 10 条 **10/10** 可判。等式：**13 = 3 + 10**。
- **五类分布（按 §3 表逐行数，由 JSON 聚合）**：`CRT_RUNTIME 5`、`COMPILER_PRODUCT 10`、`EXT_ENGINE 3`、`UNKNOWN 2`、`EXT_API 0`、`GAME_LOGIC 0`，5+10+3+2=20。
  - `UNKNOWN 2` 是 **`0x00506340`**（`mov eax,[ecx+0x68fd0];jmp`，尾调用 getter 归属类未知）与 **`0x00534d50`**（`mov cl,ds:0x189598e;jmp`）——现有判据判不出类，不硬塞进别的类；这意味着「仅凭字节可定性」的分母还要再减 2（见 §5）。
  - `EXT_API 0` / `GAME_LOGIC 0` 是**结构性缺席**：`skip_functions` 与 `declaration_only` 只登记「决定不发射/只声明」的实体，游戏自有函数与 Win32/DX API 按设计不进这两个列表 ⇒ 这两个列表无法提供第 ②④ 类样本，判据包对它们的覆盖只能另取自 `function_identity` 全量（lead 已定：本卡不补，等 #180 出 SoT 模型后另开小卡）。
- **不能外推成全表**：n=20；skip 侧可判率 30%，与全表 reason 分布（919 `crt_runtime`、239 `compiler_thunk`、164 `between_std_methods`…）不一致，说明抽样对体形不稳定的桶抽得偏多。
- 全表层面：`reason` 属机械类的 1890/1909（99.0%），但 `skip_reason=awaiting_signature` 仍有 **1059 条（55.5%）**——这批「机械类」是**注解判的，不是字节验的**。
- identity 覆盖：skip 1909 条中只有 **64 条**能在 `function_identity` 找到 size ⇒ 纯字节方案必须先补 size 源；identity 的 `va/size/ann_class/ann_kind/owners/flags` 已现成可用。

## 5 反证成本：为什么排除表只能白名单

要把一条实体判成「游戏自有」，需要 ≥1 条 A 级证据：vtable 写者（`mov [obj], offset vtbl`）、类成员访问（`[this+off]` 且 off 落在该类 size 内）、字符串引用、或来自已标注游戏方法的调用。实测这四条的可得性：

| 证据形态 | 1909 条 skip 中可得 | 含义 |
|---|---|---|
| `.rdata` dword 引用（vtable 槽候选） | **72**（3.8%） | 只有 72 条能靠「被表引用」反推是类方法 |
| 任意调用者（`.text` 里 call/jmp 到它） | **847**（44.4%） | 一半以上没有任何直接调用者 |
| 调用者本身有 `ann_class` | **13**（0.7%） | 反证链几乎立刻断在「调用者是谁」 |
| 完全无调用者 | **1062**（55.6%） | 只能靠它自身体形 |

**成本估算**：一条实体做完整反证 ≈ 3 次交叉引用（写表点、成员访问、调用者归属）+ 1 次类归属核对 ≈ 5–10 分钟人工。1909+128=2037 条 ⇒ **170–340 小时**，且 55.6% 连调用者都没有、反证链无法起步。**UNKNOWN 2 条的连带影响**：这 2 条（`0x00506340`/`0x00534d50`）连「属于哪类」都判不出，说明「仅凭字节可判」的 13/20 已是乐观上界；把 2 条 UNKNOWN 计入后，真正能自动定性的比例是 **13/20（其中 2 条仍需人工补类）**，稳定可自动的只有 11 条（55%）。

**结论：全量反证不可行，排除表必须是「白名单式正判据」**——只登记「已证明可排除」的实体，未登记的一律按游戏逻辑处理。

## 6 排除列表最小字段集

```json
{
  "entity_key": "0x00401070",
  "category": "CRT_RUNTIME | EXT_API | EXT_ENGINE | COMPILER_PRODUCT | GAME_LOGIC",
  "basis_type": "import | section | shape | pdb | manual",
  "evidence": ["asm/pal3/function_identity.json#rows[va=0x401070]", "…"],
  "confidence": "A | B",
  "who": "拆骨", "when": "2026-12-02",
  "review_by": "对影"
}
```

**现有注解里已有、但没被用于判定的字段**：

| 字段 | 位置 | 现状 | 可直接用于判定吗 |
|---|---|---|---|
| `reason` / `skip_reason` | `data/annotations/skip_functions.json`（1909 条全部有） | 已分 13 类 | ✅ 直接作为 category 的初值，但需标 `basis_type=manual`（它是分析结论，不是字节证据） |
| `evidence_level` | 同上 | **只有 2 条有** | ⚠️ 几乎没落，需要补 |
| `va` | 同上 | **没有该字段**（键就是 VA） | ✅ 键即 VA，消费方要显式转字段 |
| `declaration_only` | `structs/*.json` methods | 128 条 | ✅ 直接对应 COMPILER_PRODUCT 的伴生类 |
| `ann_class` / `ann_kind` / `owners` / `flags` / `data_suspect` | `asm/pal3/function_identity.json`（3501 行） | 全量 | ✅ `ann_class` 非空即可反查归属类；`flags` 里有 `deleting`/`adjthunk` |
| `size` | identity | 3483/3501 有，但 skip 只覆盖 64 条 | ⚠️ 判定「体到哪结束」的关键缺口 |
| PE 导入表（DLL+导出名+ IAT VA） | **仓库里没有落地文件** | 本卡在 `/tmp/pe_imports.json` 现解 | ❌ 要进 SoT 必须新增（建议 `data/status/pe_imports.json`） |

## 7 给 lead 的一句话裁量请求

**请裁：⑤「编译器产物」类是否允许只用体形判据（`jmp` 单条 / `sub ecx,N; jmp` / deleting dtor 形）直接进排除表，而不要求 vtable 写者证据？** 若允许，declaration_only 侧 10/10 可自动；若不许，则这一类的 128 条也得逐条找写表点，自动化上限会降到接近 0。

## 8 复跑命令

```bash
python3 /tmp/pe_imports.py        # PE 段表 + 368 条导入（7 个 DLL）→ /tmp/pe_imports.json
python3 /tmp/survey.py            # skip 1909 / declaration_only 128 分布 → /tmp/lists.json
python3 /tmp/sample2.py           # 20 条抽样体扫描 → /tmp/samples2.json
python3 /tmp/callers.py           # 调用者/vtable 引用量化
```

> 局限：`/tmp` 脚本不入库，复跑需重贴；体 size 在多处是估算（identity 缺 96.6%），估算方法=扫到 `ret` 后的 nop/int3 填充或下一个已知函数起点。
