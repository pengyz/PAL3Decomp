# #245 adjthunk 残名批次 2（按类清零）

范围：`WeatherEffectNode` / `ParticleVisNode` / `RenderTargetNode` / `ScreenEffectRingNode`；其余 1 条/类只给处置，不改（不在本卡写域）。

## WeatherEffectNode（39 处 name/slot）

| 位置 | 地址 | 新名 |
|---|---|---|
| method | `0x00542072` | `EnableShadow_542072` |
| method | `0x00542078` | `GetAABBox_542078` |
| method | `0x0054207e` | `GetBoundSphere_54207e` |
| method | `0x00542084` | `Reset_542084` |
| method | `0x0054208a` | `Update_54208a` |
| method | `0x00542090` | `Attach_542090` |
| method | `0x00542096` | `AttachSelf_542096` |
| method | `0x0054209c` | `RenderShadowVolume_54209c` |
| method | `0x005420a2` | `Render_5420a2` |
| method | `0x005420a8` | `Compute_5420a8` |
| method | `0x005420ae` | `GetEffectOnPoint_5420ae` |
| method | `0x005420b4` | `GetBoundSphere_5420b4` |
| method | `0x005420ba` | `GetType_5420ba` |
| method | `0x005420c6` | `Update_5420c6` |
| method | `0x005420cc` | `Draw_5420cc` |
| slot0x0056a66c[1] | `0x005420a2` | `Render_5420a2` |
| slot0x0056a66c[2] | `0x0054209c` | `RenderShadowVolume_54209c` |
| slot0x0056a66c[3] | `0x00542096` | `AttachSelf_542096` |
| slot0x0056a66c[4] | `0x00542090` | `Attach_542090` |
| slot0x0056a66c[5] | `0x0054208a` | `Update_54208a` |
| slot0x0056a66c[6] | `0x00542084` | `Reset_542084` |
| slot0x0056a66c[7] | `0x0054207e` | `GetBoundSphere_54207e` |
| slot0x0056a66c[8] | `0x00542078` | `GetAABBox_542078` |
| slot0x0056a66c[9] | `0x00542072` | `EnableShadow_542072` |
| slot0x0056a66c[11] | `0x005420ba` | `GetType_5420ba` |
| slot0x0056a66c[12] | `0x005420b4` | `GetBoundSphere_5420b4` |
| slot0x0056a66c[13] | `0x005420ae` | `GetEffectOnPoint_5420ae` |
| slot0x0056a66c[14] | `0x005420a8` | `Compute_5420a8` |
| slot0x0056a66c[17] | `0x005420cc` | `Draw_5420cc` |
| slot0x0056a66c[19] | `0x005420c6` | `Update_5420c6` |
| slot0x0056a694[1] | `0x005420ba` | `GetType_5420ba` |
| slot0x0056a694[2] | `0x005420b4` | `GetBoundSphere_5420b4` |
| slot0x0056a694[3] | `0x005420ae` | `GetEffectOnPoint_5420ae` |
| slot0x0056a694[4] | `0x005420a8` | `Compute_5420a8` |
| slot0x0056a694[7] | `0x005420cc` | `Draw_5420cc` |
| slot0x0056a694[9] | `0x005420c6` | `Update_5420c6` |
| slot0x0056a6a8[2] | `0x005420cc` | `Draw_5420cc` |
| slot0x0056a6a8[4] | `0x005420c6` | `Update_5420c6` |
| slot0x0056a6b4[1] | `0x005420c6` | `Update_5420c6` |

## ParticleVisNode（13 处 name/slot）

| 位置 | 地址 | 新名 |
|---|---|---|
| method | `0x00542108` | `Render_542108` |
| method | `0x005420f6` | `Attach_5420f6` |
| method | `0x005420f0` | `Update_5420f0` |
| method | `0x005420e4` | `GetBoundSphere_5420e4` |
| method | `0x005420ea` | `Reset_5420ea` |
| method | `0x005420fc` | `AttachSelf_5420fc` |
| slot0x0056a784[1] | `0x00542108` | `Render_542108` |
| slot0x0056a784[2] | `0x00542102` | `RenderShadowVolume_542102` |
| slot0x0056a784[3] | `0x005420fc` | `AttachSelf_5420fc` |
| slot0x0056a784[4] | `0x005420f6` | `Attach_5420f6` |
| slot0x0056a784[5] | `0x005420f0` | `Update_5420f0` |
| slot0x0056a784[6] | `0x005420ea` | `Reset_5420ea` |
| slot0x0056a784[7] | `0x005420e4` | `GetBoundSphere_5420e4` |

## RenderTargetNode（3 处 name/slot）

| 位置 | 地址 | 新名 |
|---|---|---|
| method | `0x0054210e` | `GetBoundSphere_54210e` |
| slot0x0056f4b0[6] | `0x00542114` | `Reset_542114` |
| slot0x0056f4b0[7] | `0x0054210e` | `GetBoundSphere_54210e` |

## ScreenEffectRingNode（3 处 name/slot）

| 位置 | 地址 | 新名 |
|---|---|---|
| slot0x0056f580[2] | `0x00542102` | `RenderShadowVolume_542102` |
| slot0x0056f580[6] | `0x00542114` | `Reset_542114` |
| slot0x0056f580[7] | `0x0054210e` | `GetBoundSphere_54210e` |

## IAT 槽解析（3 条样本 + 批量规则）

规则：thunk 体恒为 `ff 25 <slot>`（`jmp ds:slot`）→ 读 PE 导入表，槽 RVA=slot−0x400000 对应的 Hint/Name 就是导入符号。

| thunk VA | 体（cache 原文） | IAT 槽 | 导入符号 | 命名 |
|---|---|---|---|---|
| `0x542072` | `ff 25 18 a5 56 00` | `0x56A518` | `?EnableShadow@gbGeomNode@@UAEXH@Z` | `EnableShadow_542072` |
| `0x542078` | `ff 25 14 a5 56 00` | `0x56A514` | `?GetAABBox@gbGeomNode@@UAEHPAUgbAABBox@@@Z` | `GetAABBox_542078` |
| `0x54207E` | `ff 25 10 a5 56 00` | `0x56A510` | `?GetBoundSphere@gbGeomNode@@UAEXPAUgbSphere@@@Z` | `GetBoundSphere_54207e` |
| `0x5420F0` | `ff 25 7c a2 56 00` | `0x56A27C` | `?Update@gbParticleEffect@@UAEXXZ` | `Update_5420f0` |
| `0x5420F6` | `ff 25 80 a2 56 00` | `0x56A280` | `?Attach@gbParticleEffect@@UAEHPAVgbRenderEffect@@@Z` | `Attach_5420f6` |
| `0x542108` | `ff 25 8c a2 56 00` | `0x56A28C` | `?Render@gbParticleEffect@@UAEXPAUgbRenderInfoObj@@@Z` | `Render_542108` |
| `0x54210E` | `ff 25 a4 a3 56 00` | `0x56A3A4` | `?GetBoundSphere@gbVisNode@@UAEXPAUgbSphere@@@Z` | `GetBoundSphere_54210e` |
| `0x542102` | `ff 25 88 a2 56 00` | `0x56A288` | `?RenderShadowVolume@gbVisNode@@UAEXPAUgbRenderInfoObj@@@Z` | `RenderShadowVolume_542102` |
| `0x542114` | `ff 25 a8 a3 56 00` | `0x56A3A8` | `?Reset@gbVisNode@@UAEXM@Z` | `Reset_542114` |

## 其余 8 类 / 9 条 name·slot 的可执行处置（本卡不改，下一张卡直接接）

| 类 | VA | 体形 | 建议新名 | 下一张卡怎么做 |
|---|---|---|---|---|
| `UICaption` | `0x004506c0` | `83 e9 48; e9 …` → `0x450370` | `~UICaption_450370` | 与 #242 的 dtor 伴生对（`0x450390` 完整形 + `0x450370` 删除形）同卡改，避免一址两名 |
| `PalScriptWaitObj` | slot0 `0x0044ab40` | `sub ecx,0x44; jmp 0x44a7d0` | `~UICaption_44a7d0` | 该表把 `~UICaption` 删除形错挂到 PalScriptWaitObj，改名前先做「一址一归属」裁定（表归属卡） |
| `Role` | `0x0041be20` | `sub ecx,0x38; jmp 0x411bd0` | `~Role_411bd0` | 与 `0x411bd0`（`??_GRole`）同卡改名，`declaration_only` 一起补 |
| `CEffect` | `0x004c88b0` | `sub ecx,?; jmp 0x4c7150` | `UpdateFrame_4c7150` | 与 `CEffExplosive::UpdateFrame` 的 thunk 批（若还有同目标）合并处理 |
| `CEffMeteor` | `0x004cd9f0` method+slot | `sub ecx,?; jmp 0x4cbfc0` | `UpdateFrame_4cbfc0` | 同卡改 method 与 slot 两处，改后 grep 该文件 `adjthunk` 归零 |
| `CEffGrid` | `0x004cb340` | `sub ecx,?; jmp 0x4c9ed0` | `UpdateFrame_4c9ed0` | 同上；注意它是 `slot_5_adjthunk`（占位体），同时把 `slot_5` 消掉 |
| `CEffQuad` | slot0 `0x004d3220` | `sub ecx,?; jmp 0x4d17d0` | `UpdateFrame_4d17d0` | 目标 `0x4d17d0` 当前仍是 `sub_`，改名时同时给它定名（本卡写域外） |
| `SceneVisNode` | slot `0x00542120` | `ff 25 a0 a3 56 00` → `0x56a3a0` | `Attach_542120` | 同址已被 `CScreenModeNode.Attach_542120` 占名（#243 已定），该 slot 只是宿主表引用；改 slot 名需在 `SceneVisNode` 自己的文件做，跨文件同址必须与 `CScreenModeNode` 一致，避免一址两名 |

## 与 #243 台账的口径差（45 vs 39，非漏项）

#243 台账按 `grep -rn 'adjthunk'` **行数**计（含 `source`/`name_note` 叙述），`WeatherEffectNode` 记 45；本卡按 **name/slot 键**计：method 15 + slot 24 = **39**，其余 6 行是 source 叙述。`ParticleVisNode` 同理（台账 14 = name/slot 13 + 1 行叙述）。白砚复验时按本文件 §验证 的 name/slot 判据即可。

## 验证

按类分批：每类改完立刻跑一次 `check_annotations`（同一命令，连续执行）：

```
# WeatherEffectNode 之后
0 new errors + 22 frozen(advisory), 113 warnings — PASS
# ParticleVisNode 之后
0 new errors + 22 frozen(advisory), 113 warnings — PASS
# RenderTargetNode 之后
0 new errors + 22 frozen(advisory), 113 warnings — PASS
# ScreenEffectRingNode 之后（首次读到 1 new，系并发写盘瞬时态；立即复跑）
0 new errors + 22 frozen(advisory), 112 warnings — PASS
```

终点判据：

```
$ python3 - <<'PY'
for c in ['WeatherEffectNode','ParticleVisNode','RenderTargetNode','ScreenEffectRingNode']:
    d=json.load(open(f'data/annotations/structs/{c}.json'))
    print(c, sum('adjthunk' in m['name'] for m in (d.get('methods') or {}).values())
              + sum('adjthunk' in s.get('name','') for t in d.get('vtables',[]) for s in t.get('slots',[])))
PY
WeatherEffectNode 0
ParticleVisNode 0
RenderTargetNode 0
ScreenEffectRingNode 0
```

`source`/`name_note` 里的 `adjthunk` 保留：它们是对「这曾是机制命名、现按导入符号正名」的历史说明，属叙述层；name/slot 已是语义名，不会进符号表或 vtable 打印。
