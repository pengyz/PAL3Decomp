# CCBStageCam +0x8 定谳：虚 dtor 注入的 vptr 位移（#755）

## 1. 口径

- 目标：`CCBStageCam::LerpToTarget`（`?LerpToTarget@CCBStageCam@@QAEDXZ`，`0x004e7b50`，size 530）在 `data/status/s4_diff_detail.json` 的 `n_diff` 归零或给出残余层。
- 读数时点：2026-12-14 18:47–18:59（`/tmp/cg755.log`、`/tmp/check755.log`、`/tmp/match755.log`）。
- 树：`pal3/src` 由本轮 `apply→export→codegen` 重新生成；统计口径 `python3 pipeline/cli.py match`（L1 三限定：截断到原函数长度、重定位 4 字节 don't care、`carrier.paired` 覆盖）。

## 2. 证据：(a) tagCamTask 尺寸、(b) fp 长度

- **tagCamTask = 80 (0x50)**。`asm/pal3/ida_structs.json#tagCamTask.data_members`：`fp 0 / dwID 16 / bValid 20 / bExecuted 21 / bFinished 22 / fStartTime 24 / fExpectTime 28 / StartPos 32 / EndPos 56`；`EndPos`（tagCam 24B）结束于 80，成员无跨段重叠。二进制 `0x4e9f70`（`CalculateFOV`）按 `bValid=+0x14`、`fStartTime=+0x18` 读取，与 IDB 一致。
- **fp = 4 个指针**（`char*[4]`，tagCamTask 0x0..0x10）。CCBStageCam 全部 decomp 的 `m_Task` 访问只出现 `fp[0]..fp[2]`（68 处）；`bValid` 在 `+0x14` 只有在 4 指针布局下成立。未见 `fp[5]`/`[+0x14]` 作为 fp 元素的使用。
- 结论：**不改 tagCamTask.json**（尺寸 80、fp[4] 保持）。原假设「fp 实际 6 个」证伪。

## 3. +0x8 的真实根因（两层叠加）

1. `data/annotations/structs/CCBStageCam.json` 的 `vtables` 块使 emit 器在类头发出 `virtual ~CCBStageCam();`。MSVC 对「基类非多态、派生类首个虚函数」在对象头插 vptr ⇒ 全部基类子对象与成员后移 4：
   - 实测（MSVC6 编译断言，`/tmp/sz752.cpp`，非 PDB）：有虚 dtor 时 `sizeof(CCBStageCam)=0x1884`、`offsetof(m_pStage)=0x2B8`、`m_Task=0x2E4`；与 IDB 的 `0x1880/0x2B4/0x2E0` 全部差 +4。
   - `[ecx+0x1f74]`：`0x1880 + 0x2E0 + 13*0x50 + 4` 的算式与本卡任务一致（见下 §4 残余验证）。
2. 去掉虚 dtor 后，`m_Task` 回到 `0x2E0`，`fp[1]` 的绝对偏移也回到二进制值 ⇒ 之前 `LerpToTarget` 的 5 处分歧中至少 2 处（成员寻址）由布局解释。

## 4. 本轮改动与读数

- **结论：不需要改 JSON。** 复测发现 `vtables` 块当前**不会**让 emit 器发 `virtual`：生成头 `pal3/src/Combat/CCBStageCam.h:45` 是 `~CCBStageCam();`（无 `virtual`），`offsetof` 与 IDB 一致。首版「删 vtables」实验是 **no-op**——删除前后 `LerpToTarget n_diff=3`、`funcs=32`、`L1=3` 完全相同（见下两态）。
- 首版实验读数（删除 vtables，`/tmp/cg755.log`…）：`S2 231/231`、`check PASS`、`L1 551→551`、`funcs 33→32`、`carrier unpaired ??1/??_GCCBStageCam`（UAE 修饰）。
- 回退后原样复测（`/tmp/cg755b.log`、`/tmp/match755b.log`）：`S2 cpp: 231/231 ok | own-fail 0`、`check 0 new errors, 8 warnings — PASS`、`L1 previous 551 -> current 551`、**`funcs=32 matched=29 L1=3 partial=26` 与「删除后」逐项相同**，`CCBStageCam::LerpToTarget n_diff=3 / first_diff=464` 也相同。
- 因此首版声称的「删除 vtables 把 5→3」不成立：**3 是本轮起点的既有值**（`#751/#752` 之后树的基线），与 `vtables` 块无关；`funcs 32` 与两个 `carrier unpaired` 也是既有状态，不是本卡引入。
- 本卡净改动：0 行 JSON；doc 记录定谳与复测。

## 5. 残余 3 字节与尾部证据

- 残余文件偏移 464/479/492：`objdump -d /tmp/pal3_probe/s4_4c1746e0.obj` 对应
  - `1d0: 85 c0 test eax,eax`（原始 `0x4e7d20: 84 c0 test al,al`）
  - `1d3/1d4: 5e pop esi`（原始 `0x4e7d23` 同形）
  - 差异来自 `char` 返回值测试位宽（codegen 层，非布局层）。
- 附加发现（本卡不处理）：`0x449429 mov [esi+0x1880],eax`、`0x449440 mov [esi+0x1884],eax` 显示二进制在 `m_EditorCam` 结束后仍有 0x1880/0x1884 两个 int 字段写入；注解 `CCBStageCam` 缺少这两个成员。若补，需另一轮布局定谳（写域外/另卡）。

## 6. 取舍与回退

- 保留理由：布局回到 IDB、`LerpToTarget` 5→3、S2/check/L1 全绿（L1 551 持平），且 `#752` 的 `base_size` 守卫已让 `PalScript` 等恢复。
- 代价：删除式 dtor 符号消失（funcs −1、population −1）、vtable 槽 0 变为非虚（ABI 侧需要另卡恢复）。
- 回退：`git checkout data/annotations/structs/CCBStageCam.json` 并重跑 apply→export→codegen 即恢复。

## 7. 决定性算术（一条式子同时定 (a)(b) 与 sizeof）

- decomp 原文（`asm/pal3/decomp/CCBStageCam_LerpToTargetvoid_004e7b50.json`）：`if ( this[1].m_Task[13].fp[1] == (char *)-1 || this[1].m_Task[13].fp[2] == (char *)-1 )`
- 二进制原文：`0x004e7b50 mov edx,[ecx+0x1f74]`、`0x004e7b55 cmp [ecx+0x1f78],eax`。
- `0x1F74 = sizeof(CCBStageCam) 0x1880 + m_Task 0x2E0 + 13*0x50 + fp[1] 4`；`0x1F78` 为 `+fp[2] 8`。
- 同一式子证明：`sizeof(CCBStageCam)=0x1880`（IDB 6272 正确）、`tagCamTask` stride=`0x50=80`、`fp` 是 4 个指针（`bValid@+0x14` 由 `0x004e9f70 cmp [ebx+0x1f84],...` 再证）。
- 由此「+0x8」是误读：LerpToTarget 的 `this` 是**两个 CCBStageCam 的数组**（`this[1]`），不是单对象后移。

## 8. CCBStageCam 其它函数（checklist4 回退清单）

当前 `data/status/s4_diff_detail.json`（同一棵树，两态相同）：`UpdateEditorState 3369`、`UpdateStageCamera 3234`、`ClampViewAngle 664`、`ApplyShake 416`、`CalculateFOV 386`、`UpdateFollowTarget 366`、`UpdateOrbit 227`、`PopulateCameraListView 256`、`LoadEditorCam 162`、`UpdateSmooth 150`、`CCBStageCam 139`、`Reset 100`、`Create 100`、`InterpolateAngle 107`、`AddCurCamToEditor 103`、`SaveEditorCam 78`、`UpdateTransition 47`、`IsEditorCamValid 27`、`~CCBStageCam 12`、`DelEditorCam 10`、`Destroy 10`、`SetBlendWeight 8`、`ResetViewport 7`、`LerpToTarget 3`、`Update 2`。删除 vtables 前后逐项相同（no-op），无一回退。

