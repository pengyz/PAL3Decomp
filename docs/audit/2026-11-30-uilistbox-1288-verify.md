# UIListBox 72 → 1288 逐类二进制核实（零落地）

- 任务：#117（`tsk_01M8KB28X2YGX81CNM2T8A`）
- 产物：`data/status/uilistbox_1288_verify_20261130.json`（本文件同批）
- 边界：只读核实；`data/annotations/`、`pal3/src`、`original/` 零改动；未跑 apply/export/codegen/probe/match
- 数据时点：2026-11-29 17:52，注解树在 17:48:18 发生过并发改写（见 §1 注）
- 版本：按复核 seq2 降级（删除 Role 方法证据与 `this[1]` 推导；外层间距改述）

## 0. 结论

**判据不足 · 暂不改。**

- 本卡没有拿到 `UIListBox` 自身的 sizeof、`operator new` 或内联数组 stride 证据，1288 既不能证实也不能否证。
- PDB（PAL3A）`UIListBox size=1288` 与 PAL3 ctor `0x43dfc0` 把字段初始化到 `0x4a4` **并不矛盾**（成员尾部之后可能还有尾部扩展/数组）。
- 能确认的只有两件事：①`0x43dcd0`（vtable `0x56ad20`，末字段 0x44 → size 0x48=72）与 `0x43dfc0`（vtable `0x56ad40`）是**两个类**；②PAL3 代码中未观测到 0x508 步长的构造循环（这一点本身是事实，但不能反推 1288 为假）。
- 因此不落 72→1288；需要补到「UIListBox 自身的 stride 或分配尺寸」再恢复强结论。

## 1. 现树内联类清单（6 类 12 个成员）

现树（17:48:18 改写后）`type` 以 `UIListBox` 开头的内联成员：

| 类 | 成员 | 起始 | 类型 | 类 size | 下一成员/间距 | 0x508 闭合 | PAL3 字面量引用 |
|---|---|---|---|---|---|---|---|
| MagicUI | ml_SpeList / ml_FengList / ml_LeiList / ml_ShuiList / ml_HuoList / ml_TuList / ml_SuangList | 0x3374c/0x33c54/0x3415c/0x34664/0x34b6c/0x35074/0x3557c | UIListBox | 267540 | 互相 0x508 | 是 | 0 |
| MainEquipUI | ml_Equiplist | 0x316b0 | UIListBox | 209008 | 0x31bb8 / 0x508 | 是 | 0 |
| PropUI | ml_ListProp | 0x6484 | UIListBox | 29072 | 0x697c / **0x4F8** | 否 | 0 |
| SaleUI | m_ListBoxes | 0x18384 | UIListBox[17] | 105912 | 0x1884c / **0x4C8** | 否 | 42（数组基址/偏移量，不是步长） |
| UIRoleSelect | m_list | 0x58 | UIListBox | 1488 | 0x510 / **0x4B8** | 否 | 29（同上） |
| UIRoleSelectDialog | m_list | 0x318 | UIListBox | 2292 | 0x820 / 0x508 | 是 | 33（同上） |

注：开工时（17:44）MagicUI 为 size267300/首圈 0x3366c、PropUI 成员在 0x6474；17:48:18 被并发改写为本表值。本表按现树重取，JSON `meta.tree_snapshot_note` 同样记录。

指针成员（`CCBItemWindow`/`CCBMagicWindow`/`CCBParabolaWindow`/`CCBSkillWindow` 的 `UIListBox *`）不涉及 size 传递，不计入。

## 2. 0x508 步长核查：未观测到；但外层间距不能证明 size

用 capstone 5 全 `.text`（raw `0x1000`–`0x1685d0`）扫 disp32：

- `0x3366c`/`0x33b74`/`0x3407c`/`0x316b0`/`0x6484` 命中 **0 次**（注解偏移在 PAL3 代码里没有字面量引用）。
- `0x508` 只作为**别的类的字段偏移**出现（例 `data/status/_disasm_cache.txt:204448` `4a1ef0 lea ecx,[esi+0x508]`），没有任何「`lea ecx,[esi+base]` 后连续 `call 0x43dfc0`、base 每次 +0x508」的循环。

**但这不能反过来证明 1288 错**。重复构造 `0x43dfc0` 的间距是**外层类里相邻子对象的间距**，不是 `UIListBox` 自身的 stride：

| ctor 站点 | 连续 call | 构造起点 | 外层间距 | cache 行 | 说明 |
|---|---|---|---|---|---|
| `0x486b??` | `0x486b84` / `0x486b94` / `0x486ba4` | `0x3a8c4` → `0x3ad7c` → `0x3b234` | 0x4B8 | `data/status/_disasm_cache.txt:171205/171208/171211` | 外层类在三个偏移上调同一 ctor |
| `0x498a??` | `0x498b24` / `0x498b34` | `0x2db10` → `0x2dfc8` | 0x4B8 | `data/status/_disasm_cache.txt:192869/192872` | 同上 |
| `0x470c??` | `0x470caa` / `0x470cba` | `0x1bcb4` → `0x1c170` | 0x4BC | `data/status/_disasm_cache.txt:144592/144595` | 同一 ctor 却与上一处步长不同 ⇒ 同一静态类型不可能有两种 stride，只能是外层上下文间距 |
| SaleUI ctor `0x45a7b0` | `0x45ab3f` → `0x45ab44 lea edi,[esi+0x1884c]` → `call 0x43a770` | `0x18384` | 0x4C8 | `data/status/_disasm_cache.txt:120685/120686` | 下一对象由**另一个 ctor** 建造，0x4C8 不是 UIListBox stride |

`0x508` 的一个可疑「算式来源」也已排除：`0x43e00e lea ecx,[esi+0x50]` → `0x43e015 call 0x4410f0`（`UIMap::Init`）说明 `m_wndcolor` 就在本对象 `+0x50`（`_disasm_cache.txt:82733/82735`）；decomp 里的 `this[1].m_wndcolor` 是 Hex-Rays 对不完整类型的下标写法，不能用来推 `size+0x50`。

**结论**：0x508 步长在 PAL3 未观测到，但 0x4B8/0x4BC/0x4C8 只是外层间距，本卡**不据此下「1288 为假」的强结论**。

## 3. 72B 旧值来源

- `asm/pal3/decomp/UIListBox_UIListBoxvoid_0043dcd0.json` + 反汇编：ctor `0x43dcd0` 仅 8 条指令 —— `call 0x445aa0`（UIWnd ctor）、`mov [esi],0x56ad20`、`mov [esi+0x44],0`、`ret`；末字段 0x44，size=`0x48`=72。
- `0x43dcd0`（vtable `0x56ad20`）与 `0x43dfc0`（vtable `0x56ad40`）是**两个类**：两套 vtable、两个独立 ctor。
- 72 是这个 72B 小类自己的 size；若 `UIListBox` 名字应绑到 `0x43dfc0` 那类，那是**类身份问题**，不等于「72 算漏了尾部」。本卡不裁决身份，只记录两条事实。
- 否证「0x4a4 写点属于别的子对象」：`0x43e0cb mov [esi+0x4a4],edi` 及之后 `0x43e0d1` 等仍以同一 `esi` 为 this（ctor 尾 `mov [esi],0x56ad40`、`mov eax,esi`），写点属 `0x43dfc0` 自身。

## 4. 若按 72→1288 落地的影响面预判（未实测）

- 19 个派生类会整体变大：SaleUI、EquipUI、LineupUI、CCBStage、SkillUI、CCBUICtrl、MainPropUI、StateUI、UIScenePanel、MainEquipUI、UICoverFrm、RoleStatePanel、CScreenMode、CCBUIPanel、CCBRoleState、CCBUI、UITitle_ArcSave、UITitle_YXXX、SwordUI。
- 6 个内联类的后续成员会整体后移：UIRoleSelect 的下一成员距 0x4B8，改 1288 会推后 +0x50（80B）；PropUI 距 0x4F8，推后 +0x40（64B）；SaleUI 声明 `[17]` 但二进制只构造 1 个，需先改声明，否则越界更严重。
- C10 预判：`docs/knowledge/struct_hole_fill_campaign_20261126.md:143` 记录「UIListBox 换成 1208 会触发 check 的 C10 布局冲突 280 项」；1288 未实测（本卡零管线，不冒充实测数）。
- 三个「间距闭合 0x508」的类（MagicUI/MainEquipUI/UIRoleSelectDialog）说明注解是**按 1288 布局排的**，但它们的构造点与 PAL3 二进制对不上（见 §5），这些偏移本身需要先重核。

## 5. 判据不足 · 暂不改清单（逐类）

| 类 | 不落地理由 |
|---|---|
| MagicUI | PAL3 无 0x3374c/0x3366c 字面量；同 ctor 候选 `0x486b??` 建的 8 连排是外层对象间距，不能证明数组元素 size |
| MainEquipUI | 0x316b0 无代码引用；ctor `0x479503` 实际建在 0x28d40，注解该处无成员 |
| PropUI | 0x6484 无代码引用；ctor `0x46d32b` 实际建在 0x6104；注解间距 0x4F8 也闭合不了 0x508 |
| SaleUI | ctor `0x45a7b0` 只在 0x18384 建 1 个；0x4C8 后接另一 ctor，不能当 stride；`UIListBox[17]` 与二进制不符 |
| UIRoleSelect | 注解间距 0x4B8 是外层间距，不能当 size |
| UIRoleSelectDialog | 注解间距 0x508 闭合，但未找到该实例的 ctor 指令；单靠偏移闭合不足以定 size |

共同判据：①PAL3 无注解偏移字面量引用；②注解偏移与 PAL3 ctor 实际构造点不一致；③没有 `UIListBox` 自身 sizeof/分配/数组 stride 证据。**这些只够「暂不改」，不够「1288 为假」。**

## 6. 复现命令

```bash
# 1) 现树内联清单 + 逐类相邻间距
python3 - <<'EOF'
import json,glob,os
for f in glob.glob('data/annotations/structs/*.json'):
    d=json.load(open(f));cls=os.path.basename(f)[:-5]
    for k,v in (d.get('known_members') or {}).items():
        t=v.get('type') if isinstance(v,dict) else None
        if isinstance(t,str) and (t=='UIListBox' or t.startswith('UIListBox[')):
            print(cls,k,v.get('name'),t,d.get('binary_size'))
EOF

# 2) ctor 0x43dfc0 自身字段与 m_wndcolor 位置
sed -n '82733,82736p;82768,82772p' data/status/_disasm_cache.txt
# 期望：43e00e lea ecx,[esi+0x50]; 43e015 call 0x4410f0; 43e0cb mov [esi+0x4a4],edi

# 3) 外层对象间距（不是 stride）
sed -n '171205,171212p;192869,192873p;144592,144596p;120685,120688p' data/status/_disasm_cache.txt

# 4) 72B 类 ctor
grep -n '43dcd0:\|56ad20' data/status/_disasm_cache.txt | head

# 5) 0x41650a 归属（本卡已删除该证据）
grep -n '"0x00416500"' asm/pal3/function_identity.json
```

## 7. 边界与覆盖

- 只读：未改 `data/annotations/`、`pal3/src`、`original/`；未跑 apply/export/codegen/probe/match。
- 覆盖：现树 6 类 12 个内联成员 + 4 个指针类（不计）；PDB 侧只取 PAL3A 参考值，不作证据。
- 未覆盖：未找到 `UIListBox` 自身 sizeof/`operator new`/数组 stride 的机器码证据；未裁决「72B 小类 vs `0x43dfc0` 真 list 类」的身份；未构造 1208/1212/1224 的裁决试验。
- 现场漂移：MagicUI/PropUI 注解在开工后被并发改写，本卡按 17:52 现树出数，并在 JSON 记录时间点。

## 8. checklist 回执

| # | 要求 | 结果 |
|---|---|---|
| 1 | 核实表覆盖全部需改类（类/当前size/目标size/内联成员偏移/一条 0x508 步长指令或相邻闭合） | 被覆盖类 6 个（脚本输出见 §1/§6）；1288 未获证实 |
| 2 | 0x508 步长证据来自机器码（0x43dfc0 ctor + 0x4a4 写点 + ≥3 处跨类内联点） | 0x43dfc0/0x4a4 成立；**0x508 步长未观测到**，0x4B8/0x4BC/0x4C8 已改述为外层间距；0x41650a 属 Role 方法，已删除 |
| 3 | 72B 来源并否证 0x4a4 属别的子对象 | 72=72B 小类自身 size；0x4a4 属 0x43dfc0 自身（§3） |
| 4 | 与 UIStatic/MUIDialog/UISceneMap 零重叠 | 本卡只碰 UIListBox 内联 6 类，零注解改动 |
| 5 | 零落地（git status 仅本卡两文件、未跑管线） | 见 thread 提交时贴的 git status；未跑任何管线 |
