# #762：#759 簇落地结论（top20 成员表位移）

结论：**0 条可稳定落地的成员表修正**；逐簇阻断原因与下一批判据如下。附录（逐字节取证与完整表）：`docs/audit/2026-12-14-cluster-top20.md`。

## 人口（口径）

- 文件：`data/status/layout_shift_clusters.json`，`generated_at=2026-12-14T21:10:00+08:00`，`source_sha256` 前 16 位见文件。
- 全量：`strict_functions=268`、`strict_clusters=121`、`singleton_clusters=80`、top20 覆盖 207 函数（`population.total=2697`、`remaining=2655`、`partial=2704`）。
- 剔除规则（checklist2）：`Δ % 4 != 0` 的簇（如 rank15 Δ=-1）不属成员表位移，不计入可落地。

## 逐簇判定

| rank | Δ | 函数数 | 类数 | 代表函数 | 判定 |
|---|---|---|---|---|---|
| 1 | +4 | 77 | 34 | CEffectSystem::ResetEffectPool | 跨 34 类，非单一成员表 |
| 2 | -4 | 22 | 多类 | RoleSystem::AddVec3ToTarget | 跨类 |
| 3 | +8 | 20 | 多类 | Camera::IsTransitioning | 跨类 |
| 4 | -8 | 17 | 多类 | Camera::IsTransitioning | 与 rank3 同一函数反向对，配对噪声 |
| 5 | +152 | 13 | 8 | StateUI::CallSlotMethod | 跨类 |
| 6 | -12600224 | 11 | 多类 | RoleSystem::ForceStopRole | 绝对地址/base 失配（0xc05f60 vs 0x1bc0），噪声 |
| 7 | +184 | 11 | 1（CCBStage） | CCBStage::StartSubTask | 单类，但代表对比较不同成员（[esi+0x2b] vs [esi+0xe3]；IDB/注解均无该两偏移成员） |
| 8–14 | +28/+344/-152/+16/+20/-16/+12 | 4–10 | 多类 | RenderTarget2/Scene/… | 跨类或绝对/栈帧差 |
| 15 | -1 | 4 | 多类 | UICaption::RenderContent | Δ 非 4 倍数，剔除 |
| 16–20 | +2760/+548/-36/-548/-40 | 3–4 | 多类 | CCBSystem/ChoseCompose/… | 跨类或大 Δ（>256） |

完整 20 行与原文→编译指令对照见附录 §5。

## 阻断原因

1. **配对未绑定成员**：clusters 由「同函数 ≥2 处 mem-disp 对，同 Δ」生成，但未要求两次访问是同一成员/同一访问形；top20 的代表对常是不同语句的不同字段（rank7）。
2. **跨类分布**：成员表位移应集中在单一类继承链；rank1 跨 34 类、rank5 跨 8 类，说明更像编译期寄存器/堆栈布局差异或全局数组元素差。
3. **绝对/基址失配**：rank6 的 `0xc05f60` vs `0x1bc0` 属重定位/基址噪声；`|Δ|>4096` 一律不可当成员位移。
4. **非 4 倍数**：rank15 Δ=-1，按 checklist2 直接剔除。

## 下一批判据（建议）

- 要求同 `this->member`（或同 `base+index*scale` + 同字段名）配对，而非仅 disp 对；
- 单类集中度 ≥60%（同一继承链）；
- `|Δ| ≤ 256` 且 `Δ % 4 == 0`；
- 先跑 `tools/check_header_vs_idb_layout.py` 的成员偏移对照（#760 已建）取候选，再回 clusters 验证。

## 门禁

未改任何注解；`S2 231/231`、`check 0 new errors/8 warnings — PASS`、`L1 552`（≥552）、`partial 2704`（≤2704）。
