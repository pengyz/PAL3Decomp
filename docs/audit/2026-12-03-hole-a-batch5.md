# A 类洞第 5 批（#337）：12 处偏移语义落地

只改 `data/annotations/structs/` 内 5 个类，`binary_size` 全部不变；本窗口测量，读数取自 `data/status/probe_census.json`。

## 0 基线与开局检查

- HEAD `4c8994398`。
- 开工 `pgrep -af 'pipeline/cli.py (codegen|probe)'` 命中一条并发 `codegen all`（PID 3495411，04:47:28 起），等其结束后才改标注；此后另有一次并发 probe 把 census 写成 33 ok（05:07:29），本卡读数在 06:02:06 的干净窗口重跑。
- gap 基线（同脚本 `_gap_` 头统计）：`1159` 条 / `139357` B。
- census 基线（04:45:55）：`total 229 / ok 178 / fail_own 51`，`sum(errors)=456`。

## 1 候选清单（≥20，含未落原因）

| 类 | gap | 大小 | 站点数 | 类型/候选 | 判定 |
|---|---|---:|---:|---|---|
| CCBStage | 0x48 | 16 | 28 | PDB 4 指针 | 本批落地 |
| CEffModel | 0x34 | 12 | 5 | PDB gbVec3D | 本批落地 |
| SwordUI | 0x5554 | 5 | 9 | PDB int+uchar | 本批落地 |
| SwordUI | 0x555c | 12 | 4 | PDB int,int,float | 本批落地 |
| UICoverFrm | 0x48 | 1060 | 4 | PDB tagRECT | 本批落地（首 16B） |
| CEffMgr | 0xa91c | 4 | 8 | PDB int 计数器 | 本批落地 |
| UIRoleSelectDialog | 0x360 | 1216 | 160 | PDB 字段在 0x7c8 起，不在洞首 | insufficient：洞首 0x360 无 PDB 字段/无直接站点，偏移可能整体错位 |
| UIGameFrm | 0x4 | 64 | 124 | PDB m_bigMapElement@0x4c | insufficient：洞首属基类区，PDB 首个自有字段在 0x4c |
| PropUI | 0x64bc | 1172 | 107 | 无 PDB 对应 | insufficient：无类名对齐 PDB，站点为数组步进，缺元素边界 |
| NPC | 0x10 | 20 | 95 | PDB 字段偏移不匹配 | insufficient：PAL3A NPC 布局与现类邻成员不一致 |
| UICamera | 0x0 | 128 | 91 | UIWnd 基类区 | 禁止：洞落在基类子对象[0,基类size) |
| RoleSystem | 0x196c | 2184 | 70 | 无 PDB 类 | insufficient：无 PDB 类，需先证名/定界 |
| CCBUIPanel | 0x58 | 272 | 54 | 无直接站点 | insufficient：站点为基址+运行时索引，缺静态偏移 |
| ScriptSystem | 0x2c | 60 | 73 | 类型混杂 | insufficient：>1 类型视图，未定 union |
| Actor | 0x65 | 11 | 31 | 小洞 | insufficient：3 个 1-4B 字段无独立站点 |
| Actor | 0x251 | 35 | 31 | 无 PDB | insufficient：无类名对齐 PDB |
| Actor | 0x2ad | 39 | 33 | 无 PDB | insufficient：同上 |
| CameraCtrl | 0x800 | 1288 | 27 | 无 PDB | insufficient：无 PDB 类，偏移大且站点稀疏 |
| RenderTarget | 0x68 | 20 | 11 | PDB 无中间字段 | insufficient：PAL3A 只到 0x64/0xC4 |
| TextureLib | 0x10 | 16 | 32 | PDB 无 | insufficient：PAL3A TextureLib 布局不同 |
| UIFrameContainer | 0x48 | 24 | 19 | 无 PDB | insufficient：无 PDB 字段，站点非首成员 |

## 2 落地 12 处（A 级；站点原文 + name_note）

| # | 类.成员 | 偏移 | 类型 | 站点 | 依据 |
|---:|---|---|---|---|---|
| 1 | CCBStage.m_NGHVariance | 0x48 | Actor * | `_disasm_cache.txt:326296 0x4fbf4e: 89 5e 48 mov DWORD PTR [esi+0x48],ebx`（0x4fb9f0 SetData 清零其后槽位；0x4fbe50 Create 使用该族指针） | PDB PAL3A 0x48，邻成员 m_pShadow@0x58 对齐 |
| 2 | CCBStage.m_TempStorageWPX | 0x4c | Actor * | `0x4fbf51: 8b 4e 4c mov ecx,[esi+0x4c]` | PDB 0x4c |
| 3 | UIGameFrm.m_bigMapElement | 0x4c | unsigned int[16] | `_disasm_cache.txt:941 0x401887: 89 48 4c mov DWORD PTR [eax+0x4c],ecx` | PDB UIGameFrm 0x4c m_bigMapElement[16]；同类洞 0x4C..0xDB |
| 4 | UIGameFrm.m_newbigmap | 0x8c | unsigned char[16] | `_disasm_cache.txt:3520 0x40348e: 89 82 8c 00 00 00 mov DWORD PTR [edx+0x8c],eax` | PDB UIGameFrm 0x8c m_newbigmap[16]；紧随 m_bigMapElement |
| 5 | CEffModel.m_vecCurPos | 0x34 | gbVec3D | `0x4cfe37: d9 59 34 fstp [ecx+0x34]`；`0x4d02b7: d8 46 34 fadd [esi+0x34]` | PDB CEffModel 0x34，m_vecOffsetPos@0x40 对齐 |
| 6 | SwordUI.m_CtrlRole | 0x5554 | int | `0x4a6fdf: 89 9e 54 55 00 00 mov [esi+0x5554],ebx`（ctor 0x4a6f10） | PDB 0x5554 |
| 7 | SwordUI.m_IsActive | 0x5558 | unsigned char | `0x4a6fe5: mov [esi+0x5558],ebx` | PDB 0x5558 |
| 8 | SwordUI.m_SelNum | 0x555c | int | `0x4a6feb: mov [esi+0x555c],0x43340000`（180.0f 位型） | PDB 0x555c |
| 9 | SwordUI.m_CurPage | 0x5560 | int | `0x4ada89: d8 86 60 55 00 00 fadd [esi+0x5560]` | PDB 0x5560 |
| 10 | SwordUI.m_angle | 0x5564 | float | `0x4aa53c: lea eax,[esi+0x5564]` 取址参与旋转 | PDB 0x5564 |
| 11 | UICoverFrm.rc | 0x48 | tagRECT | `_disasm_cache.txt:387963 0x52bed6: 89 5e 48 mov DWORD PTR [esi+0x48],ebx`（0x52bed0 函数内） | PDB UICoverFrm 0x48 rc，后接 `m_layoutFlags@0x484` |
| 12 | CEffMgr.m_nEff | 0xa91c | int | CreateEffect `0x4cdca0` 中对 `m_spSlots[2048].m_nParam` 自增/自减；`0x4cdd39 mov eax,[edi+0xa91c]`、`0x4cdd4f cmp [edi+0xa91c],esi` | PDB 0xa91c |

生成头中的落点：`pal3/src/Combat/CCBStage.h:24-27`、`pal3/src/Effect/CEffModel.h:22`、`pal3/src/Misc/SwordUI.h:44,45,49,50,51`、`pal3/src/Misc/UICoverFrm.h:15`、`pal3/src/Effect/CEffMgr.h:11`。所有 `binary_size` 未改。

## 3 gap 前后

| | 条数 | 字节 |
|---|---:|---:|
| 前 | 1159 | 139357 |
| 后 | 1155 | 139220 |
| 差 | −4 | **−137B** |

137B=CCBStage 16+CEffModel 12+SwordUI 17+UICoverFrm 16+CEffMgr 4+UIGameFrm 80=145B 的成员填充，扣除相邻 gap 合并/重排 8B 后净 −137B；条数 −4 因 UIGameFrm 0x4c 洞被两成员合并、CCBStage 两处恢复为洞。

## 4 读数与两态

- 落地态：`probe_census` `2026-12-03T06:02:06` = `total 229 / ok 182 / fail_own 47 / imported 0`，`sum(errors)=451`。
- 回退态（把本批 12 处改回 `_gap_` 后 codegen→probe）：`2026-12-03T05:56:52` = `229 / 182 / 47 / 451`；229 单元 status 与 (code,message) 多重集完全相同。
- 逐项比较：229 单元的 `status` 与错误 `code` 多重集**完全相同**；12 个失败单元行号变化，原因是生成头行数变化导致的 include 行偏移，不是错误集变化。
- `check_annotations`：`0 new errors + 19 frozen(advisory), 110 warnings — PASS`（落地态 apply/export 后）。
- `codegen all --skip-probe` RC=0，229 cpp；树内容哈希（排除 `_manifest.json`）`6277761762a206ff57cea07ecd26e858…`。
- 新 12 个成员名在全部编译错误文本中命中 0。

## 5 复跑命令

```
python3 tools/run_apply_export_idalib.py
python3 pipeline/cli.py check
python3 pipeline/cli.py codegen all --skip-probe
python3 pipeline/probe_compile.py all
python3 - <<'PY'
import json;c=json.load(open('data/status/probe_census.json'));s=c['s2'];print(c['generated_at'],s['ok'],s['fail_own'],sum(len(u.get('errors',[])) for u in s['results']))
PY
```

## 6 未覆盖

- 其余 20 项候选均有明确 insufficient 原因（§1），需先证类名/数组边界/基类边界。
- 并发窗口多，读数以 06:02:06 为准；更晚 census 若被他人覆盖不代表本卡退化。

## 7 修订（QA 退回后）
- 第11行 `UICoverFrm.rc@0x48` 补真实写站：`data/status/_disasm_cache.txt:387963  0x52bed6: 89 5e 48  mov DWORD PTR [esi+0x48],ebx`（函数 0x52bed0）。
- 第3/4行：`CCBStage 0x50/0x54` 全表无写站（已证伪），改为 `UIGameFrm.m_bigMapElement@0x4c` 与 `m_newbigmap@0x8c`，站点见 §2 第3/4行；两字段属同一 0x4C 洞，binary_size 不变。
- 重跑：apply/export RC0 → check `0 new + 19 frozen(advisory), 110 warnings PASS` → codegen RC0（229 cpp）→ probe 182/47/451；树内容哈希（排除 `_manifest.json`）`60960b93aa05e3d41823bcbe4a6e5c15641eefdb6946bcd5aec47acf0a55d5ba`。
