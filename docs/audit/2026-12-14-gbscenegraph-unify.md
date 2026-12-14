# gbSceneGraph 两套布局统一（#758）

## 1. 定谳（以二进制为准 → IDB 侧）

`asm/pal3/ida_structs.json` 与 `data/annotations/structs/gbSceneGraph.json` 的 size = **0x106B8**，
`pnodebuf gbOctreeNode*[4096] @ 0x4008`。`include/gbengine/gbSceneGraph.h` 原为另一套
（PAL3A 时代）：`pnodebuf char[2048] @ 0x4B30`，且 `matrixPool[256]` 覆盖 0x0B14..0x4B14。

二进制旁证（原文，`original/PAL3.exe.asm`）：

```
0x46ddc0  lea edi,[ebp+0x4008]
0x46f031  lea eax,[esi+edx*4+0x4008]
0x46f932  lea ebx,[esi+0x4008]
```

三处都是「基址 +0x4008、按元素 *4 索引」，与 IDB 的 `gbOctreeNode*[4096]` 一致；
全二进制没有 `[reg+0x4b30]` 的访问。`docs/audit/2026-12-14-rolestatepanel-attribution.md:11,82`
也给出同一结论：`0x4B2C = 0x4008 + 713*4` 正是 Hex-Rays 渲染 `pnodebuf[713]` 的落点。

## 2. 改动（只改头部，注解已是目标布局）

`include/gbengine/gbSceneGraph.h` 的 `gbSceneGraph` 成员表按 IDB 重写为：
`pAllRObj@0x0 index[4096]@0x4 CurRObjPos@0x4004 pnodebuf gbOctreeNode*[4096]@0x4008
pOctree@0x8008 pSceneRoot@0x800C pAllShadowObj[16]@0x8010 nShadowObj@0x8610
pAllVolMod[256]@0x8614 VolModXform[256]@0x8B14 nVolModNode@0xCB14 pGfxMgr@0xCB18
pSkyBox@0xCB1C pShadowQuadEffect@0xCB20 pCamera@0xCB24 pBladeMgr@0xCB28
m_WaterNode[128]@0xCB2C m_nWaterNode@0x1031C m_CVDNode[8]@0x10320 m_nCVDNode@0x10690
m_renderOctree@0x10694 m_renderWater@0x10695 m_bAttachSceneWater@0x10696`；
方法声明不动；文件内加 `sizeof(gbSceneGraph)==0x106B8` 的负数组断言，注释记录旧名映射
（`renderObjPool→pAllRObj`、`volModNodes→pAllVolMod`、`matrixPool→VolModXform` 等）。

`data/annotations/structs/gbSceneGraph.json` 的 `pnodebuf` 条目 `evidence_level` 由 unverified 升为
**A**，source 记三处 `lea` 原文。

## 3. 编译影响面

`pal3/src` 按名引用该结构的字段只有：`pnodebuf`(14 处)、`pGfxManager`/`pCamera`/`pBladeMgr`(各 1)。
新布局保留这三个名字；旧名映射写进头注释，后续按名报错可一处查到对应新名。

## 4. 复测（同一工作树，`probe s2` + `match`）

| 指标 | 改前 | 改后 |
|---|---|---|
| S2 | 231/231 | **231/231** |
| L1 | 551 | **552** |
| partial | 2708 | **2707** |
| `RoleStatePanel::SetEquipSlotData 0x4a4fc0` | partial，`0x2CD` 位移（`bSceneActive` vs `pnodebuf[713]`） | **不在 partial 列表（已字节一致）** |
| `0x46ddc0/0x46f031/0x46f932` 三个 pnodebuf 使用点 | 均为 L1 | **均为 L1（无 partial 条目）** |

check 尾行：`0 new errors, 8 warnings — PASS`（初次因头部中文注释行尾 DBCS 触发
`DBCS-SPLICE`，已用 `tools/fix_vc6_dbcs_comment_splice.py` 修正后复跑）。

## 5. 复跑

```
python3 pipeline/cli.py probe s2
python3 pipeline/cli.py match
python3 pipeline/cli.py check --no-write
```
