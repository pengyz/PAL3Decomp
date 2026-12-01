# RoleCamera C10 归因记录：m_nStackIdx@0x1c / m_nStackSize@0x20 位面重复标注

> 卡：#278 / #281（doc-only 归因）。状态：裁决与证据由承宇复核，代码由 lead 代执行 `0ef2d6663` 落地；本卡只补审计记录，不含代码改动。
> 口径：PAL3.exe 反汇编 + `asm/pal3/decomp` + 注解文件，所有读数在 2026-12-02 02:35 现场重跑。

## 0. 裁决

`RoleCamera` 的 `m_nStackIdx@0x1c` 与 `m_nStackSize@0x20` 是 **gbCamera 基类 `Viewport` 子对象内两个字节位的重复标注**（同一存储、第二视图），**删除**，不是改偏移、不是改类型。

## 1. 现场（复跑值）

```
$ sha256sum data/annotations/structs/RoleCamera.json | cut -c1-16
17c710b06373701f
$ python3 -c "import json;d=json.load(open('data/annotations/structs/RoleCamera.json'));print(len(d['known_members']),'0x1c' in d['known_members'],'0x20' in d['known_members'],d['binary_size'])"
40 False False 692
$ grep -n 'm_nStackIdx\|m_nStackSize' data/annotations/structs/RoleCamera.json   # 空
$ git status --porcelain data/annotations/structs/RoleCamera.json                 # 空
```

两键已不在文件内；`known_members` 40 个、末成员 `0x2a8`、`binary_size` 692，与基类 `gbCamera` 72B（`base_size 0x44` 即 68，`+4` 对齐后 72）无重叠。

## 2. 证据

1. **同址**：冲突区是 `gbCamera::Viewport`（`gbViewPort@0x18`，24B：x 0x18 / y 0x1c / width 0x20 / height 0x24）。`m_nStackIdx@0x1c` 与 Viewport.y 同址、`m_nStackSize@0x20` 与 Viewport.width 同址。
2. **原标注不可证**：两条均 `evidence_level: unverified`，`source` 写「PushState 的 28 步进当栈游标」。
3. **decomp 反证**：`RoleCamera::PushState`（`asm/pal3/decomp/RoleCamera_PushStatevoid_0041d410.json`）里 28 步进的受者是 `m_fCtrlYaw`：`LODWORD(this->m_fCtrlYaw) -= 28;`；全量 decomp 对 `m_nStackIdx|m_nStackSize` **0 文件命中**。
4. **计数口径**（两数都对，范围不同）：`m_fCtrlYaw` 在 PushState 单文件出现 **11 次**；在 `asm/pal3/decomp/*.json` 全量出现 **25 次 / 4 文件**（Actor_DoSceneTransition、Actor_LoadActorModel、CameraCtrl_CreateCameraUI、RoleCamera_PushState）。
5. **C10a 语义**：check 的 C10a 报「成员落入基类子对象区」，与「位面重复标注」一致；两条消失后 RoleCamera 无 C10。

## 3. 落地归因

- 执行：lead 在 02:31 用**文本级精确删除**（非 `json.dump` 重写，避免整文件行序噪声）删掉 `"0x1c"` 与 `"0x20"` 两个键，只删 12 行。
- 提交：`0ef2d6663 annotation(structs): RoleCamera 删除 m_nStackIdx/m_nStackSize 两条位面重复标注（C10 闭账）`，`git show --stat` = `RoleCamera.json | 12 ------------`。
- 本卡复跑：`sha256 17c710b06373701f`、`known_members n=40`、`has1c/has20=False`、`check` 无布局 C10。

## 4. 门禁读数

```
$ python3 pipeline/check_annotations.py 2>/dev/null | tail -1
0 new errors + 20 frozen(advisory), 114 warnings — PASS
```

`frozen` 22→20 正好是这两条 C10 消失；无新增错误。`grep C10` 唯一命中是 globals 的 `name_drift: 0x00c10d38` 提示（与本次无关）。

## 5. 边界

- 只写本 doc；未改 `data/annotations/`、未跑 codegen/probe/match。
- 本卡不含代码改动：删除已由 `0ef2d6663` 落地，summary 已注明「仅补归因」。

## 6. 复现命令

```bash
cd /home/peng/workspace/PAL3Decomp
sha256sum data/annotations/structs/RoleCamera.json | cut -c1-16
python3 -c "import json;d=json.load(open('data/annotations/structs/RoleCamera.json'));print(len(d['known_members']),'0x1c' in d['known_members'],'0x20' in d['known_members'],d['binary_size'])"
grep -rl 'm_nStackIdx\|m_nStackSize' asm/pal3/decomp/*.json | wc -l          # 0
grep -o 'm_fCtrlYaw' asm/pal3/decomp/RoleCamera_PushStatevoid_0041d410.json | wc -l  # 11（单文件口径）
grep -rho 'm_fCtrlYaw' asm/pal3/decomp/*.json | wc -l                        # 25（全量口径）
python3 pipeline/check_annotations.py 2>/dev/null | tail -1
```
