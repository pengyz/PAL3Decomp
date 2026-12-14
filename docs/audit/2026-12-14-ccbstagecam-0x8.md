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

- 改动（写域内，最小 diff）：`data/annotations/structs/CCBStageCam.json` 删除 `vtables` 块（1 行 `{"addr":"0x0056fd78",...}`，1 增 14 删；备份 `/tmp/ccb755.bak`）。效果：类头不再发 `virtual ~CCBStageCam();`。
- 门禁（原文）：
  - `/tmp/cg755.log:327  S2 cpp: 231/231 ok | own-fail 0 | imported-only 0  (18s)`
  - `/tmp/check755.log:91  0 new errors, 8 warnings — PASS`
  - `/tmp/match755.log:269 [L1 ratchet] previous 551 -> current 551`
  - `/tmp/match755.log:271 [L1 ratchet] population: previous matched=3490/3862 -> current matched=3489/3861`
- `LerpToTarget`：`n_diff 5 → 3`，`first_diff 464`，`semantic_match=true`。
- CCBStageCam 单元：`funcs 33→32、matched 30→29、L1 3、partial 27→26`。减少的 1 个函数是删除式 dtor `??_GCCBStageCam@@UAEPAXI@Z`：本科不再发 `virtual` 槽 dtor 后，MSVC 不再合成 scalar deleting dtor，故该符号不再出现（`carrier unpaired` 名单含 `??1/??_GCCBStageCam`）。这是本改动的**已知代价**，不是新编译错误。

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
