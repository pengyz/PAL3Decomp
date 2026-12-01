# Semantic-gap waves 台账（20261125 起）

> 注：本文件在 R3 Task5 落账时于本机初始化——R1/R2 节原文不在这份 checkout 里，仅按 R3 指令追加 R3 节；R1/R2 战果可查 git log（ed73fd85e / cf70c0b48）与 .superpowers/sdd 台账。

## R3（2026-11-26）：RoleStatePanel 40 员落位——洞 156433B→556B（-99.64%）+ 基类链双类裁决

### 战果
- RoleStatePanel 16→55 员：40 新员落位 + 1 退役（m_RoleStatics UIStatic[5]@0x210 三面证伪：回调主、真名 dtor、同址取代三面互斥 → 退役；81 站 N13a 冻结随重渲清零，Task5 已摘基线条目，check 0 new PASS/37 frozen）。152B×15 子对象全数落位（计划×11 数差以探针为准）。
- 五笔 ??_L 落位：UIParticle[128]×2（三角定位）、s_RoleState[5]（直证）、UIFrameContainer[4]+[5]（verdict=both）。
- 23 子对象构造对落位（152B/344B byte 形未名合规）；9 洞独立双通道验证零证据 → 诚实留洞（556B）。
- census：全库 201 类 / 1142 洞 / 1246KB（1275908B）；RoleStatePanel 洞 156433B→556B。
- probe 拦截归因：RoleStatePanel.cpp L777 +1 C2440 = hexrays 局部类型化伪影（esi dword 局部 × m_bRtVisible uchar[8] 真形，ASM 全字节粒度实证无误）；lvar 引脚修复提案呈报待批（先例 BuildCollisionMesh pVal:_WORD）。
- loop 全链：apply/export rc=0，probe 回归中止 match（预案3）；codegen 恒红串本轮被新回归前置退出未执行到（回归修复后 loop 需复核 placeholder_in_str_pos 555→557 棘轮）。

### 基类链新律（本轮定谳）
1. **named ctor 误名律**：IDB 名与真类不必对应——0x43DCD0（72B/8 指令/表 0x56AD20）顶着 UIListBox 名，实为 72B UIListBox 类 ctor；0x43DFC0（1208B/表 0x56AD40/写面 0x4B8）才是另类真 ctor，PDB UIListBox=0x508 形态逐位吻合它。双证伪：MI 双表形 + push 0x4B8=new。同 R2 双回调主人分裂先例，遇 named ctor 须以 vtable 表址+new 调用面裁决，不以 IDB 名裁决。
2. **双类并存律（态B）**：同一"类名空间"可两类并存——72B 类保留 UIListBox 名（RoleStatePanel 直接基=UIListBox@0，bases 注解同步），1208B 另类需新名；裁决时不强行二选一回绑。
3. **名义重锚债务#2**：0x43DFC0 真类挂账——建 cls_43dfc0.json + 迁 ~34 方法（现 34 调用者），与债务#1（R2 先例）同构。
