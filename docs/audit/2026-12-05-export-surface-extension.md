# #448 export 面扩展：vtable 地址表 + decomp 数据引用

> 数据来源：**仅 IDB**——`idc.get_name/get_wide_dword`、`idautils.XrefsTo`、`ida_hexrays` 反编译结果；**未读 `original/PAL3.exe.asm` 或任何 exe 反汇编**。
> 改动：`pipeline/ida/export_full.py` 新增 3 个只读函数 + `main()` 两处挂钩；新增产物 `asm/pal3/vtables.json` 与每个 decomp JSON 的 `data_refs` 键。

## 1. vtable 地址表（`asm/pal3/vtables.json`）

- 规模 **112** 条；生成方式：扫 `.rdata`（`0x0056A000..0x0057F178`）中连续代码指针（`.text` 内）数组，≥2 槽，按最长段合并（推进 `p = ea + 4*槽数`），槽值升序保留。
- 每条：`addr` / `name`（IDB 名，可空）/ `slots[]` / `owner_class`（`slot0` 或 `slot[-1]` 能映射到注解类时填，否则 `null`）。

抽样 5 条：

| addr | name | 槽数 | 槽值 | 定名 |
|---|---|---:|---|---|
| `0x0056f510` | `off_56F510` | 6 | `0x4be8f0,0x4bdf60,0x4af760,0x4be9e0,0x4be920,0x4be9c0` | `null`（类未定名） |
| `0x0056a600` | `??0AStarPathFinder@@QAE@XZ_0` | 3 | `0x401030,0x4014e0,0x4014f0` | `AStarPathFinder` |
| `0x0056a66c` | `off_56A66C` | 21 | `0x404d40,0x5420a2,…` | `WeatherEffectNode` |
| `0x0056a6d0` | `off_56A6D0` | 3 | `0x4083b0,0x4083e0,0x408410` | `null` |
| `0x0056a784` | `stru_56A784` | 10 | `0x410900,0x542108,…` | `ParticleVisNode` |

**`0x56F510` 在表内**（第 1 行），正是 #447 要的 vptr 目标。

边界：112 条是「`.rdata` 内连续代码指针数组」的超集，会混入非 vtable 的函数指针表（如 `0x56a600` 是 ctor 函数指针表）；`owner_class` 只靠注解 methods/vtables 反查，未定名的保持 `null`，不猜。

## 2. decomp 数据引用（每函数 `data_refs`）

- 生成方式：一次性建「`.rdata` 地址 → 引用它的代码地址」反查表（`idautils.XrefsTo`，`10771` 条源指令），再按函数地址范围 `[ea, ea+size)` 过滤；只收 `.rdata` 引用（`.data` 不含）。
- 规模：`3589` 个 decomp JSON 中 **1428** 个带 `data_refs`（其余函数无 `.rdata` 引用）。

抽样 5 条：

| 函数 | 函数 VA | data_refs |
|---|---|---|
| `AStarPathFinder::AStarPathFinder(void)` | `0x00401000` | `0x0056a600` |
| `AStarPathFinder::TryExpand(...)` | `0x004012a0` | `0x0056a5e0` |
| `UIListBox::SetSubItem(void)` | `0x0043dec0` | `0x0056ad3c` |
| `UIListBox::AddColumn(void)` | `0x0043dea0` | `0x0056ad3c` |
| `Actor::BlendAnimation(float)` | `0x00530f70` | `0x0056a644` |

**`0x56AD3C` 在表内**（SetSubItem/AddColumn 两条），正是 #447 要的 .rdata 常量读地址。

边界：`data_refs` 是「该函数机器码里对 .rdata 的全部引用」，不区分读/写、不区分是否被 Hex-Rays 折叠；消费侧要结合表达式类型再判（#447 的第二处需要「读常量→写全局」这种特定形，本表只提供地址事实）。

## 3. 稳定性（两次 apply→export）

同一 IDB、同一命令连跑两次：

| 产物 | 第一次 | 第二次 |
|---|---|---|
| decomp 目录（3589 文件，`文件名 sha\n` 汇总） | `c91831d4fc2e2a9d…` | `c91831d4fc2e2a9d…`（相同） |
| `asm/pal3/vtables.json` | `169dfe2d4ab3b9e1…` | `169dfe2d4ab3b9e1…`（相同） |

复现：

```bash
python3 tools/run_apply_export_idalib.py
python3 - <<'PY'
import hashlib,glob,os
m=hashlib.sha256()
for f in sorted(glob.glob('asm/pal3/decomp/*.json')):
    m.update((os.path.basename(f)+' '+hashlib.sha256(open(f,'rb').read()).hexdigest()+'\n').encode())
print(m.hexdigest())
PY
```

## 4. 改动清单

| 文件 | 改动 |
|---|---|
| `pipeline/ida/export_full.py` | 新增 `_build_rdata_xref_map()` / `_data_refs_for()` / `_collect_vtables()`；`main()` 里建映射、每函数写 `data_refs`、导出后写 `vtables.json`；`PAL3_EXPORT_DATA_REFS=0` 可关 data_refs |
| `asm/pal3/vtables.json` | 新增（112 条） |
| `asm/pal3/decomp/*.json` | 1428 个文件新增 `data_refs` 键 |

生成侧 `pipeline/gen/`、`data/annotations/`、`pal3/src/` **零改动**。

## 5. 下一步（#447 两类修复的输入已就绪）

- vptr 写回：`vtables.json` 提供 `0x56f510` 及槽值，可按「类/槽0」定名后再落生成规则；
- 常量读还原：`data_refs` 提供 `0x56ad3c`，生成侧可在「字面量赋值给全局」处查该函数是否有对应 `.rdata` 引用，再决定是否还原为内存读。
