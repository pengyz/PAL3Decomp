# 死类 C 类 16 条处置建议 + `0x56ADF0` 未命名类建模三方案

- 日期：2026-12-09；范围：`docs/audit/2026-12-06-dead-classes-audit.md` C 表 16 条 + `0x0056ADF0` 7 槽表。
- 写域：本文件；只读分析，未改注解/pipeline/tests。
- 零引用重算：`pal3/src/**/*.[ch]` 全文按类名 grep；`member_acc` = 同时出现 `类名::`/`类名->`/`类名.` 的行数（文本下界，不等于字段从未读写）。

## 1. C 类 16 条：现状与处置

**扫描时点：2026-12-09 07:58:33 +08:00** `pal3/src` 正在被并发 codegen 重写，出现行数会随树变化（同日 07:50 与 07:57 已有 3 类从 1–3 行变 0 行）；本表只代表该时点，下一卡引用前应重扫。

| 类 | size | 成员数 | 定义位置 | `pal3/src` 出现行 | `X::/X->/X.` 行 | 处置 |
|---|---:|---:|---|---:|---:|---|
| `CPKFile` | 48 | 12 | include/gbengine/gbVFileSystem.h:95 | 0 | 0 | **keep** |
| `gbActorDef` | 92 | 2 | include/gbengine/gbActor.h:67 | 3 | 0 | **keep** |
| `gbAudioMgrDesc` | 268 | 4 | include/pal3_structs.h:572 | 0 | 0 | **keep** |
| `gbClearParam` | 16 | 4 | include/gbengine/gbGfxManager.h:18 | 1 | 0 | **keep** |
| `gbDropDesc` | 36 | 9 | include/gbengine/gbParticle.h:276 | 2 | 0 | **keep** |
| `gbGeomQuad` | 68 | 6 | include/gbengine/gbMesh.h:394 | 118 | 0 | **keep** |
| `gbGfxDriverInfo` | 184 | 15 | include/pal3_structs.h:343 | 3 | 0 | **keep** |
| `gbNBTreeNode` | 28 | 2 | include/gbengine/gbChain.h:99 | 1 | 0 | **keep** |
| `gbNodeMsgObj` | 16 | 3 | include/gbengine/gbVisNode.h:14 | 9 | 0 | **keep** |
| `gbParticleGroup` | 144 | 9 | include/gbengine/gbParticle.h:184 | 6 | 0 | **keep** |
| `gbPixelFormat` | 44 | 11 | include/pal3_structs.h:370 | 4 | 0 | **keep** |
| `gbRenderInfoObj` | 112 | 11 | include/gbengine/gbSceneGraph.h:61 | 0 | 0 | **keep** |
| `gbUIQuad` | 40 | 10 | include/gbengine/gbMesh.h:384 | 18 | 0 | **keep** |
| `gbVolumeModifier` | 4 | 1 | include/gbengine/gbengine_api.h:1281 | 3 | 0 | **keep** |
| `scGlobalUserVar` | 24 | 1 | pal3/src/Misc/scGlobalUserVar.h:7 | 6 | 0 | **keep** |
| `tagPOINT` | 8 | 2 | 外部 Windows SDK（windows.h，`typedef struct tagPOINT`） | 53 | 0 | **keep** |

**零引用判据**：16/16 的 `X::/X->/X.` 文本访问为 0；但这是**文本下界**，不等于类未被使用，更不等于字段未读写（经变量/指针/基类视图访问不会计入）。

**keep 的核心证据（已按仓库数据修正）**：
- 16/16 有类型定义：15 条在 `include/`（见上表 file:line），`scGlobalUserVar` 在 `pal3/src/Misc/scGlobalUserVar.h:7`，`tagPOINT` 由外部 Windows SDK 定义。
- 这些注解的价值是**布局/偏移/大小**，不是“让类存在”；删掉注解不等于删掉 include 里的类型定义，所以不能断言“删除必然 C2065/C2504”。正确口径是：**保守保留；若要删除，必须逐类实测编译并证明布局标注无消费者**。
- 表中当前 0 行的 3 类（`CPKFile`/`gbAudioMgrDesc`/`gbRenderInfoObj`）只是该时点由变量名/指针使用，不代表类消失；它们仍被 include 定义与注解引用。

**delete_candidate：空名单（0 条）。** C 表没有任何类同时满足 `generated_lines=0` 且 `ann_refs=0`；即使当前 3 类 0 行，它们仍有 include 定义/注解消费者，不能按“0 行”删。
**merge_candidate：0 条强制合并。** `tagPOINT` 与 Win32 `POINT` 同布局（2×long=8B），但生成树 53 行按 `tagPOINT` 使用；改 typedef 会牵动 Win32 头顺序，收益仅别名归并，暂列“可选别名清理”。
## 2. 为什么 16 条都判 keep（按类组）

- **CPKFile（48B/12 成员）**：CPK 读取入口类型；该时点 `pal3/src` 0 行，是因为通过 `CPKFile*` 变量和内部方法调用，不是无使用。
- **gbActorDef / gbDropDesc / gbParticleGroup / gbVolumeModifier**：GBENGINE 描述/参数结构，分别 92/36/144/4B；被引擎函数签名接收，0 文本访问是结构体作为参数传递的典型形态。
- **gbAudioMgrDesc / gbClearParam / gbGfxDriverInfo / gbRenderInfoObj / gbPixelFormat / gbUIQuad / gbGeomQuad / gbNBTreeNode / gbNodeMsgObj**：均为 GBENGINE 驱动/节点/渲染描述；`gbGeomQuad` 118 行、`gbUIQuad` 18 行出现（该时点），删除会破坏包含链。
- **scGlobalUserVar（24B/1 成员，base scVARIANT）**：脚本全局变量槽，注解被脚本系统引用；0 成员访问是因为通过 `scVARIANT` 基类视图读写。
- **tagPOINT（8B/2 成员）**：Win32 POINT 的 tag 名；该时点生成树 53 行使用，保留；合并另议。

**结论**：C 类 16 条全部 keep；delete 0、merge 0。若后续要做字段级死字段清理，应另开“字段级数据流”卡，不能以类名文本 0 访问为删除依据。

## 3. `0x0056ADF0`：四类证据复核

| 证据类 | 结果 | 原文/路径 |
|---|---|---|
| IDB UDT | 无 UDT 认领该表；156B 类只有 `UIStaticCB`/`UIStaticFlip`，两者 `vtables` 为空 | `asm/pal3/ida_structs.json`；`docs/audit/2026-12-02-unnamed-vtable-56adf0.md` §0/§4 |
| PDB | 无 `UIFrameContainer`；`UIStaticCB`/`UIStaticFlip` 为 PAL3A 164B（字段@160），与 PAL3 156B（@152）差 4B；PDB 无 vtable 符号 | `data/pdb/pdb_export.json`；同上 §0 |
| RTTI | 全文件仅 2 处 `0x56ADF0`，都是 ctor/dtor 写表（`0x442d0a`/`0x442d42`）；表前 `0x56ADEC`=12.0f 是上一表尾，无 COL/类型串 | PE 直读 + 同上 §2 |
| 7 槽 | `0x56ADF0` 起 7 个代码指针后接 12.0f：`442d50,442890,442ad0,442420,445b90,442d20,445d10` | 同上 §1；`data/status/_disasm_cache.txt` |

补充硬证据：ctor `0x442D00` 先 `call 0x4422E0`（UIFrameContainer ctor），再 `mov [esi],0x56ADF0`，对象 `operator new(0x9C)`=156B；dtor `0x442D40` 写回本表并 `jmp 0x442390`（UIFrameContainer 完整析构）。7 槽中 5 槽与基表 `0x56ADD0` 逐值相同，仅槽0 ShowClipped 与槽5 dtor 不同。

## 4. 三方案与推荐

| 方案 | 做法 | 优点 | 风险/代价 | 结论 |
|---|---|---|---|---|
| A 匿名派生类（不登记类名） | 保持现状：不新建 `structs/*.json`；codegen 继续按 UIFrameContainer 派生匿名对象处理；槽名只引用基类 5 槽，槽0/5 记为派生覆盖注释 | 零新符号、零 bases 改动，字节匹配风险最低；与现有 PDB/IDB 证据一致 | 7 槽仍无独立类名，N22/vtable 统计会把它记为未命名表 | **推荐** |
| B 挂 `UIStaticCB` | 新建/补 `UIStaticCB.vtables` 指向 `0x56ADF0`，bases=`UIStatic`，size156，m_showct@0x98 | 复用 IDB 156B 与 `m_showct` 语义 | Render 槽是 `UIFrameContainer::Render`（0x442890），与 `UIStatic` 家族冲突；会迫使改 slot1/2/4，破坏派生链 | 不推荐 |
| C 新建描述性类 `UIFrameContainer_ShowClipCounter` | 新建 annotation 类，bases=`UIFrameContainer`，size156，7 槽全命名；name_note 写“结构化推导名，无 PDB/RTTI” | 槽/表有唯一归属，后续统计干净 | 名称非 PDB/RTTI 证据，可能被命名审计判“推导名”；新增类会影响生成头/统计口径 | 备选，需 owner 批准 |

**推荐 A**：本表缺的是“类名”而不是“表结构”；在无名证据下强行登记 B/C 都会污染 bases 或引入推导名。保留匿名派生、把 5 个继承槽按 `UIFrameContainer` 命名、槽0/5 标注 override，是当前唯一不增加字节匹配风险的做法。

## 5. 对派生链与 slot 命名的影响

- 方案 A：`UIStaticCB`/`UIStaticFlip` 的 bases 保持现状（UIStatic），不改；`0x56ADF0` 不进入任何类 `vtables`；slot0 `ShowClipped`、slot5 `~<anonymous>` 只作为“UIFrameContainer 派生覆盖”注释，不参与类方法发射。
- 方案 B：必须把 `UIStaticCB` bases 从 UIStatic 改为 UIFrameContainer 才能解释 slot1 Render；这会使 `m_showct` 与 UIStatic 家族的其他方法脱节，属于“为了消未命名表而改继承链”，禁止。
- 方案 C：新增类不改变现有派生链，但会成为第 887 个注解类；所有按 886 类统计的人口/覆盖率都要改口径，且名称需在 name_note 声明推导来源。

## 6. 复现命令

```bash
cd /home/peng/workspace/PAL3Decomp
# 16 类 size/成员数
python3 - <<'EOF'
import json
for n in ['CPKFile','gbActorDef','gbAudioMgrDesc','gbClearParam','gbDropDesc','gbGeomQuad','gbGfxDriverInfo','gbNBTreeNode','gbNodeMsgObj','gbParticleGroup','gbPixelFormat','gbRenderInfoObj','gbUIQuad','gbVolumeModifier','scGlobalUserVar','tagPOINT']:
 d=json.load(open(f'data/annotations/structs/{n}.json')); print(n,d['binary_size'],len(d.get('known_members',{})))
EOF
# 7 槽直读
python3 - <<'EOF'
import struct
b=open('original/PAL3.exe','rb').read()
print([hex(x) for x in struct.unpack_from('<8I',b,0x56adf0-0x400000)])
EOF
```
