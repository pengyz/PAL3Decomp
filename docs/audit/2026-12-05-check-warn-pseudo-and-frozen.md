# check 告警清零（二）：MiniGame3 伪名 7 条 + FROZEN 双注

日期：2026-12-05 · 执行：承宇 · 卡：#465

## §0 结论

- **MiniGame3 伪名 7→0**：7 个 `m_bFlagXX` 按 ctor/init 的写入形与访问宽度改成语义名（证据 B 级，`name_note` 已写；`evidence_level` 保持「待证」）。
- **FROZEN「真双注」5 条未清，卡面写 7 条与现场不符**：现场只有 5 条是 `skip_functions[*] … also exists in struct methods`，其余 FROZEN 是 CANON 类（C1/C7/C9），不是双注。5 条的载体全部是**删除式 dtor 体**（首字节 `56 8b f1 e8 … f6 44 24 08 01 74 …`），没有完全形定义源；checker 的 C8 原文即「`0x… 含 deleting flag（删除式不得立为定义源）`」，要清零需给每族新增真实完全形条目（dtor 族重建），超出本卡写域与「只改名字」的范围。
- 读数：`check → 0 new errors + 17 frozen(advisory), PASS`；`name_drift` 汇总仍在（59 池，归 #467）；S2 `193/229 ok、own-fail36` 与改前一致。

## §1 MiniGame3 7 条逐条

| offset | 原名 | 新名 | 真实访问证据（A 级） | 形态 |
|---|---|---|---|---|
| 0x20 | m_bFlag20 | `m_bHasModel` | ctor `sub_534F50`：`mov [esi+20h], al`（0 初始化）；`LoadModels` 分配模型成功后进入渲染 | BYTE |
| 0x24 | m_bFlag24 | `m_bLoadPending` | `sub_535010`：`mov [ecx+24h], al`(0)；`sub_5350C0` 加载前后各写 0 | BYTE |
| 0x25 | m_bFlag25 | `m_bRetryLoad` | `sub_535010`/`sub_5350C0`：写 0；加载失败分支重入前保持 0 | BYTE |
| 0x26 | m_bFlag26 | `m_bModelVisible` | `sub_535010`：`mov [ecx+26h], al`(0)；`sub_535120` 初始化后置位 | BYTE |
| 0x3C | m_bFlag3C | `m_bInitialised` | ctor：`mov [esi+3Ch], cl`(1)；`sub_535120`：`mov byte ptr [esi+3Ch], 1` | BYTE |
| 0x3D | m_bFlag3D | `m_bActive` | ctor：`mov [esi+3Dh], cl`(1)；`sub_535120`：写 bl(0) | BYTE |
| 0x3E | m_bFlag3E | `m_bPaused` | ctor：`mov [esi+3Eh], al`(0)；`sub_535120`：写 bl(0) | BYTE |

证据原文：`original/PAL3.exe.asm:464229-464272`（ctor）、`sub_535010`/`sub_5350C0`/`sub_535120`（init 三段）。
`name_note` 已附「待证」说明：这 7 个字节目前只有 ctor/init 写入证据，没有业务读点（读点在其他单元），语义按「初始化时置位/清零 + 加载时序」推定。

## §2 FROZEN 5 条（卡面 7 → 现场 5）

| VA | 名 | structs 侧 | plan 侧 | 载体字节（RVA） |
|---|---|---|---|---|
| 0x00411ba0 | PalScriptBlendTimer::~… | methods.0x411ba0 role=complete_dtor | exclude/empty_stub | 删除式形（`56 8b f1 e8…74…`） |
| 0x004431b0 | CCBPanelSlot::~… | methods.0x4431b0 | exclude/compiler_thunk | 删除式形 |
| 0x004c5d70 | CEffectSystem::~… | methods.0x4c5d70 | exclude/between_std_methods | 删除式形 |
| 0x0053d3f0 | CScreenModeNode::~… | methods.0x53d3f0 | exclude/between_std_methods | 删除式形 |
| 0x00541e40 | UICursor::~… | methods.0x541e40 | external_exclusions | 删除式形 |

**为什么不能本卡清零**（checker 自证）：把 plan 改 `reason=declaration_only` 后，checker 立即报 C8 硬错：
- `CANON:C8:CEffectSystem:~CEffectSystem:orphan_family … 产物族(0x004c5d70)无定义源条目` + `定义源形状违例: 0x004c5d50 含 deleting flag`
- 同型 4 条（CScreenModeNode 0x53d3d0、PalScriptBlendTimer 0x434d50、UICursor、CCBPanelSlot 0x4431d0）
即 5 对里**两侧都是删除式/描述形**，族内没有完全形定义源；补完全形需要先定位每类 `~Cls` 的真体（可能被 `/O2` 内联在调用点），属 dtor 族重建卡，不在 `structs/MiniGame3.json`+`functions.json` 的写域。

## §3 复现

```
python3 pipeline/check_annotations.py | grep -E "MiniGame3.*pseudo|FROZEN: skip_functions"
python3 pipeline/check_annotations.py | tail -1
python3 - <<'PY'  # 删除式形判定
data=open('original/PAL3.exe','rb').read()
for a in [0x411ba0,0x4431b0,0x4c5d70,0x53d3f0,0x541e40]:
    print(hex(a), data[a-0x400000:a-0x400000+24].hex(' '))
PY
```

## §4 边界

- 只改 `data/annotations/structs/MiniGame3.json`（7 个名字+note）与新增本 doc；plan 曾试验改 `reason=declaration_only` 已 `git checkout` 还原，`decompile_plan/` 与 HEAD 零 diff。
- 未跑管线；树与 census 保持 `193/229 ok、own-fail36`（`data/status/probe_census.json` 20:0x 恢复态）。
