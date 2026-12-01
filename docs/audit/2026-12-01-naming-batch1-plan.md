# 命名批次1（Top5）执行包

> 任务 #141（`tsk_01M8M5CYAC0683X12S3ZKM`，承宇），2026-12-01。
> 输入：`data/status/naming_top20_packets_20261201.json`（#138 取证包，按 #137 期望值排序的 Top20）、`docs/audit/2026-12-01-naming-batch-protocol.md`（#140 规程）。
> 机器可读：`data/status/naming_batch1_plan_20261201.json`。
> **这是执行包，不是落地**：diff 只以文本形式给出，仓库内注解一行未改，未跑 apply/export/codegen/probe/match。

## §0 结论

- Top5 里**只有 1 条达到 A 级**：`UI3DModelNode::0x64`（`m_nTodo_064`）→ **`m_pAdditiveBlend`**，`int` → `gbRenderEffect *`（4B，布局不变）。
- 其余 4 条（UITitle_JDHY 三个 `UIRoleDialog` 实例 `0x45EB0/0x46408/0x46960`、CCBUIPanel `0x168`）**停在 A 级判据**：类型可证但语义不可区分，或名字只能由方法名反推为 B 级。按「不许凑满 5 条」，本批 **N=1**。
- 门禁命令按 #140 §3 给全；单条回退=只把该条 `known_members[off]` 换回旧对象，整批中止才 `git checkout` 到批前 sha。

## §1 Top5 筛选表

| 排名 | 类 | 偏移 | 现占位名 | 类型/宽度 | 决定 | 止步位置 |
|---|---|---|---|---|---|---|
| 1 | UITitle_JDHY | 0x46408 | m_unk_0x46408 | UIRoleDialog / 1368 | 不进批次1 | A 级（语义不可区分） |
| 2 | CCBUIPanel | 0x168 | m_unk_0x168 | UIStatic / 152 | 不进批次1 | A 级（名字只有 B 级） |
| 3 | UITitle_JDHY | 0x45EB0 | m_unk_0x45EB0 | UIRoleDialog / 1368 | 不进批次1 | A 级（语义不可区分） |
| 4 | UITitle_JDHY | 0x46960 | m_unk_0x46960 | UIRoleDialog / 1368 | 不进批次1 | A 级（语义不可区分） |
| 5 | UI3DModelNode | 0x64 | m_nTodo_064 | int → gbRenderEffect * / 4 | **进入批次1** | 无（可走完 1–7） |

## §2 入选条目：UI3DModelNode::0x64 → m_pAdditiveBlend

### 2.1 A 级证据

| # | 证据 | 位置 |
|---|---|---|
| 1 | 压入效果文件字面量 `gfxscript\AdditiveBlend.gbf` | `original/PAL3.exe.asm:268186` |
| 2 | 调 `gbEffectMgr::NewRenderEffect(char const *,uint)` | `original/PAL3.exe.asm:268187` |
| 3 | 返回值直接存回成员：`mov [ebx+64h], eax`（ebx=this） | `original/PAL3.exe.asm:268189` |
| 4 | 反编译同址：`this->m_nTodo_064 = (int)gbEffectMgr::NewRenderEffect(...)` | `asm/pal3/decomp/UI3DModelNode_LoadActorVisualint_004b7980.json decompiled_c L16` |
| 5 | 作为 `pEffect` 传入 `RenderGeomQuad` | `..._Rendervoid_004b7650.json decompiled_c L94`、`:141` |
| 6 | 赋给 `gbRenderInfoObj::pEffect` | `..._RenderActorTransform2void_004b7590.json decompiled_c L21` |
| 7 | 同型命名先例：`C3DSpark` 的 `0x1c04 m_pAdditiveBlend gbRenderEffect *` | `data/annotations/structs/C3DSpark.json` |

判据：类型来自 A 级赋值/使用（不是猜），语义来自字面量文件名 + 同型先例，无第二语义候选 ⇒ A 级。

### 2.2 布局影响

- `int` 与 32 位指针同为 4B；`0x5c int`、`0x64 → m_pAdditiveBlend`、`0x68 int[16]` 位置不变。
- `sizeof(UI3DModelNode)=248` 不变；不触发 C10（未改 offset/size、未跨 union）。

### 2.3 可粘贴 diff 草案（**尚未写入任何文件**）

文件 `data/annotations/structs/UI3DModelNode.json`，把 `known_members["0x64"]` 整个对象替换为：

```json
"0x64": {
  "name": "m_pAdditiveBlend",
  "type": "gbRenderEffect *",
  "source": "A:NewRenderEffect store asm:268186-268189 push \"gfxscript\\\\AdditiveBlend.gbf\"+call gbEffectMgr::NewRenderEffect+mov [ebx+64h],eax; used as pEffect in decomp UI3DModelNode_Rendervoid_004b7650.json decompiled_c L94/141 and RenderActorTransform2void_004b7590.json decompiled_c L21",
  "evidence_level": "A",
  "name_note": "效果文件字面量 AdditiveBlend.gbf + 与 C3DSpark.m_pAdditiveBlend 同型；无第二语义候选"
}
```

旧值（供回退对照）：

```json
"0x64": {
  "name": "m_nTodo_064",
  "type": "int",
  "source": "binary: ctor sets to 0; *(this+25)",
  "evidence_level": "unverified"
}
```

## §3 剔除条目：各自停在哪一步、为什么

按 #140 的最小步骤序列，**步骤 0 之前有 A 级判据**；这 4 条停在 A 级，因此没有进入步骤 0–7。

### 3.1 UITitle_JDHY::0x45EB0 / 0x46408 / 0x46960

- ctor 证据（A 级只到「类型」）：
  - `asm/pal3/decomp/UITitle_JDHY_DestroyPagesvoid_004b01d0.json decompiled_c L46-48` 三个 `UIRoleDialog::UIRoleDialog(&this->m_unk_0x...)`；
  - 相邻间距 0x558=1368，与 UIRoleDialog 尺寸一致。
- 使用证据：`UITitle_JDHY_HandleInputvoid_004b20c0.json decompiled_c L30、L33、L36` 只有 `byMagicUseTime[6][1]` 状态读，三者同型。
- **止步理由**：能证明「它们是 UIRoleDialog」，不能证明「哪个是哪个角色的对话框」。命名铁律禁止人造序号（m_SubRoleDialog1/2/3 属语义退化），B 级命名类比（CCBUIPanel 已有 m_SubRoleDialog/m_SubRoleDialog2）也不足以区分第三个实例。要进批次需另找：每个实例被赋的 id/rc、或各自被哪个页面分支使用（A 级）。

### 3.2 CCBUIPanel::0x168

- 证据：`CCBUIPanel_CCBUIPanelvoid_004460d0.json decompiled_c L4` `UIFrameWnd::InitSharedPanel((UIFrameWnd *)&this->m_unk_0x168)`；`original/PAL3.exe.asm:106062-106088` 该函数写 `[esi+0x74..0x8C]`、写 vtable `off_56AE64`、id 0x318、rect 0x54..（对象 152B，与 UIStatic 尺寸吻合）。
- **止步理由**：`InitSharedPanel` 只给出「这个成员是该函数初始化的共享面板」，名字 `m_SharedPanel` 是从方法名反推的 B 级；且注解类型 UIStatic 与函数 this 类型 UIFrameWnd* 的一致性尚未单独核（虽 UIStatic 派生自 UIFrameWnd，但 vtable off_56AE64 未登记类名）。要进批次需：该 vtable 的构造函数/使用点，或调用点后对该成员的具体角色（背景/滚动面板）A 级使用。

## §4 门禁命令清单（照 #140 §3）

每条命令的通过判据与来源：

| 步 | 命令 | 通过判据 | 来源 |
|---|---|---|---|
| 0 | `git status --porcelain data/annotations/structs/UI3DModelNode.json && sha256sum data/annotations/structs/UI3DModelNode.json` | status 空；sha 记入批台账 | #140 §2 |
| 1 | 应用 §2.3 diff | `json.load` 可解析 | — |
| 2 | `python3 pipeline/check_annotations.py` | 末行 `0 new errors + 34 frozen(advisory), 110 warnings — PASS`，RC=0 | `pipeline/check_annotations.py:2549-2563` |
| 3 | `python3 tools/run_apply_export_idalib.py` | RC=0、FATAL=0；`asm/pal3/ida_structs.json` mtime 晚于注解改动 | CLAUDE.md 全链检查 |
| 4 | `PROBE_ONLY=UI3DModelNode.cpp python3 pipeline/probe_compile.py s2 --out /tmp/probe_UI3DModelNode.json` | 该单元 ok，错误多重集与批前逐条相同 | `pipeline/probe_compile.py:157-178`（`PROBE_ONLY` 解析 :163-164，basename 匹配 :173-174） |
| 5 | `python3 pipeline/cli.py probe all` | 无 new_failures/new_errors；ok 不低于 `data/status/baselines/latest.json` | `pipeline/cli.py:942-951` |
| 6 | `python3 pipeline/cli.py match` | `[L1 ratchet] previous 204 -> current >= 204`；不得 `--rebaseline` | `pipeline/cli.py:788-800` / `:719-722` |
| 7 | `git add … && git commit` | 单批单 commit，message 引卡号+证据 | #140 §2 |

当前基线（本卡读取时点 2026-12-01 01:39）：check `0 new errors + 34 frozen(advisory), 110 warnings — PASS`；`s4_baseline` L1=204、semantic=12、symbols=1348、matched=1232、partial=882。

## §5 单条回退（N 条失败时只回退这 N 条）

1. 把失败条目的 `known_members[off]` **整块换回** §2.3 的「旧值」（成功条目保留）。
2. `python3 pipeline/check_annotations.py` → `0 new errors + 34 frozen — PASS`。
3. `python3 tools/run_apply_export_idalib.py` → RC=0 FATAL=0（**注解回滚≠IDB 回滚**，必须重跑）。
4. `PROBE_ONLY=<Cls>.cpp python3 pipeline/probe_compile.py s2 --out /tmp/probe_<Cls>_rb.json` → 该单元 ok。
5. `python3 pipeline/cli.py probe all` → 无 new_failures/new_errors。
6. `python3 pipeline/cli.py match` → `previous 204 -> current 204`。
7. 重新 commit（只含保留的成功条目）。

整批中止（任一门槛退化）：`git checkout -- data/annotations/structs/UI3DModelNode.json` 回批前 sha，再重跑步骤 2–6。依据 `docs/audit/2026-12-01-naming-batch-protocol.md` §4。

## §6 复现本执行包

```bash
# 1. 读 Top20 取 rank1-5
python3 - <<'EOF'
import json
d=json.load(open('data/status/naming_top20_packets_20261201.json'))['packets']
for p in d[:5]: print(p['rank'], p['cls'], p['offset'], p['placeholder_name'])
EOF

# 2. 复核入选条 A 级证据（asm 原样输出）
sed -n '268195,268200p' original/PAL3.exe.asm

# 3. 复核剔除条证据
python3 - <<'EOF'
import json
for f,ln in [('UITitle_JDHY_DestroyPagesvoid_004b01d0',46),('UITitle_JDHY_DestroyPagesvoid_004b01d0',47),
             ('UITitle_JDHY_DestroyPagesvoid_004b01d0',48),('CCBUIPanel_CCBUIPanelvoid_004460d0',5)]:
    src=json.load(open(f'asm/pal3/decomp/{f}.json'))['decompiled_c'].splitlines()
    print(f,ln,src[ln-1].strip())
EOF

# 4. 确认零落地
git status --porcelain data/annotations/structs/UI3DModelNode.json || true
```

## §7 边界

- 只在 `docs/audit/2026-12-01-naming-batch1-plan.md` 与 `data/status/naming_batch1_plan_20261201.json` 写；`data/annotations/` 未改（现场 `M UIButton.json` 是 #123 一行改动，非本卡）。
- 未跑 apply/export/codegen/probe/match；未 commit。
- 本批 N=1 是筛选结果，不是凑数；其余 4 条等各自 A 级证据（见 §3 末尾「要进批次需…」）。
