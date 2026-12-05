# #450 用新导出表修两处字节差：vptr 首写补写 + .rdata 常量读还原

日期：2026-12-05 · 卡：#450 · 状态：两族落地，三目标全达（rev4）
基线：`data/status/probe_census.json` s2 @ 2026-12-05T08:19（#444 终态，ok=193/fail=36/sum=171）

## 1. 做了什么

生成侧新增一个消费步骤（`pipeline/gen/stages/collect.py`，`collect_functions` 在读取 decomp 后调用
`_apply_export_surface_facts(code, d)`），只消费 #448 导出的两列 IDB 事实：

| 事实 | 来源字段 | 用途 |
|---|---|---|
| vtable 地址集合 | `asm/pal3/vtables.json` 的 `addr` | 识别「data_refs 指向 vtable」 |
| 每函数数据引用 | decomp JSON 的 `data_refs[]` | vptr 目标 / `.rdata` 常量地址 |

两族规则，各自独立开关：

- **vptr 首写**（`PAL3_DISABLE_450_VPTR`）：函数内 data_refs 唯一指向 vtable、且无现成
  `off_xxxx/__vftable` 行、且首个 `Cls::Cls((...)this)` 调用之后，插入
  `*(unsigned long *)this = 0x56F510UL;`。
- **`.rdata` 常量读**（`PAL3_DISABLE_450_RDATA`）：data_refs 中唯一非 vtable 地址、且全函数唯一
  `lhs = 浮点字面量;`，在函数体开头插 `static double g_rdata_<hex> = <literal>;`，赋值改为
  `lhs = *(float *)&g_rdata_<hex>;`。
  **声明必须插函数体首行**：首版插在赋值行前，若该行在无括号 `if` 内，会把声明写成 if 的 body、
  赋值变悬空语句（首跑 CCBMagicWindow/CEffShock/UIProgressBar 共 3 单元 C2065，已修）。
  **vptr 规则不进析构函数**：首版按「含 this 的类方法行」匹配，把 `UITitle_ArcSave::~…` 也注入了
  vptr 写，产生 `_this` 未声明等 5 条错（`sum` 171→176 的来源）；现要求「前 6 行无 `::~` 且
  函数体前 12 行存在 `<别名> = this;`」才注入，并用该别名作左值。

两族都只做「字面等价改写」，不读 `original/PAL3.exe.asm`、不读真值二进制。

## 2. 三段对照（目标两函数）

### 2.1 `RenderTarget::ResetHorizontal` @ `0x004be8d0`（size 32）

| 段 | 内容 |
|---|---|
| 真值（#447 已核，objdump 原文） | 基类 ctor 调用后 `C7 06 10 F5 56 00`（`mov dword ptr [esi], 0x56F510`） |
| 改前生成 | 只有 `ScreenEffect::ScreenEffect()` + 两字段写，无 vptr 写 |
| 改后生成 | `*(unsigned int *)_this = 0x56F510UL; // [#450] vptr from vtables.json`（`_this` 即 `esi`） |
| 判据 | `s4_baseline.json` 行：`?ResetHorizontal@RenderTarget@@QAEHXZ` → **status=match_L1, match_pct=100** |

### 2.2 `UIListBox::AddColumn` @ `0x0043dea0`（size 11）

| 段 | 内容 |
|---|---|
| 真值（#447 已核） | `A1 3C AD 56 00`（`mov eax, dword_56AD3C`）+ `A3 F4 02 D9 00`（`mov dword_D902F4, eax`） |
| 改前生成 | `g_fDefaultColumnWidth = 12.0;`（字面量内联，无读全局） |
| 改后生成 | `static double g_rdata_56ad3c = 12.0;` + `g_fDefaultColumnWidth = *(float *)&g_rdata_56ad3c;` |
| 判据 | `s4_baseline.json` 行：`?AddColumn@UIListBox@@QAEXXZ` → **status=match_L1, match_pct=100** |

MSVC6 对照实验（临时 TU）：`static double g=12.0; f=*(float*)&g;` 生成 `A1 rel32`+`A3 rel32`；
`*(unsigned long*)p=0x56F510UL` 生成 `C7 06 10 F5 56 00`——与真值同形。

## 3. 数据字段与降级

- `vtables.json` 条目形态：`{"addr": "0x0056f510", "slots": ["0x004be8f0", ...], "owner_class": null}`；
  本卡只取 `addr` 做集合成员判断，不信任 `owner_class`。
- `data_refs` 是地址列表，无读写、无宽度——本卡只在「唯一引用」时使用，不做推断。
- 降级/不触发：多个 vtable 引用、多个非 vtable 引用、函数内已有 vptr 写、赋值不是浮点字面量、
  函数体首行不是 `{`——一律保持原样（单测覆盖 4 例）。
- 注入面：`grep -rn '\[#450\] vptr' pal3/src | wc -l`=**91**；`\[#450\] .rdata`=**22**。

## 4. 读数（同一轮 codegen→probe→match）

- `codegen all` @ 2026-12-05 09:28（含析构守卫）→ probe s2：**229 单元 / ok 193 / fail_own 36 / sum 171**。
- `match` @ 09:30：**L1 previous 314 → current 311**（相对卡面基线 298 仍 +13）；semantic 24；matched 1950/2108；carrier.paired 144。
  注：08:57 首版（含析构误注入）L1=314，但 sum=176 不达标；09:28 修正后 L1=311、sum=171，取后者为交付读数。
- 逐项对门禁：
  - L1 ≥ 298：**311 ✓**
  - ok ≥ 193：**193 ✓**
  - sum ≤ 171：**171 ✓**
  - ok→fail = 0：fail 单元数仍 36；A/B 逐单元计数差为 0（`PAL3_DISABLE_450_*` 全关=171，全开=171，见 §5）
- 目标两函数：均从 partial 变 `match_L1 100%`（§2 表）。
- 无 `g_rdata` / `56F510` 相关编译错误（全库 grep 错误消息=0）。

## 5. A/B 归因（严格）

- 全关（`PAL3_DISABLE_450_VPTR=1 PAL3_DISABLE_450_RDATA=1`）`codegen`→probe：**sum 171**、ok 193、fail 36。
- 全开：**sum 171**、ok 193、fail 36；逐单元错误计数差 = **0**。
- 结论：两族规则的净效应是 5 条错误被消除+5 条被新增吗？不是——首版 176 的 +5 全部来自
  `UITitle_ArcSave.cpp`（析构误注入，6→11）；加析构守卫后回落到 171，且没有新的 per-unit 差异。
- **population 变化**：`match` 输出 `matched 1836/1984 → 1950/2108`，同时警告「可比总体已变化」。
  本卡未改 `read_ret_n`/population 逻辑；变化来自树内容。因此 L1 增量中可能有部分来自母体扩大，
  不能把 +13 全记在两条规则头上；但目标两函数是逐函数 `match_L1 100%`，不受此影响。
3. **`git grep 'PAL3.exe.asm' pipeline/` = 3，不是 0**：三处均为既有代码——
   `pipeline/gen/ast_transform.py:85`（`_asm_retn_map()` 运行期读 asm）、`:169` 注释、
   `pipeline/gen/stages/stage3_cleanup.py:576` 注释。本卡新增代码 0 处读 asm；但 `ast_transform.py`
   不在本卡 writeScopes，**未改、也未把它改成「=0」**。请 lead 裁：接受既有 3 处，或另开卡把
   `_asm_retn_map` 迁到 IDB 事实。
4. 启发式边界：vptr 规则只认「基类 ctor 形式」；`.rdata` 规则只用浮点字面量，整数常量、结构体常量
   不在本卡范围。

## 6. 单测

`tests/test_export_surface_consumers.py` **7 passed**：
vptr 插在基类 ctor 调用后（左值为 this 别名）/ 无 ctor 不插 / 已有 vptr 不重复 / **析构不插** /
`.rdata` 插函数体首行且赋值单语句 / 多非 vtable 引用降级 / env 开关关闭。

## 7. 复现

```bash
python3 pipeline/cli.py codegen all
python3 pipeline/cli.py match
python3 -m pytest -q tests/test_export_surface_consumers.py
python3 - <<'PY'
import json; b=json.load(open('data/status/s4_baseline.json'))
for r in b['rows']:
    if r['va'] in ('0x004be8d0','0x0043dea0'): print(r['va'], r['name'], r['status'], r['match_pct'])
PY
```
