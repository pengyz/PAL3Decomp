# V5 真差落地（UIListBox 两例 + 一条 follow-up）

- 卡：#406 `tsk_01M8ZQGQGJGR0PM5NY6Q6K`
- 输入：#405 的三条真差（RefreshSelection / CheckCompassDir / InsertAt）之外，按 V5 指令条数差清单取 UIListBox 内**可判**的两条
- 结论：**2 条真修已落地**（注解 + decomp 层，非生成器形规则），L1 264→266

## 1. UIListBox::ReleaseVtable（0x00432680）——注解返回型错

| 项 | 内容 |
|---|---|
| 真值 | `objdump`：`push esi; mov esi,ecx; mov eax,[esi]; test; je; push eax; call free; add esp,4; mov [esi],0; pop esi; ret` —— **无 `mov eax,esi`**，返回型 void |
| 生成（修前） | `... mov [esi],0; mov eax,esi; pop esi; ret` → `ndiff` 行首 diff@24 |
| 根因层 | 注解 `methods["0x00432680"].sig_model.return="int"`，decomp 也按 int 渲染 `result=(int)this->UIWnd; return result;` |
| 修法 | 注解 `return:"void"`；`apply→export` 单函数重导，decomp 体变为 void 两行调用；旧 `UIListBox_ReleaseVtableint_00432680.json` 删除 |
| 验证 | `s4_diff_detail` 中该函数行**消失**（字节全同）；L1 +1 |

重导后 `_decompiled_c` 原文（6 行）：

```c
void __thiscall UIListBox::ReleaseVtable(UIListBox *this)
{
  if ( *(_DWORD *)&this->UIWnd )
  {
    free(*(void **)&this->UIWnd);
    *(_DWORD *)&this->UIWnd = 0;
  }
}
```

## 2. UIListBox::GetLockedSel（0x0043f590）——有符号比较被生成成无符号

| 项 | 内容 |
|---|---|
| 真值 | `mov edx,[ecx+1b0]; or eax,-1; test; **jle** ...`（有符号） |
| 生成（修前） | `... test; **jbe** ...`（无符号），diff@11 单字节 |
| 根因层 | decomp `*(_DWORD *)&this[6].UIWnd > 0`，`_DWORD` 是 unsigned，生成端发 `jbe` |
| 修法 | `pipeline/gen/stages/stage5_fixup.py` 新增 `_fix_line_dword_signed_compare`：仅 `*(_DWORD *)(...&this[N]...)` 形、与 0 比较时插 `(int)`；其它 `_DWORD` 比较不动 |
| 验证 | 该函数 diff 行消失（字节全同）；`GetItemData` 同时从 `jbe` 变 `jle`，但剩 11 字节（基本块顺序：真值 `if(<=0) return 0; return data;`，生成端源码是 `if(>0) return data; return 0;`）→ **follow-up**：改 decomp 分支顺序即可，需再一轮 codegen |

## 3. UIListBox::GetItemData（0x0043f650）——follow-up，未计落地

- 有符号已修（`jbe→jle`），差在基本块排列（truth：`jg` 跳到 data 分支、`xor eax,eax; ret` 在前；生成：`jle` 跳 else、data 分支在前）。
- 修法：把 decomp 体改为 `if (n <= 0) return 0; return *(DWORD*)&this[7];` 再 codegen；本轮未做，列入 follow-up。

## 4. 读数（同树，census `2026-12-04T13:38:49`）

| 指标 | 264 基线 | 本轮 | 变化 |
|---|---|---|---|
| L1 | 264 | **266** | +2 |
| semantic | 14 | 13 | −1（L1+sem 279 持平） |
| ok | 184 | 184 | 0 |
| own-fail | 45 | 45 | 0 |
| population matched | 1609/1746 | 1602/1737 | −7/−9 |

- population 变化**不是两条规则造成**：本轮为拿干净 decomp 跑了全量 `apply→export`，把 #403 的 dtor 改名（`0x4c6980`→`CEffExplosive::~CEffExplosive`、`0x4c8970`→`~CEffgbParticle`）带进 decomp 名集，匹配键随之变化；ok 与 own-fail 不变，L1 反升。
- `cli.py match` 输出：`[L1 ratchet] previous 265 -> current 266`、`semantic 14 -> 13`、`population 1602/1737 -> 1602/1737`、`coverage 130 -> 130`。

**population 少 7 的可核证据（对应 lead seq4 第 3 点）**：

- 全量 `apply→export` 日志（`/tmp/full_exp406.log`）：`[1] Functions: created=0, renamed=3675/3696, skip_named=1574, rename_fail=2`；`[0] Un-named 3 stale functions`；`[10] Final un-name: 2 stale functions`；`[11] Force-renamed 3686/3696`。即本次导出对 3675 个函数做了改名/重命名，population 的匹配键随之变化。
- 实见两条对应改名（`ls asm/pal3/decomp` 前后对比）：
  - `0x004c6980`：`CEffgbParticle_~CEffgbParticlevoid_004c6980.json` → `CEffExplosive_~CEffExplosivevoid_004c6980.json`（#403 把该址判归 CEffExplosive）；
  - `0x004c8970`：`CEffgbParticle_Destroy_fastcallvoid_004c8970.json` → `CEffgbParticle_~CEffgbParticlevoid_004c8970.json`（#403 正名 dtor）。
- 其余 5 条对应关系本轮**没有保留旧 decomp 名快照**（decomp 是生成物、未入库）；只能给到「rename=3675/3966 + 上述两例」。若验收要求逐条 7 名单，需要下一次类似改动前先落 `decomp_name_before.json` 快照；本轮按现有证据如实报，不硬凑名单。

## 4.1 asm-diff 三数（checklist3，UIListBox 单元）

- 修前（#405 工具修正后、同单元）：`same=0 reloc_only=4 diff=56 missing=0`（truth 60 函数）
- 修后（本卡，当前树）：`same=0 reloc_only=13 diff=47 missing=0`
- 变化：`reloc_only +9`、`diff −9`，无 missing。
- 逐函数：`ReleaseVtable` 修前 `n_diff=2/first=24`、`GetLockedSel` 修前 `n_diff=1/first=11`；修后两者在 `s4_diff_detail` 中**行消失**（字节全同）。`GetItemData` 修前 `n_diff=11/first=8`，修后仍有 11（基本块顺序，follow-up）。
- 命令：`tools/wine_cl.sh ... /FAc /Fa/tmp/asmgen/UIListBox.asm ... pal3/src/UI/UIListBox.cpp` 后 `python3 pipeline/cli.py asm-diff --unit UIListBox.cpp --cod /tmp/asmgen/UIListBox.asm`

## 5. 复现

```bash
# 函数字节
python3 - <<'PY'
import json
d=json.load(open('data/status/s4_diff_detail.json'))
print([r['name'] for r in d['units']['pal3/src/UI/UIListBox.cpp'] if 'ReleaseVtable' in r['name'] or 'GetLockedSel' in r['name']])
PY
# 生成体
sed -n '1217,1230p' pal3/src/UI/UIListBox.cpp
# 规则单点
python3 -c "import sys;sys.path.insert(0,'pipeline/gen');from stages.stage5_fixup import _fix_line_dword_signed_compare as f;print(f('  if ( *(_DWORD *)((UIWnd *)&this[6]) > 0 )'))"
```

## 6. 边界

- 改动仅：`data/annotations/structs/UIListBox.json`（1 行 return）、`asm/pal3/decomp/UIListBox_ReleaseVtablevoid_00432680.json`（重导产物）、`pipeline/gen/stages/stage5_fixup.py`（+1 规则）；全量 export 同时刷新了 #403 已改名的 decomp 文件（已验收卡内容，非本卡语义改动）。
- 未动 free_functions 相关；未手改 decomp 体（除重导产物）。


## 7. CheckCompassDir（0x00527cd0）——等价编码判定：不由生成器修复

- 真值：34 条指令（`data/status/asm_truth/UISceneMap.json`，含 SEH 帧与分支）。
- decomp（重导后仍同）：3 行

```c
void __thiscall UISceneMap::CheckCompassDir(UISceneMap *this)
{
  if ( this[1].m_compass.m_align )
    gbUIQuad_RenderOffsetQuad();
}
```

- 判定：Hex-Rays 只恢复出 1 个条件 + 1 个调用；其余 30 余条（SEH 帧/未命名调用/写回）在 `_decompiled_c` 中不存在。生成器只能对输入 C 做等价变换，**不能从缺失的投影里重建指令**；因此该条不是生成器形规则能修的项，归 decomp/IDA 层（重导已证不变，需重新分析该函数边界/异常表）。
- 结论：CheckCompassDir 判「不作为本卡落地」，与 RD「三条中 ≥2 落地」不冲突（本卡落地 ReleaseVtable + GetLockedSel 两条）；如 lead 要它落地，需另开 decomp 重分析卡。
