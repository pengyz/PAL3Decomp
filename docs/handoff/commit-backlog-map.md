# 工作树积压归属表与分批提交计划（#170，只读产出）

> 生成器：`docs/handoff/commit-backlog-map-gen.py`（只读 `git status --porcelain` + `stat`；不改任何被跟踪文件）。
> 行数断言：本表 403 行 = 快照 403 行。

## 0. 口径与漂移

| 时点 | 命令 | 结果 |
|---|---|---|
| 卡面记录 | — | **409 个 M**（HEAD=`09a976dd3`）|
| 本卡首测 02:11 | `git status --short \| wc -l` | **411**（353 `??` + 56 `M` + 2 子模块 `m`）|
| 冻结快照 | 见 `snap_A` | **403** |

生成时复测：`git status --short | wc -l` = 405（02:19，比冻结快照多 2 行，来自他人新写入）；本表按**冻结快照 403** 建表，新增 2 行不手填，重跑第 6 节命令即可覆盖。

漂移原因（可查）：①#169 在你测之后把 StateUI 线 7 个文件提交（`271497295`/`bb90a2e53`/`d0a577e56`），工作树从 411→403；②期间他人仍在写 `data/status/` 与 `docs/audit/`。**因此本表按实测快照 403 行建表，不按卡面 409 行裁切。**

## 1. 类别与归属分布

| 类别 | 行数 |
|---|---|
| 归档 | 227 |
| 文档 | 102 |
| 注解 | 28 |
| 状态 | 26 |
| 生成物 | 9 |
| 杂项 | 6 |
| 工具/测试 | 5 |

| 归属卡 | 行数 |
|---|---|
| #141 | 40 |
| #151/#161 | 35 |
| #52 | 23 |
| #84 | 20 |
| #161 | 19 |
| #13/#15 | 18 |
| #31 | 18 |
| #89 | 15 |
| #61 | 13 |
| #75 | 13 |
| #133/#134 | 13 |
| #120 | 12 |
| #82 | 11 |
| #128 | 11 |
| #72 | 11 |
| #113 | 10 |
| #35 | 7 |
| 管线生成 | 7 |
| #6/#8 | 6 |
| #116 | 6 |
| #23/#31 | 6 |
| 无卡号 | 6 |
| #23 | 5 |
| #110 | 5 |
| #1 | 5 |
| #52/#61/#75/#82/#83/#84/#110 | 5 |
| #156 | 5 |
| #64/#80/#126/#146/#160/#166 | 4 |
| #49 | 4 |
| #126 | 4 |

## 2. 逐文件归属表（全部 403 行）

| # | 路径 | 状态 | 类别 | 改动类型 | 归属卡 | 判据 | 可立即提交 | 备注 | mtime |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `tests/test_gbvisnode_0x44.py` | ?? | 工具/测试 | 新增用例 | #6/#8 | mtime 11-27 01:32；同批 include/gbengine/gbVisNode.h，属 codegen 类型债修复族（B 级） | 否 | 理由：需 PMO 确认随 #6/#8 补提交 | 11-27 01:33 |
| 2 | `tests/test_r4_screenfade_sizes.py` | ?? | 工具/测试 | 新增用例 | #13/#15 | 文件名 R4-ScreenFade 尺寸；对应 R4 实施卡（#13/#15） | 否 | 理由：R4 卡已 done，需补提交 | 11-27 03:28 |
| 3 | `tests/test_stage5_this_alias_reassign.py` | ?? | 工具/测试 | 新增用例 | #15 | stage5 this 别名重赋值，属 L-VAR 决策族（#15） | 否 | 理由：需与同卡报告同批补提交 | 11-27 02:32 |
| 4 | `tools/ida/pal3_export_names.py` | M | 工具/测试 | 导出脚本 | 待认领 | mtime 11-27 22:26，无卡声明 | 否 | 理由：需 PMO 指认卡 | 11-27 22:26 |
| 5 | `tools/r7_check/` | ?? | 工具/测试 | 核对器目录 | #64/#80/#126/#146/#160/#166 | 目录未入库；逐次扩展见各卡报告（#64 起，#166 最新一次） | 否 | 理由：目录级，需按演进取最终形态一次提交 | 11-27 19:54 |
| 6 | `data/status/archive/probe_census_after_mainpropui_20261127.json` | ?? | 归档 | 管线生成 | #52 | probe census 快照，类名关键词=propui | 否 | 随管线再生成，是否入库需 PMO 定 | 11-27 05:15 |
| 7 | `data/status/archive/probe_census_after_propui_20261127.json` | ?? | 归档 | 管线生成 | #52 | probe census 快照，类名关键词=propui | 否 | 随管线再生成，是否入库需 PMO 定 | 11-27 04:15 |
| 8 | `data/status/archive/probe_census_after_sefmgr_20261126.json` | ?? | 归档 | 管线生成 | #13/#15 | probe census 快照，类名关键词=sefmgr | 否 | 随管线再生成，是否入库需 PMO 定 | 11-26 22:13 |
| 9 | `data/status/archive/probe_census_after_titlejhdy_20261127.json` | ?? | 归档 | 管线生成 | #23 | probe census 快照，类名关键词=titlejhdy | 否 | 随管线再生成，是否入库需 PMO 定 | 11-27 00:38 |
| 10 | `data/status/archive/r141_apply_20261127.log` | ?? | 归档 | 落位/门禁产物 | #141 | 文件名前缀 r141 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 18:45 |
| 11 | `data/status/archive/r141_census_diff_20261127.json` | ?? | 归档 | 落位/门禁产物 | #141 | 文件名前缀 r141 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 19:32 |
| 12 | `data/status/archive/r141_check_20261127.log` | ?? | 归档 | 落位/门禁产物 | #141 | 文件名前缀 r141 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 18:45 |
| 13 | `data/status/archive/r141_export_20261127.log` | ?? | 归档 | 落位/门禁产物 | #141 | 文件名前缀 r141 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 18:45 |
| 14 | `data/status/archive/r141_loop_20261127.log` | ?? | 归档 | 落位/门禁产物 | #141 | 文件名前缀 r141 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 18:45 |
| 15 | `data/status/archive/r141_match_20261127.log` | ?? | 归档 | 落位/门禁产物 | #141 | 文件名前缀 r141 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 18:45 |
| 16 | `data/status/archive/r141_probe_20261127.log` | ?? | 归档 | 落位/门禁产物 | #141 | 文件名前缀 r141 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 18:45 |
| 17 | `data/status/archive/r141_stateui_lineup_methods_20261127.py` | ?? | 归档 | 落位/门禁产物 | #141 | 文件名前缀 r141 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 19:10 |
| 18 | `data/status/archive/r141b_apply_20261127.log` | ?? | 归档 | 落位/门禁产物 | #141 | 文件名前缀 r141 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 19:08 |
| 19 | `data/status/archive/r141b_check_20261127.log` | ?? | 归档 | 落位/门禁产物 | #141 | 文件名前缀 r141 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 19:08 |
| 20 | `data/status/archive/r141b_export_20261127.log` | ?? | 归档 | 落位/门禁产物 | #141 | 文件名前缀 r141 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 19:08 |
| 21 | `data/status/archive/r141b_loop_20261127.log` | ?? | 归档 | 落位/门禁产物 | #141 | 文件名前缀 r141 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 19:08 |
| 22 | `data/status/archive/r141b_match_20261127.log` | ?? | 归档 | 落位/门禁产物 | #141 | 文件名前缀 r141 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 19:08 |
| 23 | `data/status/archive/r141c_apply_20261127.log` | ?? | 归档 | 落位/门禁产物 | #141 | 文件名前缀 r141 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 19:27 |
| 24 | `data/status/archive/r141c_check_20261127.log` | ?? | 归档 | 落位/门禁产物 | #141 | 文件名前缀 r141 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 19:27 |
| 25 | `data/status/archive/r141c_export_20261127.log` | ?? | 归档 | 落位/门禁产物 | #141 | 文件名前缀 r141 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 19:27 |
| 26 | `data/status/archive/r141c_loop_20261127.log` | ?? | 归档 | 落位/门禁产物 | #141 | 文件名前缀 r141 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 19:27 |
| 27 | `data/status/archive/r141c_match_20261127.log` | ?? | 归档 | 落位/门禁产物 | #141 | 文件名前缀 r141 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 19:27 |
| 28 | `data/status/archive/r141e_apply_20261127.log` | ?? | 归档 | 落位/门禁产物 | #141 | 文件名前缀 r141 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 19:47 |
| 29 | `data/status/archive/r141e_check_20261127.log` | ?? | 归档 | 落位/门禁产物 | #141 | 文件名前缀 r141 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 19:47 |
| 30 | `data/status/archive/r141e_export_20261127.log` | ?? | 归档 | 落位/门禁产物 | #141 | 文件名前缀 r141 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 19:47 |
| 31 | `data/status/archive/r141e_loop_20261127.log` | ?? | 归档 | 落位/门禁产物 | #141 | 文件名前缀 r141 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 19:47 |
| 32 | `data/status/archive/r141e_match_20261127.log` | ?? | 归档 | 落位/门禁产物 | #141 | 文件名前缀 r141 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 19:47 |
| 33 | `data/status/archive/r141f_apply_gate_20261127.log` | ?? | 归档 | 落位/门禁产物 | #141 | 文件名前缀 r141 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 20:18 |
| 34 | `data/status/archive/r141g_apply_20261127.log` | ?? | 归档 | 落位/门禁产物 | #141 | 文件名前缀 r141 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 20:18 |
| 35 | `data/status/archive/r141g_apply_gateoff_20261127.log` | ?? | 归档 | 落位/门禁产物 | #141 | 文件名前缀 r141 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 20:18 |
| 36 | `data/status/archive/r141g_check_20261127.log` | ?? | 归档 | 落位/门禁产物 | #141 | 文件名前缀 r141 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 20:18 |
| 37 | `data/status/archive/r141g_codegen_20261127.log` | ?? | 归档 | 落位/门禁产物 | #141 | 文件名前缀 r141 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 20:18 |
| 38 | `data/status/archive/r141g_export_20261127.log` | ?? | 归档 | 落位/门禁产物 | #141 | 文件名前缀 r141 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 20:18 |
| 39 | `data/status/archive/r141g_match2_20261127.log` | ?? | 归档 | 落位/门禁产物 | #141 | 文件名前缀 r141 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 20:18 |
| 40 | `data/status/archive/r141g_match_20261127.log` | ?? | 归档 | 落位/门禁产物 | #141 | 文件名前缀 r141 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 20:18 |
| 41 | `data/status/archive/r141g_probe_20261127.log` | ?? | 归档 | 落位/门禁产物 | #141 | 文件名前缀 r141 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 20:18 |
| 42 | `data/status/archive/r151_apply2_20261128.log` | ?? | 归档 | 落位/门禁产物 | #151/#161 | 文件名前缀 r151 | 否 | 随卡捆绑；需与卡报告同批 | 11-28 00:16 |
| 43 | `data/status/archive/r151_apply4_20261128.log` | ?? | 归档 | 落位/门禁产物 | #151/#161 | 文件名前缀 r151 | 否 | 随卡捆绑；需与卡报告同批 | 11-28 00:16 |
| 44 | `data/status/archive/r151_apply_20261128.log` | ?? | 归档 | 落位/门禁产物 | #151/#161 | 文件名前缀 r151 | 否 | 随卡捆绑；需与卡报告同批 | 11-28 00:16 |
| 45 | `data/status/archive/r151_apply_gateoff_20261128.log` | ?? | 归档 | 落位/门禁产物 | #151/#161 | 文件名前缀 r151 | 否 | 随卡捆绑；需与卡报告同批 | 11-28 00:16 |
| 46 | `data/status/archive/r151_census_diff_20261127.json` | ?? | 归档 | 落位/门禁产物 | #151/#161 | 文件名前缀 r151 | 否 | 随卡捆绑；需与卡报告同批 | 11-28 00:15 |
| 47 | `data/status/archive/r151_check_20261128.log` | ?? | 归档 | 落位/门禁产物 | #151/#161 | 文件名前缀 r151 | 否 | 随卡捆绑；需与卡报告同批 | 11-28 00:16 |
| 48 | `data/status/archive/r151_codegen2_20261128.log` | ?? | 归档 | 落位/门禁产物 | #151/#161 | 文件名前缀 r151 | 否 | 随卡捆绑；需与卡报告同批 | 11-28 00:16 |
| 49 | `data/status/archive/r151_codegen_20261128.log` | ?? | 归档 | 落位/门禁产物 | #151/#161 | 文件名前缀 r151 | 否 | 随卡捆绑；需与卡报告同批 | 11-28 00:16 |
| 50 | `data/status/archive/r151_export2_20261128.log` | ?? | 归档 | 落位/门禁产物 | #151/#161 | 文件名前缀 r151 | 否 | 随卡捆绑；需与卡报告同批 | 11-28 00:16 |
| 51 | `data/status/archive/r151_export_20261128.log` | ?? | 归档 | 落位/门禁产物 | #151/#161 | 文件名前缀 r151 | 否 | 随卡捆绑；需与卡报告同批 | 11-28 00:16 |
| 52 | `data/status/archive/r151_loop_20261128.log` | ?? | 归档 | 落位/门禁产物 | #151/#161 | 文件名前缀 r151 | 否 | 随卡捆绑；需与卡报告同批 | 11-28 00:16 |
| 53 | `data/status/archive/r151_match_20261128.log` | ?? | 归档 | 落位/门禁产物 | #151/#161 | 文件名前缀 r151 | 否 | 随卡捆绑；需与卡报告同批 | 11-28 00:16 |
| 54 | `data/status/archive/r151v11_apply_20261128.log` | ?? | 归档 | 落位/门禁产物 | #151/#161 | 文件名前缀 r151 | 否 | 随卡捆绑；需与卡报告同批 | 11-28 01:02 |
| 55 | `data/status/archive/r151v11_check_20261128.log` | ?? | 归档 | 落位/门禁产物 | #151/#161 | 文件名前缀 r151 | 否 | 随卡捆绑；需与卡报告同批 | 11-28 01:02 |
| 56 | `data/status/archive/r151v11_codegen_20261128.log` | ?? | 归档 | 落位/门禁产物 | #151/#161 | 文件名前缀 r151 | 否 | 随卡捆绑；需与卡报告同批 | 11-28 01:02 |
| 57 | `data/status/archive/r151v11_export_20261128.log` | ?? | 归档 | 落位/门禁产物 | #151/#161 | 文件名前缀 r151 | 否 | 随卡捆绑；需与卡报告同批 | 11-28 01:02 |
| 58 | `data/status/archive/r151v11_match_20261128.log` | ?? | 归档 | 落位/门禁产物 | #151/#161 | 文件名前缀 r151 | 否 | 随卡捆绑；需与卡报告同批 | 11-28 01:02 |
| 59 | `data/status/archive/r151v11_probe_20261128.log` | ?? | 归档 | 落位/门禁产物 | #151/#161 | 文件名前缀 r151 | 否 | 随卡捆绑；需与卡报告同批 | 11-28 01:02 |
| 60 | `data/status/archive/r161_apply2_20261128.log` | ?? | 归档 | 落位/门禁产物 | #161 | 文件名前缀 r161 | 否 | 随卡捆绑；需与卡报告同批 | 11-28 01:49 |
| 61 | `data/status/archive/r161_apply_20261128.log` | ?? | 归档 | 落位/门禁产物 | #161 | 文件名前缀 r161 | 否 | 随卡捆绑；需与卡报告同批 | 11-28 01:49 |
| 62 | `data/status/archive/r161_apply_gateoff_20261128.log` | ?? | 归档 | 落位/门禁产物 | #161 | 文件名前缀 r161 | 否 | 随卡捆绑；需与卡报告同批 | 11-28 01:49 |
| 63 | `data/status/archive/r161_census_20261128.log` | ?? | 归档 | 落位/门禁产物 | #161 | 文件名前缀 r161 | 否 | 随卡捆绑；需与卡报告同批 | 11-28 01:49 |
| 64 | `data/status/archive/r161_check_20261128.log` | ?? | 归档 | 落位/门禁产物 | #161 | 文件名前缀 r161 | 否 | 随卡捆绑；需与卡报告同批 | 11-28 01:49 |
| 65 | `data/status/archive/r161_codegen_20261128.log` | ?? | 归档 | 落位/门禁产物 | #161 | 文件名前缀 r161 | 否 | 随卡捆绑；需与卡报告同批 | 11-28 01:49 |
| 66 | `data/status/archive/r161_export_20261128.log` | ?? | 归档 | 落位/门禁产物 | #161 | 文件名前缀 r161 | 否 | 随卡捆绑；需与卡报告同批 | 11-28 01:49 |
| 67 | `data/status/archive/r161_match_20261128.log` | ?? | 归档 | 落位/门禁产物 | #161 | 文件名前缀 r161 | 否 | 随卡捆绑；需与卡报告同批 | 11-28 01:49 |
| 68 | `data/status/archive/r161_probe_20261128.log` | ?? | 归档 | 落位/门禁产物 | #161 | 文件名前缀 r161 | 否 | 随卡捆绑；需与卡报告同批 | 11-28 01:49 |
| 69 | `data/status/archive/r4_screen_effect_placement_20261126.py` | ?? | 归档 | 落位/门禁产物 | #13/#15 | 文件名前缀 r4_screen_effect | 否 | 随卡捆绑；需与卡报告同批 | 11-26 21:56 |
| 70 | `data/status/archive/r4_sefmgr_check_after16_20261126.log` | ?? | 归档 | 落位/门禁产物 | #13/#15 | 文件名前缀 r4_sefmgr | 否 | 随卡捆绑；需与卡报告同批 | 11-26 23:22 |
| 71 | `data/status/archive/r4_sefmgr_loop_20261126.log` | ?? | 归档 | 落位/门禁产物 | #13/#15 | 文件名前缀 r4_sefmgr | 否 | 随卡捆绑；需与卡报告同批 | 11-26 22:04 |
| 72 | `data/status/archive/r4_sefmgr_loop_after16_20261126.log` | ?? | 归档 | 落位/门禁产物 | #13/#15 | 文件名前缀 r4_sefmgr | 否 | 随卡捆绑；需与卡报告同批 | 11-26 23:14 |
| 73 | `data/status/archive/r4_sefmgr_match_20261126.log` | ?? | 归档 | 落位/门禁产物 | #13/#15 | 文件名前缀 r4_sefmgr | 否 | 随卡捆绑；需与卡报告同批 | 11-26 22:41 |
| 74 | `data/status/archive/r4_sefmgr_match_after16_20261126.log` | ?? | 归档 | 落位/门禁产物 | #13/#15 | 文件名前缀 r4_sefmgr | 否 | 随卡捆绑；需与卡报告同批 | 11-26 23:22 |
| 75 | `data/status/archive/r5_saleui_tail_check2_20261127.log` | ?? | 归档 | 落位/门禁产物 | #35 | 文件名前缀 r5_saleui | 否 | 随卡捆绑；需与卡报告同批 | 11-27 03:22 |
| 76 | `data/status/archive/r5_saleui_tail_check_20261127.log` | ?? | 归档 | 落位/门禁产物 | #35 | 文件名前缀 r5_saleui | 否 | 随卡捆绑；需与卡报告同批 | 11-27 03:16 |
| 77 | `data/status/archive/r5_saleui_tail_loop_20261127.log` | ?? | 归档 | 落位/门禁产物 | #35 | 文件名前缀 r5_saleui | 否 | 随卡捆绑；需与卡报告同批 | 11-27 03:16 |
| 78 | `data/status/archive/r5_saleui_tail_match_20261127.log` | ?? | 归档 | 落位/门禁产物 | #35 | 文件名前缀 r5_saleui | 否 | 随卡捆绑；需与卡报告同批 | 11-27 03:16 |
| 79 | `data/status/archive/r5_saleui_tail_placement_20261127.py` | ?? | 归档 | 落位/门禁产物 | #35 | 文件名前缀 r5_saleui | 否 | 随卡捆绑；需与卡报告同批 | 11-27 02:36 |
| 80 | `data/status/archive/r6_t1_titlejhdy_check_20261127.log` | ?? | 归档 | 落位/门禁产物 | #23 | 文件名前缀 r6_t1 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 00:38 |
| 81 | `data/status/archive/r6_t1_titlejhdy_loop_20261127.log` | ?? | 归档 | 落位/门禁产物 | #23 | 文件名前缀 r6_t1 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 00:38 |
| 82 | `data/status/archive/r6_t1_titlejhdy_match_20261127.log` | ?? | 归档 | 落位/门禁产物 | #23 | 文件名前缀 r6_t1 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 00:38 |
| 83 | `data/status/archive/r6_t1_uititle_jdhy_placement_20261126.py` | ?? | 归档 | 落位/门禁产物 | #23 | 文件名前缀 r6_t1 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 00:21 |
| 84 | `data/status/archive/r6_t2_uigamefrm_check2_20261127.log` | ?? | 归档 | 落位/门禁产物 | #31 | 文件名前缀 r6_t2 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 02:11 |
| 85 | `data/status/archive/r6_t2_uigamefrm_check3_20261127.log` | ?? | 归档 | 落位/门禁产物 | #31 | 文件名前缀 r6_t2 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 02:18 |
| 86 | `data/status/archive/r6_t2_uigamefrm_check_20261127.log` | ?? | 归档 | 落位/门禁产物 | #31 | 文件名前缀 r6_t2 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 01:06 |
| 87 | `data/status/archive/r6_t2_uigamefrm_check_final_20261127.log` | ?? | 归档 | 落位/门禁产物 | #31 | 文件名前缀 r6_t2 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 02:32 |
| 88 | `data/status/archive/r6_t2_uigamefrm_loop2_20261127.log` | ?? | 归档 | 落位/门禁产物 | #31 | 文件名前缀 r6_t2 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 01:32 |
| 89 | `data/status/archive/r6_t2_uigamefrm_loop3_20261127.log` | ?? | 归档 | 落位/门禁产物 | #31 | 文件名前缀 r6_t2 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 02:02 |
| 90 | `data/status/archive/r6_t2_uigamefrm_loop4_20261127.log` | ?? | 归档 | 落位/门禁产物 | #31 | 文件名前缀 r6_t2 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 02:11 |
| 91 | `data/status/archive/r6_t2_uigamefrm_loop5_20261127.log` | ?? | 归档 | 落位/门禁产物 | #31 | 文件名前缀 r6_t2 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 02:26 |
| 92 | `data/status/archive/r6_t2_uigamefrm_loop_20261127.log` | ?? | 归档 | 落位/门禁产物 | #31 | 文件名前缀 r6_t2 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 01:14 |
| 93 | `data/status/archive/r6_t2_uigamefrm_match2_20261127.log` | ?? | 归档 | 落位/门禁产物 | #31 | 文件名前缀 r6_t2 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 01:44 |
| 94 | `data/status/archive/r6_t2_uigamefrm_match3_20261127.log` | ?? | 归档 | 落位/门禁产物 | #31 | 文件名前缀 r6_t2 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 02:17 |
| 95 | `data/status/archive/r6_t2_uigamefrm_match4_20261127.log` | ?? | 归档 | 落位/门禁产物 | #31 | 文件名前缀 r6_t2 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 02:32 |
| 96 | `data/status/archive/r6_t2_uigamefrm_match_20261127.log` | ?? | 归档 | 落位/门禁产物 | #31 | 文件名前缀 r6_t2 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 01:20 |
| 97 | `data/status/archive/r6_t2_uigamefrm_placement_20261127.py` | ?? | 归档 | 落位/门禁产物 | #31 | 文件名前缀 r6_t2 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 02:18 |
| 98 | `data/status/archive/r7_t1_propui_apply_20261127.log` | ?? | 归档 | 落位/门禁产物 | #52 | 文件名前缀 r7_t1 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 04:16 |
| 99 | `data/status/archive/r7_t1_propui_check_20261127.log` | ?? | 归档 | 落位/门禁产物 | #52 | 文件名前缀 r7_t1 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 04:16 |
| 100 | `data/status/archive/r7_t1_propui_codegen_20261127.log` | ?? | 归档 | 落位/门禁产物 | #52 | 文件名前缀 r7_t1 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 04:15 |
| 101 | `data/status/archive/r7_t1_propui_export_20261127.log` | ?? | 归档 | 落位/门禁产物 | #52 | 文件名前缀 r7_t1 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 04:16 |
| 102 | `data/status/archive/r7_t1_propui_match_20261127.log` | ?? | 归档 | 落位/门禁产物 | #52 | 文件名前缀 r7_t1 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 04:15 |
| 103 | `data/status/archive/r7_t1_propui_placement_20261127.py` | ?? | 归档 | 落位/门禁产物 | #52 | 文件名前缀 r7_t1 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 04:02 |
| 104 | `data/status/archive/r7_t1_propui_probe_20261127.log` | ?? | 归档 | 落位/门禁产物 | #52 | 文件名前缀 r7_t1 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 04:15 |
| 105 | `data/status/archive/r7_t2_mainpropui_check_20261127.log` | ?? | 归档 | 落位/门禁产物 | #61 | 文件名前缀 r7_t2 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 05:15 |
| 106 | `data/status/archive/r7_t2_mainpropui_check_rev4_20261127.log` | ?? | 归档 | 落位/门禁产物 | #61 | 文件名前缀 r7_t2 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 05:41 |
| 107 | `data/status/archive/r7_t2_mainpropui_check_rev5_20261127.log` | ?? | 归档 | 落位/门禁产物 | #61 | 文件名前缀 r7_t2 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 05:59 |
| 108 | `data/status/archive/r7_t2_mainpropui_loop_20261127.log` | ?? | 归档 | 落位/门禁产物 | #61 | 文件名前缀 r7_t2 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 05:15 |
| 109 | `data/status/archive/r7_t2_mainpropui_loop_rev4_20261127.log` | ?? | 归档 | 落位/门禁产物 | #61 | 文件名前缀 r7_t2 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 05:41 |
| 110 | `data/status/archive/r7_t2_mainpropui_loop_rev5_20261127.log` | ?? | 归档 | 落位/门禁产物 | #61 | 文件名前缀 r7_t2 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 05:59 |
| 111 | `data/status/archive/r7_t2_mainpropui_match_20261127.log` | ?? | 归档 | 落位/门禁产物 | #61 | 文件名前缀 r7_t2 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 05:15 |
| 112 | `data/status/archive/r7_t2_mainpropui_match_rev4_20261127.log` | ?? | 归档 | 落位/门禁产物 | #61 | 文件名前缀 r7_t2 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 05:41 |
| 113 | `data/status/archive/r7_t2_mainpropui_match_rev5_20261127.log` | ?? | 归档 | 落位/门禁产物 | #61 | 文件名前缀 r7_t2 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 05:59 |
| 114 | `data/status/archive/r7_t2_mainpropui_placement_20261127.py` | ?? | 归档 | 落位/门禁产物 | #61 | 文件名前缀 r7_t2 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 05:42 |
| 115 | `data/status/archive/r7_t2_mainpropui_regression_rev4_20261127.log` | ?? | 归档 | 落位/门禁产物 | #61 | 文件名前缀 r7_t2 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 05:41 |
| 116 | `data/status/archive/r7_t2_mainpropui_regression_rev5_20261127.log` | ?? | 归档 | 落位/门禁产物 | #61 | 文件名前缀 r7_t2 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 05:59 |
| 117 | `data/status/archive/r7_t3_swordui_loop_20261127.log` | ?? | 归档 | 落位/门禁产物 | #75 | 文件名前缀 r7_t3 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 06:31 |
| 118 | `data/status/archive/r7_t3_swordui_loop_rev2_20261127.log` | ?? | 归档 | 落位/门禁产物 | #75 | 文件名前缀 r7_t3 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 07:05 |
| 119 | `data/status/archive/r7_t3_swordui_match_20261127.log` | ?? | 归档 | 落位/门禁产物 | #75 | 文件名前缀 r7_t3 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 06:31 |
| 120 | `data/status/archive/r7_t3_swordui_match_rev2_20261127.log` | ?? | 归档 | 落位/门禁产物 | #75 | 文件名前缀 r7_t3 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 07:05 |
| 121 | `data/status/archive/r7_t3_swordui_placement_20261127.py` | ?? | 归档 | 落位/门禁产物 | #75 | 文件名前缀 r7_t3 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 06:48 |
| 122 | `data/status/archive/r7_t4_equipui_check_20261127.log` | ?? | 归档 | 落位/门禁产物 | #82 | 文件名前缀 r7_t4 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 08:12 |
| 123 | `data/status/archive/r7_t4_equipui_loop_20261127.log` | ?? | 归档 | 落位/门禁产物 | #82 | 文件名前缀 r7_t4 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 08:12 |
| 124 | `data/status/archive/r7_t4_equipui_match_20261127.log` | ?? | 归档 | 落位/门禁产物 | #82 | 文件名前缀 r7_t4 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 08:12 |
| 125 | `data/status/archive/r7_t4_equipui_placement_20261127.py` | ?? | 归档 | 落位/门禁产物 | #82 | 文件名前缀 r7_t4 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 07:54 |
| 126 | `data/status/archive/r7_t6_skillui_apply_final_20261127.log` | ?? | 归档 | 落位/门禁产物 | #84 | 文件名前缀 r7_t6 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 12:08 |
| 127 | `data/status/archive/r7_t6_skillui_check_20261127.log` | ?? | 归档 | 落位/门禁产物 | #84 | 文件名前缀 r7_t6 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 11:31 |
| 128 | `data/status/archive/r7_t6_skillui_check_final_20261127.log` | ?? | 归档 | 落位/门禁产物 | #84 | 文件名前缀 r7_t6 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 12:08 |
| 129 | `data/status/archive/r7_t6_skillui_check_rev6_20261127.log` | ?? | 归档 | 落位/门禁产物 | #84 | 文件名前缀 r7_t6 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 12:23 |
| 130 | `data/status/archive/r7_t6_skillui_export_final_20261127.log` | ?? | 归档 | 落位/门禁产物 | #84 | 文件名前缀 r7_t6 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 12:08 |
| 131 | `data/status/archive/r7_t6_skillui_loop_20261127.log` | ?? | 归档 | 落位/门禁产物 | #84 | 文件名前缀 r7_t6 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 11:31 |
| 132 | `data/status/archive/r7_t6_skillui_loop_final_20261127.log` | ?? | 归档 | 落位/门禁产物 | #84 | 文件名前缀 r7_t6 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 12:08 |
| 133 | `data/status/archive/r7_t6_skillui_match_20261127.log` | ?? | 归档 | 落位/门禁产物 | #84 | 文件名前缀 r7_t6 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 11:31 |
| 134 | `data/status/archive/r7_t6_skillui_match_final_20261127.log` | ?? | 归档 | 落位/门禁产物 | #84 | 文件名前缀 r7_t6 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 12:08 |
| 135 | `data/status/archive/r7_t6_skillui_placement_20261127.py` | ?? | 归档 | 落位/门禁产物 | #84 | 文件名前缀 r7_t6 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 12:21 |
| 136 | `data/status/archive/r7_t6_skillui_regression_20261127.log` | ?? | 归档 | 落位/门禁产物 | #84 | 文件名前缀 r7_t6 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 11:31 |
| 137 | `data/status/archive/r7_t6_skillui_regression_final_20261127.log` | ?? | 归档 | 落位/门禁产物 | #84 | 文件名前缀 r7_t6 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 12:08 |
| 138 | `data/status/archive/r7_t7_census_diff_20261127.json` | ?? | 归档 | 落位/门禁产物 | #110 | 文件名前缀 r7_t7 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 13:27 |
| 139 | `data/status/archive/r7_t7_census_diff_20261127.py` | ?? | 归档 | 落位/门禁产物 | #110 | 文件名前缀 r7_t7 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 13:27 |
| 140 | `data/status/archive/r7_t7_type_debt_20261127.py` | ?? | 归档 | 落位/门禁产物 | #110 | 文件名前缀 r7_t7 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 12:56 |
| 141 | `data/status/archive/r89_ccctdata_AB_apply_before_20261127.log` | ?? | 归档 | 落位/门禁产物 | #89 | 文件名前缀 r89 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 08:49 |
| 142 | `data/status/archive/r89_ccctdata_AB_check_before_20261127.log` | ?? | 归档 | 落位/门禁产物 | #89 | 文件名前缀 r89 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 08:49 |
| 143 | `data/status/archive/r89_ccctdata_apply_20261127.log` | ?? | 归档 | 落位/门禁产物 | #89 | 文件名前缀 r89 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 08:49 |
| 144 | `data/status/archive/r89_ccctdata_apply_rev2_20261127.log` | ?? | 归档 | 落位/门禁产物 | #89 | 文件名前缀 r89 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 08:57 |
| 145 | `data/status/archive/r89_ccctdata_apply_without_filler_20261127.log` | ?? | 归档 | 落位/门禁产物 | #89 | 文件名前缀 r89 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 08:57 |
| 146 | `data/status/archive/r89_ccctdata_check_20261127.log` | ?? | 归档 | 落位/门禁产物 | #89 | 文件名前缀 r89 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 08:49 |
| 147 | `data/status/archive/r89_ccctdata_check_rev2_20261127.log` | ?? | 归档 | 落位/门禁产物 | #89 | 文件名前缀 r89 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 08:57 |
| 148 | `data/status/archive/r89_ccctdata_export_20261127.log` | ?? | 归档 | 落位/门禁产物 | #89 | 文件名前缀 r89 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 08:49 |
| 149 | `data/status/archive/r89_ccctdata_export_rev2_20261127.log` | ?? | 归档 | 落位/门禁产物 | #89 | 文件名前缀 r89 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 08:57 |
| 150 | `data/status/archive/r8_t1_ccbrolestate_20261127.py` | ?? | 归档 | 落位/门禁产物 | #116 | 文件名前缀 r8_t1 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 13:52 |
| 151 | `data/status/archive/r8_t1_census_diff_20261127.json` | ?? | 归档 | 落位/门禁产物 | #116 | 文件名前缀 r8_t1 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 13:52 |
| 152 | `data/status/archive/r8_t1_census_diff_20261127.py` | ?? | 归档 | 落位/门禁产物 | #116 | 文件名前缀 r8_t1 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 13:52 |
| 153 | `data/status/archive/r8_t2_apply2_20261127.log` | ?? | 归档 | 落位/门禁产物 | #120 | 文件名前缀 r8_t2 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 16:01 |
| 154 | `data/status/archive/r8_t2_census_diff_20261127.json` | ?? | 归档 | 落位/门禁产物 | #120 | 文件名前缀 r8_t2 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 16:01 |
| 155 | `data/status/archive/r8_t2_census_diff_20261127.py` | ?? | 归档 | 落位/门禁产物 | #120 | 文件名前缀 r8_t2 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 16:01 |
| 156 | `data/status/archive/r8_t2_check2_20261127.log` | ?? | 归档 | 落位/门禁产物 | #120 | 文件名前缀 r8_t2 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 16:01 |
| 157 | `data/status/archive/r8_t2_esi_scan_20261127.txt` | ?? | 归档 | 落位/门禁产物 | #120 | 文件名前缀 r8_t2 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 16:01 |
| 158 | `data/status/archive/r8_t2_export2_20261127.log` | ?? | 归档 | 落位/门禁产物 | #120 | 文件名前缀 r8_t2 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 16:01 |
| 159 | `data/status/archive/r8_t2_loop_20261127.log` | ?? | 归档 | 落位/门禁产物 | #120 | 文件名前缀 r8_t2 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 16:01 |
| 160 | `data/status/archive/r8_t2_match_after_20261127.log` | ?? | 归档 | 落位/门禁产物 | #120 | 文件名前缀 r8_t2 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 16:01 |
| 161 | `data/status/archive/r8_t2_match_before_20261127.log` | ?? | 归档 | 落位/门禁产物 | #120 | 文件名前缀 r8_t2 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 16:01 |
| 162 | `data/status/archive/r8_t2_uiscenepanel_20261127.py` | ?? | 归档 | 落位/门禁产物 | #120 | 文件名前缀 r8_t2 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 15:11 |
| 163 | `data/status/archive/r8_t3_apply2_20261127.log` | ?? | 归档 | 落位/门禁产物 | #128 | 文件名前缀 r8_t3 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 17:10 |
| 164 | `data/status/archive/r8_t3_ccbuipanel_20261127.py` | ?? | 归档 | 落位/门禁产物 | #128 | 文件名前缀 r8_t3 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 16:53 |
| 165 | `data/status/archive/r8_t3_census_diff_20261127.json` | ?? | 归档 | 落位/门禁产物 | #128 | 文件名前缀 r8_t3 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 17:09 |
| 166 | `data/status/archive/r8_t3_census_diff_20261127.py` | ?? | 归档 | 落位/门禁产物 | #128 | 文件名前缀 r8_t3 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 17:09 |
| 167 | `data/status/archive/r8_t3_check2_20261127.log` | ?? | 归档 | 落位/门禁产物 | #128 | 文件名前缀 r8_t3 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 17:10 |
| 168 | `data/status/archive/r8_t3_export2_20261127.log` | ?? | 归档 | 落位/门禁产物 | #128 | 文件名前缀 r8_t3 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 17:10 |
| 169 | `data/status/archive/r8_t3_loop2_20261127.log` | ?? | 归档 | 落位/门禁产物 | #128 | 文件名前缀 r8_t3 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 17:10 |
| 170 | `data/status/archive/r8_t3_match_after2_20261127.log` | ?? | 归档 | 落位/门禁产物 | #128 | 文件名前缀 r8_t3 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 17:10 |
| 171 | `data/status/archive/r8_t3_match_before_20261127.log` | ?? | 归档 | 落位/门禁产物 | #128 | 文件名前缀 r8_t3 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 17:10 |
| 172 | `data/status/archive/r8_t4_apply_20261127.log` | ?? | 归档 | 落位/门禁产物 | #133/#134 | 文件名前缀 r8_t4 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 17:48 |
| 173 | `data/status/archive/r8_t4_census_diff_20261127.json` | ?? | 归档 | 落位/门禁产物 | #133/#134 | 文件名前缀 r8_t4 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 17:47 |
| 174 | `data/status/archive/r8_t4_census_diff_20261127.py` | ?? | 归档 | 落位/门禁产物 | #133/#134 | 文件名前缀 r8_t4 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 17:47 |
| 175 | `data/status/archive/r8_t4_census_r134_20261127.json` | ?? | 归档 | 落位/门禁产物 | #133/#134 | 文件名前缀 r8_t4 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 18:07 |
| 176 | `data/status/archive/r8_t4_check_20261127.log` | ?? | 归档 | 落位/门禁产物 | #133/#134 | 文件名前缀 r8_t4 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 17:48 |
| 177 | `data/status/archive/r8_t4_check_r134_20261127.log` | ?? | 归档 | 落位/门禁产物 | #133/#134 | 文件名前缀 r8_t4 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 18:06 |
| 178 | `data/status/archive/r8_t4_export_20261127.log` | ?? | 归档 | 落位/门禁产物 | #133/#134 | 文件名前缀 r8_t4 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 17:48 |
| 179 | `data/status/archive/r8_t4_loop_20261127.log` | ?? | 归档 | 落位/门禁产物 | #133/#134 | 文件名前缀 r8_t4 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 17:48 |
| 180 | `data/status/archive/r8_t4_loop_r134_20261127.log` | ?? | 归档 | 落位/门禁产物 | #133/#134 | 文件名前缀 r8_t4 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 18:06 |
| 181 | `data/status/archive/r8_t4_maineqipui_20261127.py` | ?? | 归档 | 落位/门禁产物 | #133/#134 | 文件名前缀 r8_t4 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 17:32 |
| 182 | `data/status/archive/r8_t4_match_after_20261127.log` | ?? | 归档 | 落位/门禁产物 | #133/#134 | 文件名前缀 r8_t4 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 17:48 |
| 183 | `data/status/archive/r8_t4_match_before_20261127.log` | ?? | 归档 | 落位/门禁产物 | #133/#134 | 文件名前缀 r8_t4 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 17:48 |
| 184 | `data/status/archive/r8_t4_match_r134_20261127.log` | ?? | 归档 | 落位/门禁产物 | #133/#134 | 文件名前缀 r8_t4 | 否 | 随卡捆绑；需与卡报告同批 | 11-27 18:06 |
| 185 | `data/status/archive/s4_diff_detail_regressed_20261126T203355.json` | ?? | 归档 | 管线生成 | #13/#15 | match 棘轮 REGRESSION 归档（文件名 ts 与最近一次 r*_match 日志相差 7677 秒） | 否 | 随管线再生成，是否入库需 PMO 定 | 11-26 20:33 |
| 186 | `data/status/archive/s4_diff_detail_regressed_20261126T214644.json` | ?? | 归档 | 管线生成 | #13/#15 | match 棘轮 REGRESSION 归档（文件名 ts 与最近一次 r*_match 日志相差 3308 秒） | 否 | 随管线再生成，是否入库需 PMO 定 | 11-26 21:46 |
| 187 | `data/status/archive/s4_diff_detail_regressed_20261126T221209.json` | ?? | 归档 | 管线生成 | #13/#15 | match 棘轮 REGRESSION 归档（文件名 ts 与最近一次 r*_match 日志相差 1783 秒） | 否 | 随管线再生成，是否入库需 PMO 定 | 11-26 22:12 |
| 188 | `data/status/archive/s4_diff_detail_regressed_20261126T222052.json` | ?? | 归档 | 管线生成 | #13/#15 | match 棘轮 REGRESSION 归档（文件名 ts 与最近一次 r*_match 日志相差 1260 秒） | 否 | 随管线再生成，是否入库需 PMO 定 | 11-26 22:20 |
| 189 | `data/status/archive/s4_diff_detail_regressed_20261126T230704.json` | ?? | 归档 | 管线生成 | #13/#15 | match 棘轮 REGRESSION 归档（文件名 ts 与最近一次 r*_match 日志相差 902 秒） | 否 | 随管线再生成，是否入库需 PMO 定 | 11-26 23:07 |
| 190 | `data/status/archive/s4_diff_detail_regressed_20261127T031227.json` | ?? | 归档 | 管线生成 | #35 | match 棘轮 REGRESSION 归档（文件名 ts 与最近一次 r*_match 日志相差 230 秒） | 否 | 随管线再生成，是否入库需 PMO 定 | 11-27 03:12 |
| 191 | `data/status/archive/s4_diff_detail_regressed_20261127T120725.json` | ?? | 归档 | 管线生成 | #84 | match 棘轮 REGRESSION 归档（文件名 ts 与最近一次 r*_match 日志相差 53 秒） | 否 | 随管线再生成，是否入库需 PMO 定 | 11-27 12:07 |
| 192 | `data/status/archive/s4_diff_detail_regressed_20261127T121609.json` | ?? | 归档 | 管线生成 | #84 | match 棘轮 REGRESSION 归档（文件名 ts 与最近一次 r*_match 日志相差 470 秒） | 否 | 随管线再生成，是否入库需 PMO 定 | 11-27 12:16 |
| 193 | `data/status/archive/s4_diff_detail_regressed_20261127T184308.json` | ?? | 归档 | 管线生成 | #141 | match 棘轮 REGRESSION 归档（文件名 ts 与最近一次 r*_match 日志相差 120 秒） | 否 | 随管线再生成，是否入库需 PMO 定 | 11-27 18:43 |
| 194 | `data/status/archive/s4_diff_detail_regressed_20261127T192307.json` | ?? | 归档 | 管线生成 | #141 | match 棘轮 REGRESSION 归档（文件名 ts 与最近一次 r*_match 日志相差 284 秒） | 否 | 随管线再生成，是否入库需 PMO 定 | 11-27 19:23 |
| 195 | `data/status/archive/s4_diff_detail_regressed_20261127T201410.json` | ?? | 归档 | 管线生成 | #141 | match 棘轮 REGRESSION 归档（文件名 ts 与最近一次 r*_match 日志相差 250 秒） | 否 | 随管线再生成，是否入库需 PMO 定 | 11-27 20:14 |
| 196 | `data/status/archive/s4_diff_detail_regressed_20261127T201719.json` | ?? | 归档 | 管线生成 | #141 | match 棘轮 REGRESSION 归档（文件名 ts 与最近一次 r*_match 日志相差 61 秒） | 否 | 随管线再生成，是否入库需 PMO 定 | 11-27 20:17 |
| 197 | `data/status/archive/s4_diff_detail_regressed_20261127T210841.json` | ?? | 归档 | 管线生成 | #141 | match 棘轮 REGRESSION 归档（文件名 ts 与最近一次 r*_match 日志相差 3020 秒） | 否 | 随管线再生成，是否入库需 PMO 定 | 11-27 21:08 |
| 198 | `data/status/archive/s4_diff_detail_regressed_20261127T213420.json` | ?? | 归档 | 管线生成 | #141 | match 棘轮 REGRESSION 归档（文件名 ts 与最近一次 r*_match 日志相差 4559 秒） | 否 | 随管线再生成，是否入库需 PMO 定 | 11-27 21:34 |
| 199 | `data/status/archive/s4_diff_detail_regressed_20261127T231547.json` | ?? | 归档 | 管线生成 | #151/#161 | match 棘轮 REGRESSION 归档（文件名 ts 与最近一次 r*_match 日志相差 3661 秒） | 否 | 随管线再生成，是否入库需 PMO 定 | 11-27 23:15 |
| 200 | `data/status/archive/s4_diff_detail_regressed_20261127T231644.json` | ?? | 归档 | 管线生成 | #151/#161 | match 棘轮 REGRESSION 归档（文件名 ts 与最近一次 r*_match 日志相差 3604 秒） | 否 | 随管线再生成，是否入库需 PMO 定 | 11-27 23:16 |
| 201 | `data/status/archive/s4_diff_detail_regressed_20261127T235207.json` | ?? | 归档 | 管线生成 | #151/#161 | match 棘轮 REGRESSION 归档（文件名 ts 与最近一次 r*_match 日志相差 1481 秒） | 否 | 随管线再生成，是否入库需 PMO 定 | 11-27 23:52 |
| 202 | `data/status/archive/s4_diff_detail_regressed_20261127T235357.json` | ?? | 归档 | 管线生成 | #151/#161 | match 棘轮 REGRESSION 归档（文件名 ts 与最近一次 r*_match 日志相差 1371 秒） | 否 | 随管线再生成，是否入库需 PMO 定 | 11-27 23:53 |
| 203 | `data/status/archive/s4_diff_detail_regressed_20261128T000451.json` | ?? | 归档 | 管线生成 | #151/#161 | match 棘轮 REGRESSION 归档（文件名 ts 与最近一次 r*_match 日志相差 717 秒） | 否 | 随管线再生成，是否入库需 PMO 定 | 11-28 00:04 |
| 204 | `data/status/archive/s4_diff_detail_regressed_20261128T001509.json` | ?? | 归档 | 管线生成 | #151/#161 | match 棘轮 REGRESSION 归档（文件名 ts 与最近一次 r*_match 日志相差 99 秒） | 否 | 随管线再生成，是否入库需 PMO 定 | 11-28 00:15 |
| 205 | `data/status/archive/s4_diff_detail_regressed_20261128T002618.json` | ?? | 归档 | 管线生成 | #151/#161 | match 棘轮 REGRESSION 归档（文件名 ts 与最近一次 r*_match 日志相差 569 秒） | 否 | 随管线再生成，是否入库需 PMO 定 | 11-28 00:26 |
| 206 | `data/status/archive/s4_diff_detail_regressed_20261128T003159.json` | ?? | 归档 | 管线生成 | #151/#161 | match 棘轮 REGRESSION 归档（文件名 ts 与最近一次 r*_match 日志相差 910 秒） | 否 | 随管线再生成，是否入库需 PMO 定 | 11-28 00:31 |
| 207 | `data/status/archive/s4_diff_detail_regressed_20261128T003610.json` | ?? | 归档 | 管线生成 | #151/#161 | match 棘轮 REGRESSION 归档（文件名 ts 与最近一次 r*_match 日志相差 1161 秒） | 否 | 随管线再生成，是否入库需 PMO 定 | 11-28 00:36 |
| 208 | `data/status/archive/s4_diff_detail_regressed_20261128T003829.json` | ?? | 归档 | 管线生成 | #151/#161 | match 棘轮 REGRESSION 归档（文件名 ts 与最近一次 r*_match 日志相差 1300 秒） | 否 | 随管线再生成，是否入库需 PMO 定 | 11-28 00:38 |
| 209 | `data/status/archive/s4_diff_detail_regressed_20261128T004500.json` | ?? | 归档 | 管线生成 | #151/#161 | match 棘轮 REGRESSION 归档（文件名 ts 与最近一次 r*_match 日志相差 1062 秒） | 否 | 随管线再生成，是否入库需 PMO 定 | 11-28 00:45 |
| 210 | `data/status/archive/s4_diff_detail_regressed_20261128T004639.json` | ?? | 归档 | 管线生成 | #151/#161 | match 棘轮 REGRESSION 归档（文件名 ts 与最近一次 r*_match 日志相差 963 秒） | 否 | 随管线再生成，是否入库需 PMO 定 | 11-28 00:46 |
| 211 | `data/status/archive/s4_diff_detail_regressed_20261128T005116.json` | ?? | 归档 | 管线生成 | #151/#161 | match 棘轮 REGRESSION 归档（文件名 ts 与最近一次 r*_match 日志相差 686 秒） | 否 | 随管线再生成，是否入库需 PMO 定 | 11-28 00:51 |
| 212 | `data/status/archive/s4_diff_detail_regressed_20261128T010223.json` | ?? | 归档 | 管线生成 | #151/#161 | match 棘轮 REGRESSION 归档（文件名 ts 与最近一次 r*_match 日志相差 19 秒） | 否 | 随管线再生成，是否入库需 PMO 定 | 11-28 01:02 |
| 213 | `data/status/archive/s4_diff_detail_regressed_20261128T010956.json` | ?? | 归档 | 管线生成 | #151/#161 | match 棘轮 REGRESSION 归档（文件名 ts 与最近一次 r*_match 日志相差 433 秒） | 否 | 随管线再生成，是否入库需 PMO 定 | 11-28 01:09 |
| 214 | `data/status/archive/s4_diff_detail_regressed_20261128T011905.json` | ?? | 归档 | 管线生成 | #151/#161 | match 棘轮 REGRESSION 归档（文件名 ts 与最近一次 r*_match 日志相差 982 秒） | 否 | 随管线再生成，是否入库需 PMO 定 | 11-28 01:19 |
| 215 | `data/status/archive/s4_diff_detail_regressed_20261128T014850.json` | ?? | 归档 | 管线生成 | #161 | match 棘轮 REGRESSION 归档（文件名 ts 与最近一次 r*_match 日志相差 44 秒） | 否 | 随管线再生成，是否入库需 PMO 定 | 11-28 01:48 |
| 216 | `data/status/archive/s4_lost_0x4a2150_repro_20261126.json` | ?? | 归档 | 管线生成 | #1 | 文件名 s4_lost_0x4a2150 = #1 归因复现脚本/结果 | 否 | 随管线再生成，是否入库需 PMO 定 | 11-26 20:30 |
| 217 | `data/status/archive/s4_lost_0x4a2150_repro_20261126.py` | ?? | 归档 | 管线生成 | #1 | 文件名 s4_lost_0x4a2150 = #1 归因复现脚本/结果 | 否 | 随管线再生成，是否入库需 PMO 定 | 11-26 20:30 |
| 218 | `data/status/archive/struct_holes_after_equipui_20261127.json` | ?? | 归档 | 管线生成 | #82 | census 前后快照，类名关键词=equipui | 否 | 随管线再生成，是否入库需 PMO 定 | 11-27 08:12 |
| 219 | `data/status/archive/struct_holes_after_equipui_explicit_20261127.json` | ?? | 归档 | 管线生成 | #82 | census 前后快照，类名关键词=equipui | 否 | 随管线再生成，是否入库需 PMO 定 | 11-27 07:41 |
| 220 | `data/status/archive/struct_holes_after_mainpropui_20261127.json` | ?? | 归档 | 管线生成 | #52 | census 前后快照，类名关键词=propui | 否 | 随管线再生成，是否入库需 PMO 定 | 11-27 05:15 |
| 221 | `data/status/archive/struct_holes_after_mainpropui_explicit_20261127.json` | ?? | 归档 | 管线生成 | #52 | census 前后快照，类名关键词=propui | 否 | 随管线再生成，是否入库需 PMO 定 | 11-27 05:21 |
| 222 | `data/status/archive/struct_holes_after_propui_20261127.json` | ?? | 归档 | 管线生成 | #52 | census 前后快照，类名关键词=propui | 否 | 随管线再生成，是否入库需 PMO 定 | 11-27 04:15 |
| 223 | `data/status/archive/struct_holes_after_sefmgr_20261126.json` | ?? | 归档 | 管线生成 | #13/#15 | census 前后快照，类名关键词=sefmgr | 否 | 随管线再生成，是否入库需 PMO 定 | 11-26 22:13 |
| 224 | `data/status/archive/struct_holes_after_skillui_20261127.json` | ?? | 归档 | 管线生成 | #84 | census 前后快照，类名关键词=skillui | 否 | 随管线再生成，是否入库需 PMO 定 | 11-27 12:08 |
| 225 | `data/status/archive/struct_holes_after_skillui_explicit_20261127.json` | ?? | 归档 | 管线生成 | #84 | census 前后快照，类名关键词=skillui | 否 | 随管线再生成，是否入库需 PMO 定 | 11-27 11:16 |
| 226 | `data/status/archive/struct_holes_after_swordui_20261127.json` | ?? | 归档 | 管线生成 | #75 | census 前后快照，类名关键词=swordui | 否 | 随管线再生成，是否入库需 PMO 定 | 11-27 06:31 |
| 227 | `data/status/archive/struct_holes_after_swordui_rev2_20261127.json` | ?? | 归档 | 管线生成 | #75 | census 前后快照，类名关键词=swordui | 否 | 随管线再生成，是否入库需 PMO 定 | 11-27 07:05 |
| 228 | `data/status/archive/struct_holes_before_equipui_20261127.json` | ?? | 归档 | 管线生成 | #82 | census 前后快照，类名关键词=equipui | 否 | 随管线再生成，是否入库需 PMO 定 | 11-27 07:26 |
| 229 | `data/status/archive/struct_holes_before_mainpropui_20261127.json` | ?? | 归档 | 管线生成 | #52 | census 前后快照，类名关键词=propui | 否 | 随管线再生成，是否入库需 PMO 定 | 11-27 04:31 |
| 230 | `data/status/archive/struct_holes_before_propui_20261127.json` | ?? | 归档 | 管线生成 | #52 | census 前后快照，类名关键词=propui | 否 | 随管线再生成，是否入库需 PMO 定 | 11-27 04:17 |
| 231 | `data/status/archive/struct_holes_before_skillui_20261127.json` | ?? | 归档 | 管线生成 | #84 | census 前后快照，类名关键词=skillui | 否 | 随管线再生成，是否入库需 PMO 定 | 11-27 11:16 |
| 232 | `data/status/archive/struct_holes_before_swordui_20261127.json` | ?? | 归档 | 管线生成 | #75 | census 前后快照，类名关键词=swordui | 否 | 随管线再生成，是否入库需 PMO 定 | 11-27 06:16 |
| 233 | `docs/audit/2026-11-26-r6-decision-brief.md` | M | 文档 | 文档/报告 | #23/#31 | B 级：文件名关键词「r6-」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 01:39 |
| 234 | `docs/audit/2026-11-27-402824-class-naming.md` | ?? | 文档 | 文档/报告 | #49 | B 级：文件名关键词「402824」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 04:13 |
| 235 | `docs/audit/2026-11-27-402824-identity.md` | ?? | 文档 | 文档/报告 | #49 | B 级：文件名关键词「402824」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 02:46 |
| 236 | `docs/audit/2026-11-27-backlog-to-exec-plan.md` | ?? | 文档 | 文档/报告 | #113 | B 级：文件名关键词「backlog」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 03:41 |
| 237 | `docs/audit/2026-11-27-c2dspark-size-evidence.md` | ?? | 文档 | 文档/报告 | #110 | B 级：文件名关键词「c2dspark」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 05:49 |
| 238 | `docs/audit/2026-11-27-ccbrolestate-ctor-bound.md` | ?? | 文档 | 文档/报告 | #116 | B 级：文件名关键词「ccbrolestate」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 06:06 |
| 239 | `docs/audit/2026-11-27-ccbstage-three-sizes.md` | ?? | 文档 | 报告/规格 | #78 | 内容=CCBStage 三尺寸三证 | 是 |  | 11-27 06:10 |
| 240 | `docs/audit/2026-11-27-ccctdata-430k-hole-census.md` | ?? | 文档 | 文档/报告 | #89 | B 级：文件名关键词「ccctdata」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 02:26 |
| 241 | `docs/audit/2026-11-27-ccctdata-census-batch1.md` | ?? | 文档 | 文档/报告 | #89 | B 级：文件名关键词「ccctdata」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 11:20 |
| 242 | `docs/audit/2026-11-27-ccctdata-census-batch2.md` | ?? | 文档 | 文档/报告 | #89 | B 级：文件名关键词「ccctdata」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 12:13 |
| 243 | `docs/audit/2026-11-27-ccctdata-census-gonogo.md` | ?? | 文档 | 文档/报告 | #89 | B 级：文件名关键词「ccctdata」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 12:34 |
| 244 | `docs/audit/2026-11-27-ccctdata-census-plan.md` | ?? | 文档 | 文档/报告 | #89 | B 级：文件名关键词「ccctdata」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 10:34 |
| 245 | `docs/audit/2026-11-27-checker-rev3.md` | ?? | 文档 | 文档/报告 | #64/#80/#126/#146/#160/#166 | B 级：文件名关键词「checker」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 19:53 |
| 246 | `docs/audit/2026-11-27-checker-stateui-entry.md` | ?? | 文档 | 文档/报告 | #161 | B 级：文件名关键词「stateui」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 22:59 |
| 247 | `docs/audit/2026-11-27-commit-inventory.md` | ?? | 文档 | 文档/报告 | #51 | B 级：文件名关键词「commit-inventory」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 03:26 |
| 248 | `docs/audit/2026-11-27-equipui-expectation-baseline.md` | ?? | 文档 | 文档/报告 | #82 | B 级：文件名关键词「equipui」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 01:58 |
| 249 | `docs/audit/2026-11-27-equipui-landing-crosscheck.md` | ?? | 文档 | 文档/报告 | #82 | B 级：文件名关键词「equipui」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 08:41 |
| 250 | `docs/audit/2026-11-27-lineupui-expectation-baseline.md` | ?? | 文档 | 文档/报告 | #83 | B 级：文件名关键词「lineupui」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 02:17 |
| 251 | `docs/audit/2026-11-27-lineupui-thirdparty-review.md` | ?? | 文档 | 文档/报告 | #83 | B 级：文件名关键词「lineupui」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 12:21 |
| 252 | `docs/audit/2026-11-27-mainpropui-expectation-baseline.md` | ?? | 文档 | 文档/报告 | #52 | B 级：文件名关键词「propui」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 01:50 |
| 253 | `docs/audit/2026-11-27-mainpropui-placement-third-party.md` | ?? | 文档 | 文档/报告 | #52 | B 级：文件名关键词「propui」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 07:47 |
| 254 | `docs/audit/2026-11-27-propui-164-attrib-gen.py` | ?? | 文档 | 文档/报告 | #52 | B 级：文件名关键词「propui」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 19:43 |
| 255 | `docs/audit/2026-11-27-propui-expectation-baseline.md` | ?? | 文档 | 文档/报告 | #52 | B 级：文件名关键词「propui」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 01:43 |
| 256 | `docs/audit/2026-11-27-propui-placement-exec-plan.md` | ?? | 文档 | 文档/报告 | #52 | B 级：文件名关键词「propui」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 02:30 |
| 257 | `docs/audit/2026-11-27-propui-saleui-residuals.md` | ?? | 文档 | 文档/报告 | #52 | B 级：文件名关键词「propui」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 05:42 |
| 258 | `docs/audit/2026-11-27-r5r7-landed-vs-oracle.md` | ?? | 文档 | 文档/报告 | #52/#61/#75/#82/#83/#84/#110 | B 级：文件名关键词「r7-」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 04:26 |
| 259 | `docs/audit/2026-11-27-r6-evidence-ledger-gap.md` | ?? | 文档 | 文档/报告 | #23/#31 | B 级：文件名关键词「r6-」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 02:15 |
| 260 | `docs/audit/2026-11-27-r6-landing-crosscheck.md` | ?? | 文档 | 文档/报告 | #23/#31 | B 级：文件名关键词「r6-」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 09:11 |
| 261 | `docs/audit/2026-11-27-r7-backfill-evidence.md` | ?? | 文档 | 文档/报告 | #52/#61/#75/#82/#83/#84/#110 | B 级：文件名关键词「r7-」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 04:07 |
| 262 | `docs/audit/2026-11-27-r7-checker-six-class.md` | ?? | 文档 | 文档/报告 | #64/#80/#126/#146/#160/#166 | B 级：文件名关键词「r7-checker」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 06:23 |
| 263 | `docs/audit/2026-11-27-r7-checker.md` | ?? | 文档 | 文档/报告 | #64/#80/#126/#146/#160/#166 | B 级：文件名关键词「r7-checker」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 04:30 |
| 264 | `docs/audit/2026-11-27-r7-final-readout.md` | ?? | 文档 | 文档/报告 | #52/#61/#75/#82/#83/#84/#110 | B 级：文件名关键词「r7-」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 09:48 |
| 265 | `docs/audit/2026-11-27-r7-landing-board-rev2.md` | ?? | 文档 | 文档/报告 | #126 | B 级：文件名关键词「r7-landing-board」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 15:52 |
| 266 | `docs/audit/2026-11-27-r7-landing-board.md` | ?? | 文档 | 文档/报告 | #126 | B 级：文件名关键词「r7-landing-board」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 06:23 |
| 267 | `docs/audit/2026-11-27-r7-manifest-gen.py` | ?? | 文档 | 文档/报告 | #126 | B 级：文件名关键词「manifest」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 02:51 |
| 268 | `docs/audit/2026-11-27-r7-oracle-errata.md` | ?? | 文档 | 文档/报告 | #52/#61/#75/#82/#83/#84/#110 | B 级：文件名关键词「r7-」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 04:55 |
| 269 | `docs/audit/2026-11-27-r7-placement-exec-plans.md` | ?? | 文档 | 文档/报告 | #52/#61/#75/#82/#83/#84/#110 | B 级：文件名关键词「r7-」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 02:51 |
| 270 | `docs/audit/2026-11-27-r8-batch1-oracle-2.md` | ?? | 文档 | oracle 取证 | #113 | R8 候选六类的逐类 oracle 轮（#113 立项后的取证准备）；同族 oracle-6 已由 #155 交付（B 级） | 是 | 需与 #155 报告区分：本文件非 #155 交付物 | 11-27 14:09 |
| 271 | `docs/audit/2026-11-27-r8-batch1-oracle-3.md` | ?? | 文档 | oracle 取证 | #113 | R8 候选六类的逐类 oracle 轮（#113 立项后的取证准备）；同族 oracle-6 已由 #155 交付（B 级） | 是 | 需与 #155 报告区分：本文件非 #155 交付物 | 11-27 15:46 |
| 272 | `docs/audit/2026-11-27-r8-batch1-oracle-4-gen.py` | ?? | 文档 | oracle 取证 | #113 | R8 候选六类的逐类 oracle 轮（#113 立项后的取证准备）；同族 oracle-6 已由 #155 交付（B 级） | 是 | 需与 #155 报告区分：本文件非 #155 交付物 | 11-27 17:23 |
| 273 | `docs/audit/2026-11-27-r8-batch1-oracle-4.md` | ?? | 文档 | oracle 取证 | #113 | R8 候选六类的逐类 oracle 轮（#113 立项后的取证准备）；同族 oracle-6 已由 #155 交付（B 级） | 是 | 需与 #155 报告区分：本文件非 #155 交付物 | 11-27 17:23 |
| 274 | `docs/audit/2026-11-27-r8-batch1-oracle-5.md` | ?? | 文档 | oracle 取证 | #113 | R8 候选六类的逐类 oracle 轮（#113 立项后的取证准备）；同族 oracle-6 已由 #155 交付（B 级） | 是 | 需与 #155 报告区分：本文件非 #155 交付物 | 11-27 18:47 |
| 275 | `docs/audit/2026-11-27-r8-batch1-oracle-6-gen.py` | ?? | 文档 | 报告/规格 | #155 | 同 #155 报告的生成器（报告头写 TABLE_MD5） | 是 |  | 11-27 22:18 |
| 276 | `docs/audit/2026-11-27-r8-batch1-oracle-6.md` | ?? | 文档 | 报告/规格 | #155 | #155 卡面即「第六类 oracle」；报告文件名 oracle-6 | 是 |  | 11-27 22:19 |
| 277 | `docs/audit/2026-11-27-r8-batch1-oracle-7-gen.py` | ?? | 文档 | oracle 取证 | #113 | R8 候选六类的逐类 oracle 轮（#113 立项后的取证准备）；同族 oracle-6 已由 #155 交付（B 级） | 是 | 需与 #155 报告区分：本文件非 #155 交付物 | 11-27 22:28 |
| 278 | `docs/audit/2026-11-27-r8-batch1-oracle-7.md` | ?? | 文档 | oracle 取证 | #113 | R8 候选六类的逐类 oracle 轮（#113 立项后的取证准备）；同族 oracle-6 已由 #155 交付（B 级） | 是 | 需与 #155 报告区分：本文件非 #155 交付物 | 11-27 22:28 |
| 279 | `docs/audit/2026-11-27-r8-batch1-oracle.md` | ?? | 文档 | oracle 取证 | #113 | R8 候选六类的逐类 oracle 轮（#113 立项后的取证准备）；同族 oracle-6 已由 #155 交付（B 级） | 是 | 需与 #155 报告区分：本文件非 #155 交付物 | 11-27 13:40 |
| 280 | `docs/audit/2026-11-27-r8-candidate-list.md` | ?? | 文档 | 报告/规格 | #113 | R8 候选表=#113 交付 | 是 |  | 11-27 12:58 |
| 281 | `docs/audit/2026-11-27-r8-t1-landing-review.md` | ?? | 文档 | 报告/规格 | #119 | R8-T1 落位核对（#116 的对抗复核卡） | 是 |  | 11-27 15:18 |
| 282 | `docs/audit/2026-11-27-r8-t2-landing-review.md` | ?? | 文档 | 报告/规格 | #122 | R8-T2 落位核对（#120 的对抗复核卡） | 是 |  | 11-27 17:19 |
| 283 | `docs/audit/2026-11-27-r8-t3-landing-review-gen.py` | ?? | 文档 | 报告/规格 | #131 | 同上生成器 | 是 |  | 11-27 17:28 |
| 284 | `docs/audit/2026-11-27-r8-t3-landing-review.md` | ?? | 文档 | 报告/规格 | #131 | R8-T3 落位核对（#128 的对抗复核卡） | 是 |  | 11-27 17:29 |
| 285 | `docs/audit/2026-11-27-r8-t4-double-landing-check.md` | ?? | 文档 | 报告/规格 | #135 | R8-T4 双落位核对（#133/#134） | 是 |  | 11-27 18:23 |
| 286 | `docs/audit/2026-11-27-r8-t5-binary-check.md` | ?? | 文档 | 报告/规格 | #149 | R8-T5 UITitle 二进制复核（#145 的核对卡） | 是 |  | 11-27 22:22 |
| 287 | `docs/audit/2026-11-27-r8-t6-uicoverfrm-crosscheck-gen.py` | ?? | 文档 | 文档/报告 | #156 | B 级：文件名关键词「uicoverfrm」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 23:52 |
| 288 | `docs/audit/2026-11-27-r8-t6-uicoverfrm-crosscheck.md` | ?? | 文档 | 文档/报告 | #156 | B 级：文件名关键词「uicoverfrm」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 23:53 |
| 289 | `docs/audit/2026-11-27-residual-hole-ledger-gen.py` | ?? | 文档 | 报告/规格 | #143 | 同上生成器 | 是 |  | 11-27 17:44 |
| 290 | `docs/audit/2026-11-27-residual-hole-ledger.md` | ?? | 文档 | 报告/规格 | #143 | 内容=残余洞台账（#143 定谳任务） | 是 |  | 11-27 17:44 |
| 291 | `docs/audit/2026-11-27-round-readout-reconciliation.md` | M | 文档 | 报告/规格 | #126 | 读数对账（#126 收官读数族的输入） | 是 |  | 11-27 01:05 |
| 292 | `docs/audit/2026-11-27-round-status-refresh.md` | ?? | 文档 | 报告/规格 | #100 | 状态刷新（#100 R7 收官） | 是 |  | 11-27 03:26 |
| 293 | `docs/audit/2026-11-27-skillui-landing-review.md` | ?? | 文档 | 文档/报告 | #84 | B 级：文件名关键词「skillui」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 14:39 |
| 294 | `docs/audit/2026-11-27-stateui-method-attribution-gen.py` | ?? | 文档 | 文档/报告 | #161 | B 级：文件名关键词「stateui」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 16:36 |
| 295 | `docs/audit/2026-11-27-stateui-method-attribution.md` | ?? | 文档 | 文档/报告 | #161 | B 级：文件名关键词「stateui」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 16:43 |
| 296 | `docs/audit/2026-11-27-swordui-attribution-evidence.md` | ?? | 文档 | 文档/报告 | #75 | B 级：文件名关键词「swordui」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 02:20 |
| 297 | `docs/audit/2026-11-27-swordui-landing-oracle.md` | ?? | 文档 | 文档/报告 | #75 | B 级：文件名关键词「swordui」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 05:36 |
| 298 | `docs/audit/2026-11-27-swordui-placement-third-party.md` | ?? | 文档 | 文档/报告 | #75 | B 级：文件名关键词「swordui」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 07:30 |
| 299 | `docs/audit/2026-11-27-uicoverfrm-prebaseline.md` | ?? | 文档 | 文档/报告 | #156 | B 级：文件名关键词「uicoverfrm」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 23:26 |
| 300 | `docs/audit/2026-11-27-uigamefrm-0xf40-identity.md` | ?? | 文档 | 文档/报告 | #31 | B 级：文件名关键词「uigamefrm」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 07:15 |
| 301 | `docs/audit/2026-11-27-uigamefrm-residual-adjudication.md` | ?? | 文档 | 文档/报告 | #31 | B 级：文件名关键词「uigamefrm」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 06:46 |
| 302 | `docs/audit/2026-11-28-identity-debt-batch2.md` | ?? | 文档 | 文档/报告 | #49 | B 级：文件名关键词「identity」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 23:02 |
| 303 | `docs/audit/2026-11-28-placeholder-freeze.md` | ?? | 文档 | 规则登记 | 待认领 | 报告未写卡号、无 tsk id；内容=Human「占位名冻结」裁定的登记说明 | 否 | 理由：需 PMO 指定承接卡（或确认为看板外产物） | 11-28 02:22 |
| 304 | `docs/audit/2026-11-28-rename-batch1.md` | ?? | 文档 | 报告/规格 | #71 | 抬头「任务 #71」写域=UITitle_JDHY/SaleUI | 是 |  | 11-28 00:14 |
| 305 | `docs/audit/2026-11-28-rename-batch2.md` | ?? | 文档 | 报告/规格 | #72 | 抬头「卡号：#72」写域=10 个 graph | 是 |  | 11-28 01:34 |
| 306 | `docs/audit/2026-11-28-uicoverfrm-method-residue-and-checker.md` | ?? | 文档 | 文档/报告 | #156 | B 级：文件名关键词「uicoverfrm」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-28 01:19 |
| 307 | `docs/audit/2026-11-28-uicoverfrm-method-residue-gen.py` | ?? | 文档 | 文档/报告 | #156 | B 级：文件名关键词「uicoverfrm」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-28 01:18 |
| 308 | `docs/audit/2026-11-28-undeclared-global-addressof.md` | ?? | 文档 | 报告/规格 | #76 | 抬头「任务 #76」globals 0x0056f314 | 是 |  | 11-28 01:36 |
| 309 | `docs/handoff/2026-11-26-r4-attribution-0x4a2150-lost.md` | ?? | 文档 | R4归因 | #1 | 内容=0x4A2150 LOST 归因，即 #1 交付 | 是 |  | 11-26 20:31 |
| 310 | `docs/handoff/2026-11-26-struct-hole-campaign-handoff-errata.md` | ?? | 文档 | 战役交接勘误 | 跨卡(#1–#169) | 同上 | 是 |  | 11-26 21:33 |
| 311 | `docs/handoff/2026-11-26-struct-hole-campaign-handoff.md` | M | 文档 | 战役交接 | 跨卡(#1–#169) | 战役级交接文档，非单卡；mtime 11-26 21:07 | 是 | 建议随 B3 文档批提交 | 11-26 21:07 |
| 312 | `docs/handoff/2026-11-27-r4-r6-closeout-handoff.md` | M | 文档 | R4/R6收口 | #51/#46 | 提交 140c59b5d 抬头即 #51/#46 收口 | 是 |  | 11-27 11:27 |
| 313 | `docs/knowledge/MEMORY.md` | M | 文档 | 记忆 | #11 | 战役记忆；mtime 11-27 02:52 与 R6 立案窗口同刻 | 是 |  | 11-27 02:52 |
| 314 | `docs/knowledge/kairos/2026/11/2026-11-27.md` | M | 文档 | 日记 | #11 | 同上窗口 | 是 |  | 11-27 02:52 |
| 315 | `docs/knowledge/pattern_chimera_class_split_by_object_identity.md` | ?? | 文档 | 模式笔记 | #49 | 内容=嵌合类按对象身份拆分（#49 402,824B 身份裁决的产物） | 是 |  | 11-27 01:23 |
| 316 | `docs/specs/2026-11-27-architecture-debt-batch1-check.md` | ?? | 文档 | 文档/报告 | #11 | B 级：文件名关键词「architecture-debt」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 02:56 |
| 317 | `docs/specs/2026-11-27-architecture-debt-roadmap.md` | ?? | 文档 | 文档/报告 | #11 | B 级：文件名关键词「architecture-debt」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 02:02 |
| 318 | `docs/specs/2026-11-27-propui-size-164-evidence.md` | ?? | 文档 | 文档/报告 | #52 | B 级：文件名关键词「propui」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 01:22 |
| 319 | `docs/specs/2026-11-27-pswo-a-dryrun.md` | ?? | 文档 | 报告/规格 | #64 | PSWO-A 干跑（#64 PSWO/UICaption 战役） | 是 |  | 11-27 11:50 |
| 320 | `docs/specs/2026-11-27-r4-45-takeover-assessment.md` | ?? | 文档 | 报告/规格 | #13/#15 | R4-45 接管评估（R4 实施卡族） | 是 |  | 11-27 05:00 |
| 321 | `docs/specs/2026-11-27-r4-screenfade-landing-plan.md` | ?? | 文档 | 文档/报告 | #13/#15 | B 级：文件名关键词「screenfade」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 02:46 |
| 322 | `docs/specs/2026-11-27-r4-screenfade-minimal-experiment.md` | ?? | 文档 | 文档/报告 | #13/#15 | B 级：文件名关键词「screenfade」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 03:16 |
| 323 | `docs/specs/2026-11-27-r5-saleui-tail-placement.md` | ?? | 文档 | 报告/规格 | #35 | R5 SaleUI 尾部落位（#35） | 是 |  | 11-27 03:22 |
| 324 | `docs/specs/2026-11-27-r6-2-4-annotation-landing-plan.md` | ?? | 文档 | 文档/报告 | #23/#31 | B 级：文件名关键词「r6-」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 03:42 |
| 325 | `docs/specs/2026-11-27-r6-annotation-landing-plan.md` | ?? | 文档 | 文档/报告 | #23/#31 | B 级：文件名关键词「r6-」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 02:19 |
| 326 | `docs/specs/2026-11-27-r6-six-plan-integration-audit.md` | ?? | 文档 | 文档/报告 | #23/#31 | B 级：文件名关键词「r6-」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 03:56 |
| 327 | `docs/specs/2026-11-27-r6-t2-uigamefrm-placement.md` | ?? | 文档 | 文档/报告 | #31 | B 级：文件名关键词「uigamefrm」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 02:35 |
| 328 | `docs/specs/2026-11-27-r7-t1-propui-placement.md` | ?? | 文档 | 文档/报告 | #52 | B 级：文件名关键词「propui」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 04:20 |
| 329 | `docs/specs/2026-11-27-r7-t2-mainpropui-placement.md` | ?? | 文档 | 文档/报告 | #52 | B 级：文件名关键词「propui」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 05:59 |
| 330 | `docs/specs/2026-11-27-r7-t3-swordui-placement.md` | ?? | 文档 | 文档/报告 | #75 | B 级：文件名关键词「swordui」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 07:05 |
| 331 | `docs/specs/2026-11-27-r7-t4-equipui-placement.md` | ?? | 文档 | 文档/报告 | #82 | B 级：文件名关键词「equipui」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 08:12 |
| 332 | `docs/specs/2026-11-27-r7-t6-skillui-placement.md` | ?? | 文档 | 文档/报告 | #84 | B 级：文件名关键词「skillui」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 12:23 |
| 333 | `docs/specs/2026-11-27-screenfade-size-4b-evidence.md` | ?? | 文档 | 文档/报告 | #13/#15 | B 级：文件名关键词「screenfade」→ 该类落位/核对卡（文件内无 tsk id） | 是 |  | 11-27 01:50 |
| 334 | `docs/ui-inventory/` | ?? | 文档 | 目录 | #165 | 目录未入库；#165 报告路径在其下（C11c 准备包） | 是 | #165 仍在飞，等其提交 | 11-28 02:17 |
| 335 | `.zcode/workflow-drafts/` | ?? | 杂项 | 目录 | 无卡号 | .zcode 草稿目录未入库；无卡声明；建议 gitignore | 否 | 理由：工具残留，非产出物 | 11-25 08:21 |
| 336 | `README.md` | M | 杂项 | 读数刷新 | #100 | mtime 11-27 09:48 与 #100「R7 收官读数刷新」报告 docs/audit/2026-11-27-r7-final-readout.md 09:48 同刻 | 是 |  | 11-27 09:48 |
| 337 | `memory/` | ?? | 杂项 | 目录 | 无卡号 | 仓内 memory/ 目录（非 Mnemon 记忆），无卡声明；建议 gitignore | 否 | 理由：非产出物 | 11-26 18:41 |
| 338 | `original/PAL3.exe.i64.bak-20261125-retire` | ?? | 杂项 | IDA 备份 | 无卡号 | 11-25 退役流程备份；不入库更合理 | 否 | 理由：88MB 二进制，建议 gitignore | 11-25 22:42 |
| 339 | `thirdparty/ghidra-mcp` | M | 杂项 | 指针变化 | 无卡号 | submodule 指针；与看板卡无关 | 否 | 理由：属工具链，单独裁决 | 11-02 15:31 |
| 340 | `thirdparty/pal3-redivivus` | M | 杂项 | 指针变化 | 无卡号 | 同上（工具链外部仓指针） | 否 | 理由：与看板卡无关，单独裁决 | 11-27 22:28 |
| 341 | `data/annotations/archive/gbBinkVideo_retired_20261125.json` | ?? | 注解 | 退役归档 | 无卡号 | mtime 11-25 18:35，早于看板 #1（最早卡）；属 W2 退役战役产物 | 否 | 理由：无对应看板卡，PMO 决定是否版本化 | 11-25 18:35 |
| 342 | `data/annotations/archive/placeholder_names_frozen_20261127.json` | ?? | 注解 | 占位名快照 | 待认领 | docs/audit/2026-11-28-placeholder-freeze.md 未写卡号；生成器产物 | 否 | 理由：报告缺卡号，需 PMO 认领 | 11-28 02:22 |
| 343 | `data/annotations/globals.json` | M | 注解 | 全局登记 | #76 | docs/audit/2026-11-28-undeclared-global-addressof.md 抬头任务 #76 明写「globals.json 加 0x0056f314」 | 是 | 需与同卡报告同批 | 11-28 01:04 |
| 344 | `data/annotations/literal_pool.json` | M | 注解 | 语料重渲 | #161 | 字面量池由 apply/export 重渲；mtime 01:35 在 #161 收口 apply 后（B 级） | 否 | 理由：随 apply/export 再生成，是否入库需 PMO 定 | 11-28 01:35 |
| 345 | `data/annotations/structs/CCBCamControl.json` | M | 注解 | 方法删除/归属 | #127+#141 | #127 取证清册 + #141 实施（0x48xxxx 族迁移）；mtime 11-27 19:02 落在 #141 的 r141e 窗口 | 否 | 理由：需按 #141 的逐文件清单核对是否夹带 | 11-27 19:02 |
| 346 | `data/annotations/structs/CCBRoleState.json` | M | 注解 | 落位/成员 | #116 | R8-T1 对象=CCBRoleState（#113 候选第1位→#116） | 是 |  | 11-27 13:52 |
| 347 | `data/annotations/structs/CCBStageCam.json` | M | 注解 | 方法删除 | #127+#141 | 同 CCBCamControl 的 0x48xxxx 族归属修正窗口 | 否 | 理由：需拆分核对 | 11-27 19:02 |
| 348 | `data/annotations/structs/CCBUIPanel.json` | M | 注解 | 落位/成员 | #128 | R8-T3 对象=CCBUIPanel（#124→#128） | 是 |  | 11-27 16:53 |
| 349 | `data/annotations/structs/EquipUI.json` | M | 注解 | 落位/成员 | #82 | R7-T4 对象=EquipUI（#51→#82） | 是 |  | 11-27 07:54 |
| 350 | `data/annotations/structs/MainPropUI.json` | M | 注解 | 落位/成员 | #61 | R7-T2 对象=MainPropUI（#51→#61） | 是 |  | 11-27 05:42 |
| 351 | `data/annotations/structs/RoleStatePanel.json` | M | 注解 | 改名 | #83 | 内容=m_unk_0x2afc8→m_pSwordUI（SwordUI 语义）；mtime 11-27 06:48 与 #69/#83 的 SwordUI 正名窗口一致（B 级） | 否 | 理由：改名未在 #69/#83 报告里逐条登记，需与卡报告核对后提交 | 11-27 06:48 |
| 352 | `data/annotations/structs/SaleUI.json` | M | 注解 | 正名/改名 | #71 | docs/audit/2026-11-28-rename-batch1.md 抬头「任务 #71」且写域含 SaleUI.json | 是 | 与 UITitle_JDHY 同批 | 11-27 22:59 |
| 353 | `data/annotations/structs/Scene.json` | M | 注解 | 方法删除 | #141 | 内容=删 ~Scene/Render/Update 等（-118 行）；与 #141「方法归属迁移」改动形态相同（B 级） | 否 | 理由：属方法层改动，需按 #141 清单核对 | 11-27 06:48 |
| 354 | `data/annotations/structs/SkillUI.json` | M | 注解 | 落位/成员 | #84 | R7-T6 对象=SkillUI（#56/#59→#84） | 是 |  | 11-27 12:21 |
| 355 | `data/annotations/structs/SwordUI.json` | M | 注解 | 落位/成员 | #75 | R7-T3 对象=SwordUI（#72→#75） | 是 |  | 11-27 08:42 |
| 356 | `data/annotations/structs/UIGameFrm.json` | M | 注解 | 落位/成员 | #31 | R6-T2 对象=UIGameFrm（#26→#31） | 是 |  | 11-27 02:18 |
| 357 | `data/annotations/structs/UIScenePanel.json` | M | 注解 | 落位/成员 | #120 | R8-T2 对象=UIScenePanel（#117→#120） | 是 |  | 11-27 15:11 |
| 358 | `data/annotations/structs/UITitle_JDHY.json` | M | 注解 | 正名/改名 | #71 | 同上（抬头任务 #71，写域含 UITitle_JDHY.json） | 是 | 与 SaleUI 同批 | 11-27 22:59 |
| 359 | `data/annotations/structs/direction_emitter_graph.json` | M | 注解 | 结构定界+note | #72 | docs/audit/2026-11-28-rename-batch2.md 抬头「卡号：#72（tsk_01M8ER3S4Q0XSAX25BVCED）」且写域=这 10 个 graph 文件 | 是 | 不新增成员，只补 note/evidence_level | 11-28 00:26 |
| 360 | `data/annotations/structs/elelife_emitter_graph.json` | M | 注解 | 结构定界+note | #72 | docs/audit/2026-11-28-rename-batch2.md 抬头「卡号：#72（tsk_01M8ER3S4Q0XSAX25BVCED）」且写域=这 10 个 graph 文件 | 是 | 不新增成员，只补 note/evidence_level | 11-28 00:26 |
| 361 | `data/annotations/structs/elerandvec_emitter_graph.json` | M | 注解 | 结构定界+note | #72 | docs/audit/2026-11-28-rename-batch2.md 抬头「卡号：#72（tsk_01M8ER3S4Q0XSAX25BVCED）」且写域=这 10 个 graph 文件 | 是 | 不新增成员，只补 note/evidence_level | 11-28 00:26 |
| 362 | `data/annotations/structs/emissionrate_emitter_graph.json` | M | 注解 | 结构定界+note | #72 | docs/audit/2026-11-28-rename-batch2.md 抬头「卡号：#72（tsk_01M8ER3S4Q0XSAX25BVCED）」且写域=这 10 个 graph 文件 | 是 | 不新增成员，只补 note/evidence_level | 11-28 00:26 |
| 363 | `data/annotations/structs/rgbcolor_particle_graph.json` | M | 注解 | 结构定界+note | #72 | docs/audit/2026-11-28-rename-batch2.md 抬头「卡号：#72（tsk_01M8ER3S4Q0XSAX25BVCED）」且写域=这 10 个 graph 文件 | 是 | 不新增成员，只补 note/evidence_level | 11-28 00:26 |
| 364 | `data/annotations/structs/rotation_particle_graph.json` | M | 注解 | 结构定界+note | #72 | docs/audit/2026-11-28-rename-batch2.md 抬头「卡号：#72（tsk_01M8ER3S4Q0XSAX25BVCED）」且写域=这 10 个 graph 文件 | 是 | 不新增成员，只补 note/evidence_level | 11-28 00:26 |
| 365 | `data/annotations/structs/rotmulti_emitter_graph.json` | M | 注解 | 结构定界+note | #72 | docs/audit/2026-11-28-rename-batch2.md 抬头「卡号：#72（tsk_01M8ER3S4Q0XSAX25BVCED）」且写域=这 10 个 graph 文件 | 是 | 不新增成员，只补 note/evidence_level | 11-28 00:26 |
| 366 | `data/annotations/structs/size_particle_graph.json` | M | 注解 | 结构定界+note | #72 | docs/audit/2026-11-28-rename-batch2.md 抬头「卡号：#72（tsk_01M8ER3S4Q0XSAX25BVCED）」且写域=这 10 个 graph 文件 | 是 | 不新增成员，只补 note/evidence_level | 11-28 00:26 |
| 367 | `data/annotations/structs/sizemulti_emitter_graph.json` | M | 注解 | 结构定界+note | #72 | docs/audit/2026-11-28-rename-batch2.md 抬头「卡号：#72（tsk_01M8ER3S4Q0XSAX25BVCED）」且写域=这 10 个 graph 文件 | 是 | 不新增成员，只补 note/evidence_level | 11-28 00:26 |
| 368 | `data/annotations/structs/vertexalpha_particle_graph.json` | M | 注解 | 结构定界+note | #72 | docs/audit/2026-11-28-rename-batch2.md 抬头「卡号：#72（tsk_01M8ER3S4Q0XSAX25BVCED）」且写域=这 10 个 graph 文件 | 是 | 不新增成员，只补 note/evidence_level | 11-28 00:26 |
| 369 | `data/status/adjudication_queue.json` | M | 状态 | 状态/读数 | #161 | 状态队列；mtime 01:38 在 #161 apply 后 | 否 | 需 PMO 定（状态文件是否版本化） | 11-28 01:38 |
| 370 | `data/status/base_projection_fix_20261126.md` | ?? | 状态 | 状态/读数 | #6/#8 | 文件名 base_projection_fix = #6/#8 codegen 修复 | 否 | 需 PMO 定（状态文件是否版本化） | 11-26 21:16 |
| 371 | `data/status/check_baseline_errors.json` | M | 状态 | 状态/读数 | #151/#161 | check 冻结基线；mtime 11-27 13:19 与 #151/#161 收口后的 check 刷新同窗（B 级） | 否 | 需 PMO 定（状态文件是否版本化） | 11-27 13:19 |
| 372 | `data/status/dossier_pending.json` | M | 状态 | 状态/读数 | #111 | 挂账清册；#111 CCCTData go/no-go 与 #113 立项的输入，mtime 11-27 11:33 | 否 | 需 PMO 定（状态文件是否版本化） | 11-27 11:33 |
| 373 | `data/status/evidence_ledger.json` | M | 状态 | 状态/读数 | 跨卡 | #166 等卡持续 add；mtime 01:49 与 #166 ev 登记同窗口 | 否 | 需 PMO 定（状态文件是否版本化） | 11-28 01:49 |
| 374 | `data/status/lvar_feasibility_20261126.md` | ?? | 状态 | 状态/读数 | #14 | 文件名 L-VAR 可行性 = #14 待批决策包 | 否 | 需 PMO 定（状态文件是否版本化） | 11-26 20:31 |
| 375 | `data/status/match_red_attribution_20261126.md` | ?? | 状态 | 状态/读数 | #1 | match 棘轮红归因另一份报告（#1 同议题） | 否 | 需 PMO 定（状态文件是否版本化） | 11-26 20:29 |
| 376 | `data/status/match_red_attribution_qa_20261126.md` | ?? | 状态 | 状态/读数 | #1 | 同上 QA 版 | 否 | 需 PMO 定（状态文件是否版本化） | 11-27 08:59 |
| 377 | `data/status/n22_pair_closure.json` | M | 状态 | 状态/读数 | 管线生成 | census N22 配对闭合读数，随 census 再生成 | 否 | 随管线再生成 | 11-28 02:24 |
| 378 | `data/status/pal3_registry.jsonl` | M | 状态 | 状态/读数 | 管线生成 | registry 再生成（apply/export 路径） | 否 | 随管线再生成 | 11-28 01:48 |
| 379 | `data/status/pending/multi_claim_ledger.json` | M | 状态 | 状态/读数 | #111 | 多认领台账；#111/#113 窗口 | 否 | 需 PMO 定（状态文件是否版本化） | 11-27 11:33 |
| 380 | `data/status/r110_type_debt_20261127.md` | ?? | 状态 | 状态/读数 | #110 | R7-T7 类型债（文件名 r110） | 否 | 需 PMO 定（状态文件是否版本化） | 11-27 13:45 |
| 381 | `data/status/r116_r8t1_ccbrolestate_20261127.md` | ?? | 状态 | 状态/读数 | #116 | 文件名 r116 | 否 | 需 PMO 定（状态文件是否版本化） | 11-27 14:31 |
| 382 | `data/status/r120_r8t2_uiscenepanel_20261127.md` | ?? | 状态 | 状态/读数 | #120 | 文件名 r120 | 否 | 需 PMO 定（状态文件是否版本化） | 11-27 16:11 |
| 383 | `data/status/r128_r8t3_ccbuipanel_20261127.md` | ?? | 状态 | 状态/读数 | #128 | 文件名 r128 | 否 | 需 PMO 定（状态文件是否版本化） | 11-27 17:09 |
| 384 | `data/status/r133_r8t4_maineqipui_20261127.md` | ?? | 状态 | 状态/读数 | #133 | 文件名 r133 | 否 | 需 PMO 定（状态文件是否版本化） | 11-27 17:50 |
| 385 | `data/status/r134_r8t4_maineqipui_20261127.md` | ?? | 状态 | 状态/读数 | #134 | 文件名 r134 | 否 | 需 PMO 定（状态文件是否版本化） | 11-27 18:07 |
| 386 | `data/status/r141_stateui_lineup_methods_20261127.md` | ?? | 状态 | 状态/读数 | #141 | 文件名 r141 | 否 | 需 PMO 定（状态文件是否版本化） | 11-27 20:18 |
| 387 | `data/status/r4_sefmgr_placement_report_20261126.md` | ?? | 状态 | 状态/读数 | #13 | 文件名 r4_sefmgr+#13 报告 | 否 | 需 PMO 定（状态文件是否版本化） | 11-26 22:42 |
| 388 | `data/status/r89_ccctdata_cleanup_report_20261127.md` | ?? | 状态 | 状态/读数 | #89 | 文件名 r89 | 否 | 需 PMO 定（状态文件是否版本化） | 11-27 09:59 |
| 389 | `data/status/s4_baseline.json` | M | 状态 | 状态/读数 | 管线生成 | match 基线；由 match 写，禁止手改 | 否 | 随管线再生成 | 11-28 01:48 |
| 390 | `data/status/s4_diff_detail.json` | M | 状态 | 状态/读数 | 管线生成 | match 明细；由 match 写 | 否 | 随管线再生成 | 11-28 01:48 |
| 391 | `data/status/s4_l1_identity_cur.json` | M | 状态 | 状态/读数 | 管线生成 | L1 身份表；由 match 写 | 否 | 随管线再生成 | 11-28 01:48 |
| 392 | `data/status/screeneffect_diag_20261126.md` | ?? | 状态 | 状态/读数 | #2/#13 | 文件名 ScreenEffect 诊断 = #2 交付 | 否 | 需 PMO 定（状态文件是否版本化） | 11-26 22:04 |
| 393 | `data/status/struct_holes_20261125.json` | M | 状态 | 状态/读数 | 管线生成 | census 快照；由 census_struct_holes.py 写 | 否 | 随管线再生成 | 11-28 01:49 |
| 394 | `data/status/vtable_transform_failures.md` | M | 状态 | 状态/读数 | 管线生成 | codegen vtable 变换失败台账；由 codegen 写 | 否 | 随管线再生成 | 11-28 01:40 |
| 395 | `include/gbengine/gbVisNode.h` | M | 生成物 | 类型/声明 | #6/#8 | 同上（mtime 11-27 01:32，与测试同批） | 否 | 理由：同上 | 11-27 01:32 |
| 396 | `pipeline/_logs/apply_export_basefix_20261126.log` | ?? | 生成物 | 管线日志 | #6/#8 | 文件名含 basefix 与 #6/#8 的 codegen 修复同批 | 否 | 随管线覆盖 | 11-26 20:58 |
| 397 | `pipeline/_logs/codegen_basefix_20261126.log` | ?? | 生成物 | 管线日志 | #6/#8 | 文件名含 basefix 与 #6/#8 的 codegen 修复同批 | 否 | 随管线覆盖 | 11-26 21:01 |
| 398 | `pipeline/_logs/loop_apply.log` | M | 生成物 | 管线日志 | #161 | pipeline/_logs 为 loop 直写日志；按 mtime 归属最近一次 loop 运行卡 | 否 | 随管线覆盖，不入库 | 11-28 00:00 |
| 399 | `pipeline/_logs/loop_codegen.log` | M | 生成物 | 管线日志 | #161 | pipeline/_logs 为 loop 直写日志；按 mtime 归属最近一次 loop 运行卡 | 否 | 随管线覆盖，不入库 | 11-28 00:07 |
| 400 | `pipeline/_logs/loop_export.log` | M | 生成物 | 管线日志 | #161 | pipeline/_logs 为 loop 直写日志；按 mtime 归属最近一次 loop 运行卡 | 否 | 随管线覆盖，不入库 | 11-28 00:03 |
| 401 | `pipeline/_logs/loop_match.log` | M | 生成物 | 管线日志 | #131 | pipeline/_logs 为 loop 直写日志；按 mtime 归属最近一次 loop 运行卡 | 否 | 随管线覆盖，不入库 | 11-27 03:12 |
| 402 | `pipeline/_logs/loop_probe.log` | M | 生成物 | 管线日志 | #161 | pipeline/_logs 为 loop 直写日志；按 mtime 归属最近一次 loop 运行卡 | 否 | 随管线覆盖，不入库 | 11-28 00:09 |
| 403 | `pipeline/_logs/match_basefix_20261126.log` | ?? | 生成物 | 管线日志 | #6/#8 | 文件名含 basefix 与 #6/#8 的 codegen 修复同批 | 否 | 随管线覆盖 | 11-26 21:10 |

## 3. 生成物与状态文件（单列组）

`asm/pal3/`、`pal3/src/` 在本快照里**不在 `git status` 中**（生成树被 .gitignore 忽略或已与索引一致），故本组实际由下列路径构成：
- `data/status/archive/*`（归档日志/快照）：**随管线再生成**，历史价值高但可重跑；是否版本化需 PMO 定。
- `data/status/*.json`（census / s4_baseline / s4_diff_detail / struct_holes / registry）：**随管线再生成**，写入方分别是 census、match、apply/export。
- `pipeline/_logs/*`：loop 直写日志，**每次运行覆盖**，不建议入库。
- `original/PAL3.exe.i64.bak-20261125-retire`（88MB）：退役备份，**建议 gitignore**。

## 4. 建议分批（按依赖：被引用的先提交）

| 批次 | 文件数 | 归属卡 | 前置 | 可否独立 | 风险 |
|---|---|---|---|---|---|
| B1 注解主批（R8/R7 落位+正名，单卡文件） | 24 | #116/#120/#128/#82/#61/#84/#75/#31/#71/#72/#76 | 无（#169 已先提交 StateUI 线） | 可 | check 闸会跑 N13a；必须逐文件 `git add`，禁止 `-A` |
| B2 归属修正批（含 0x48xxxx 族，跨卡共改） | 2 | #127+#141 等（见逐行表「+」组合卡） | B1（同文件族不同员，须先按成员拆分再提交） | 否 | 拆错会把两卡改动混进一笔提交 |
| B3 文档批（audit/specs/handoff/knowledge/ui-inventory） | 102 | 见逐行表；#165 目录仍在飞 | B1/B2（报告引用注解读数） | 部分可 | 跨卡文档多，建议按卡再拆小批 |
| B4 状态/读数批 | 26 | 见逐行表（多为管线生成） | B1（读数由注解生成） | 否（需 PMO 定是否版本化） | s4_baseline 等被 match 写，提交后下一次 match 立即又改 |
| B5 归档批 | 227 | r<N> 前缀（见逐行表） | B1/B2（日志内容来自这些运行） | 可 | 文件多，建议只保留每卡 final 一份 |
| B6 工具/测试/生成物批 | 13 | 见逐行表（含 #167 已提交、#64…#166 核对器待入库） | 无 | 可 | tools/r7_check 目录级，需一次成型 |
| B7 未决批（**全部**待认领/无卡号） | 9 | 见 §5；这 9 行已被强制从 B1/B3/B6 移出，B1/B3/B6 的「可独立提交」只覆盖有主文件 | 需 PMO 答复 | 否 | 不得擅自提交 |

## 5. 待认领清单（逐条给原因，不并成「其它」）

> 本节 9 行 = B7 未决批全体（已从 B1/B3/B6 强制移出，脚本断言 len(B7)==9）。这些行在 PMO 指认卡之前**不得随任何批次提交**。

| 路径 | 原因 |
|---|---|
| `tools/ida/pal3_export_names.py` | 需 PMO 指认卡 |
| `docs/audit/2026-11-28-placeholder-freeze.md` | 需 PMO 指定承接卡（或确认为看板外产物） |
| `.zcode/workflow-drafts/` | 工具残留，非产出物 |
| `memory/` | 非产出物 |
| `original/PAL3.exe.i64.bak-20261125-retire` | 88MB 二进制，建议 gitignore |
| `thirdparty/ghidra-mcp` | 属工具链，单独裁决 |
| `thirdparty/pal3-redivivus` | 与看板卡无关，单独裁决 |
| `data/annotations/archive/gbBinkVideo_retired_20261125.json` | 无对应看板卡，PMO 决定是否版本化 |
| `data/annotations/archive/placeholder_names_frozen_20261127.json` | 报告缺卡号，需 PMO 认领 |

## 6. 复现

```bash
python3 docs/handoff/commit-backlog-map-gen.py --snapshot /tmp/wtm/snap_A.txt
# 断言：打印「rows=<n>」；报告第 0 节行数与本表行数一致；同一分钟连跑两遍 md5 相同
# 注：md5 含 mtime 列，未跟踪文件被管线重写时跨时点 md5 会变（行数不变）；比对「两遍一致」须在同一分钟窗口内
```
