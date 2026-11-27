# #72 正名第二批：10 个 emitter/particle graph 类（各 5,300B）

日期：2026-11-28　卡号：#72（tsk_01M8ER3S4Q0XSAX25BVCED）
写域：`data/annotations/structs/{elelife,direction,rotation,sizemulti,rgbcolor,elerandvec,vertexalpha,emissionrate,rotmulti,size}_*_graph.json`

## 0. 结论

10 个类同属一个「5,300B 曲线/关键帧容器」族：结构定界到 **A 级**（`RenderTarget::LoadFromFile` 的逐段读序与 `binary_size=5300` 精确闭合，宿主 `sg_emitter`/`sg_particle` 按 0x14B4 步进嵌入），但**没有任何字段级语义锚点**（类方法只把整块指针传给 `RenderTarget::LoadFromFile`，无逐字段访问；PDB 中这 10 个类成员数为 0）。

因此本卡**不新增任何成员名**（命名铁律禁止编造），保留原有 `_tail_000 char[5300]`，在该成员的 `note` 里写入结构定界证据与「不拆分、不硬起名」的理由，并标 `evidence_level: A`。这对应卡面①的「逐个点名保留并写清缺哪种证据」。

## 1. 证据链

1. `asm/pal3/decomp/*sg_emitter_Render*.json`：每个 graph 子对象都以
   `RenderTarget::LoadFromFile((RenderTarget *)&this-><x>_graph, nVal)` 整块传入。
2. `asm/pal3/decomp/RenderTarget_LoadFromFile*.json` 的读序（相对 graph 基址）：
   `+0x000/4`、`+0x004/4`、`+0x008/0x40`、`+0x048/0x80`、`+0x0C8/0xC`、`+0x0D4/0xC`、`+0x0E0/0x2D0`、`+0x3B0/0x2D0`、`+0x680/0xE34`
   合计 `0x14B4 = 5300`，与 `binary_size` 精确闭合。
3. 宿主布局：`sg_emitter`（32,088B）嵌 6 个（0xB4 / 0x1568 / 0x2A1C / 0x3ED0 / 0x5384 / 0x6838）；`sg_particle`（21,572B）嵌 4 个（0x174 / 0x1628 / 0x2ADC / 0x3F90）；步长恒为 `0x14B4`。
4. PDB：10 个类 `kind=union size=5300`、`data_members` 为空 ⇒ 无名字可借。

## 2. 逐类处理表

| 类 | binary_size | 处理 | 说明 |
|---|---|---|---|
| elelife_emitter_graph | 5300 | 保留 `_tail_000`，note 追加结构定界 + `evidence_level: A` | 九段读序闭合，无字段锚点 |
| direction_emitter_graph | 5300 | 同上 | 同上 |
| rotation_particle_graph | 5300 | 同上 | 同上 |
| sizemulti_emitter_graph | 5300 | 同上 | 同上 |
| rgbcolor_particle_graph | 5300 | 同上 | 同上 |
| elerandvec_emitter_graph | 5300 | 同上 | 同上 |
| vertexalpha_particle_graph | 5300 | 同上 | 同上 |
| emissionrate_emitter_graph | 5300 | 同上 | 同上 |
| rotmulti_emitter_graph | 5300 | 同上 | 同上 |
| size_particle_graph | 5300 | 同上 | 同上 |

改动量：10 个文件、`30 insertions(+), 20 deletions(-)`；只动 `note` 与新增 `evidence_level` 两处，未删成员、未改 `binary_size`、未改类型。

## 3. 仍缺的证据（要真正拆字段需要什么）

- `RenderTarget::LoadFromFile` 里九段各自对应哪个语义（如关键帧数/插值类型/曲线点数）：需要**该类自己的读取循环**或**字符串/错误信息引用**才能定名；当前语料里不存在（10 个类 `methods={}`，无自有方法）。
- 若要按「族 + 序号」统一命名（卡面允许），仍需每段至少一个语义锚点，否则只是把 `_tail_000` 换成另一个无证据名字，违反命名铁律，故不采用。

## 4. 读数（按 lead 口径：窗口不干净就写「未取干净读数」）

- `check_annotations`：本卡**写入时**实测 `0 new errors + 34 frozen(advisory), 116 warnings — PASS`。
  之后复跑变红，已查明是**外部并发改动**：#76 在 `data/annotations/globals.json`（mtime 2026-11-28 01:04:07）注册 `0x0056f314`（`off_56F314`），与 `data/annotations/literal_pool.json:30865` 同址互斥，报
  `ERROR: POOL-GLOBAL-MUTEX: 0x0056f314 同时存在于 literal_pool.json 和 globals.json`。
  本卡 10 个 JSON 全部不含该地址；01:21–01:30 每 30 秒复跑，新错数在 1→2→31 间波动，证明工作树当时正被多方同时编辑。**该红不归 #72，需 #76 把条目移入 literal_pool 或撤销。**
  同期并行线改 `StateUI.json`（mtime 01:30:45，288+/455−）后，check 变为 `31 new + 34 frozen`：1 条本节的 `0x0056f314` + **30 条 StateUI N13a 契约断**。本卡 10 个 graph JSON 对 `0x0056f314` 命中 0、对 StateUI 也 0，31 条全部在本卡写域外。
- `probe all`：01:02:34 实测 `229 单元 / ok 160 / fail_own 69 / 错误合计 584`（与 lead 基线一致）。
- `match`：**未取干净读数**。窗口内多次尝试均被其他 agent 的 `codegen all` 清空重建 `pal3/src` 打断（`find pal3/src -name '*.cpp'` 在 229 ↔ 108 ↔ 2 之间跳变）；读到的 `L1 196` 与 `L1 117` 分别来自他人完整链产物与我方撞上中间态的运行，均不作本卡读数。按 lead 口径如实记为「未取干净读数」。
  需要说明的机理：本卡只改 `note`／`evidence_level` 两个字段，不进入 codegen 生成物，因此结构上不可能改变 L1 或 population。

## 5. 复跑命令

```bash
python3 pipeline/check_annotations.py
python3 pipeline/cli.py probe all
python3 pipeline/cli.py match        # 单跑；跑前跑后 ps 均空才算干净
git diff --stat -- data/annotations/structs/*_graph.json
```
