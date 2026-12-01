# adjthunk 收尾 9 键 + 0x00542120 一址一归属（#247）

生成时间：2026-12-01。本卡只改 9 个 name/slot 键，不动任何偏移/尺寸/sig_model。

## 1. 9 键逐个结论

| # | 类 | 键 | 旧址/旧名 | 新名 | 依据（体形原文） |
|---|---|---|---|---|---|
| 1 | UICaption | method `0x004506c0` | `~UICaption_adjthunk` | `~UICaption_450370` | `4506c0: 83 e9 48  sub ecx,0x48` + `e9 ab fc ff ff  jmp 0x450370`（`??1UICaption` 完整形） |
| 2 | PalScriptWaitObj | slot0 `0x0044ab40` | `UICaption_dtor_adjthunk` | `~UICaption_44a7d0` | `44ab40: 83 e9 44  sub ecx,0x44` + `jmp 0x44a7d0`（`~UICaption` 删除形）；该表把它挂在 PalScriptWaitObj 名下，属表伤，名以目标为准 |
| 3 | Role | method `0x0041be20` | `_ScriptObj_adjthunk1` | `DeleteRole_411bd0` | `41be20: 83 e9 38  sub ecx,0x38` + `jmp 0x411bd0`（`??_GRole`，删除式） |
| 4 | CEffect | method `0x004c88b0` | `CreateOnePartical_adjthunk` | `UpdateFrame_4c7150` | `4c88b0: 83 e9 0c  sub ecx,0xc` + `jmp 0x4c7150`（`CEffExplosive::UpdateFrame`） |
| 5 | CEffMeteor | method `0x004cd9f0` | `CreateTask_adjthunk` | `UpdateFrame_4cbfc0` | `4cd9f0: 83 e9 0c` + `jmp 0x4cbfc0`（`CEffMeteor::UpdateFrame`） |
| 6 | CEffMeteor | slot `0x004cd9f0` | `CreateTask_adjthunk` | `UpdateFrame_4cbfc0` | 同址同体；slot 与 method 共用名字（同址一名） |
| 7 | CEffGrid | method `0x004cb340` | `slot_5_adjthunk` | `UpdateFrame_4c9ed0` | `4cb340: 83 e9 0c` + `jmp 0x4c9ed0`（`CEffGrid::UpdateFrame`） |
| 8 | CEffQuad | slot `0x004d3220` | `sub_4D17D0_adjthunk` | `UpdateFrame_4d17d0` | `4d3220: 83 e9 0c` + `jmp 0x4d17d0`（CEffQuad 更新函数；目标仍是 `sub_4D17D0`） |
| 9 | SceneVisNode | slot `0x00542120` | `CScreenModeNode_adjthunk_2120` | `Attach_542120` | `542120: ff 25 80 a4 56 00  jmp ds:0x56a480` → 导入表 `GBENGINE.DLL!?Attach@gbVisNode@@UAEHPAVgbRenderEffect@@@Z` |

改名说明（#3）：`~Role` 形会被 C8/N18 当作 dtor 族成员，要求族内定义源；定义源 `0x00411bd0` 已叫 `~Role`，同族同签双址会触发 C8 冲突。故用 `DeleteRole_`（语义）+ 站址，机制信息留在本表与条目 source。

## 2. `0x00542120` 一址一归属裁决

**事实**（原始字节直读）：

- 物理体只有一份：`0x00542120: ff 25 80 a4 56 00  jmp DWORD PTR ds:0x56a480`，槽值 `0x56a480` 在导入表解析为 `GBENGINE.DLL!?Attach@gbVisNode@@UAEHPAVgbRenderEffect@@@Z`。
- 两个 vtable 的 slot4 都指向它：
  - `vtable 0x570794[4]`（`SceneVisNode.json` 声明）：写者 `0x52b781: mov [edi],0x570794`、`0x535845: mov [edi],0x570794`；
  - `vtable 0x570a24[4]`（`CScreenModeNode.json` 声明）：写者 `0x53d3bd: mov [esi],0x570a24`、`0x53d40d: mov [esi],0x570a24`（`CScreenModeNode` ctor `0x53d3d0`）。

**裁决**：**没有单一拥有者**。这是 `gbVisNode::Attach` 的共享跳板，两类的 vtable 各占一个附件位；按项目「一个地址一个名字」的规则，两侧统一用目标语义名 `Attach_542120`：

- `CScreenModeNode` slot4 原就是 `Attach_542120`（#243 已定），不动；
- `SceneVisNode` slot4 由 `CScreenModeNode_adjthunk_2120` 改为 `Attach_542120`，并在该 slot 的 `source` 写「共享跳板：0x542120 同时出现在 vtable 0x570794[4] 与 0x570a24[4]；名以目标语义为准，无单一拥有者」。
- 若将来要区分宿主，只能改 vtable 条目的归属，不能给同一物理体起第二个名字（一址两名是被禁止的）。

## 3. 验证

```
$ python3 - <<'PY'
import json,glob
n=0
for f in glob.glob('data/annotations/structs/*.json'):
    d=json.load(open(f))
    n+=sum('adjthunk' in str(m.get('name','')) for m in (d.get('methods') or {}).values())
    n+=sum('adjthunk' in str(s.get('name','')) for t in d.get('vtables',[]) for s in t.get('slots',[]))
print('name/slot adjthunk =',n)
PY
name/slot adjthunk = 0

$ grep -rn 'adjthunk' data/annotations/ | wc -l
125      # 全部在 source/name_note 叙述里（机制说明），name/slot 0

$ python3 pipeline/check_annotations.py
0 new errors + 22 frozen(advisory), 113 warnings — PASS
```

写域：`UICaption/PalScriptWaitObj/Role/CEffect/CEffMeteor/CEffGrid/CEffQuad/SceneVisNode` 八个 JSON + 本 doc；未动 `CScreenModeNode.json`（#243 已正确）、`pipeline/`、baseline，未跑 codegen/match。
