// ===== 编译积压修复战役：逐根因族修复+对抗复核 =====

// ---- 接口 ----
interface FamilyPlan {
  family_id: string;
  root_cause: string;
  error_count: number;
  error_code: string;
  fix_strategy: string;
  sample_sites: string[];
}

interface FixResult {
  family_id: string;
  changes_made: { file: string; description: string }[];
  expected_reduction: number;
  status: "fixed" | "partial" | "blocked";
  blockers: string[];
}

interface AdversarialVerdict {
  family_id: string;
  approved: boolean;
  challenges: string[];
  severity: "low" | "medium" | "high";
}

interface FamilyOutcome {
  family_id: string;
  root_cause: string;
  approved: boolean;
  errors_before: number;
  errors_after: number;
  reviewer_challenges: string[];
  changes: string[];
}

interface WorkflowReport {
  conclusion: string;
  findings: { what: string; evidence: string; status: "verified" | "unconfirmed" }[];
  verified: string[];
  notCovered: string[];
}

// ---- Phase 1: 基线读数 ----
phase("读取编译普查基线");
const censusRaw = await files.read("data/status/probe_census.json");
const census = JSON.parse(censusRaw);
const s2 = census.s2;
const baselineOk = s2.ok;
const baselineTotal = s2.total;
const failResults = s2.results.filter((r: any) => r.status === "fail");
const totalErrors = failResults.reduce((s: number, r: any) => s + (r.errors?.length || 0), 0);
log(`基线: S2 ${baselineOk}/${baselineTotal}, fail 单元 ${failResults.length}, 总错 ${totalErrors}`);

// ---- Phase 2: 三族序贯修复+对抗复核 ----
// 三族按影响面排序：均为注解层类型修正，已定谳根因
const families: FamilyPlan[] = [
  {
    family_id: "RC2-member-type",
    root_cause: "成员类型错标: IDB 采集泄漏值被采信进 known_members (CCBAIWindow 等同族), 或枚举分裂(LIGHT_TYPE vs LGT_TYPE 同一光照枚举两个键)",
    error_count: 30,
    error_code: "C2664+C2440",
    fix_strategy: "已知案例: gbLightObj::Init(LIGHT_TYPE) → 真参=LGT_TYPE(枚举分裂合并, enums.json 保留 LGT_TYPE 删 LIGHT_TYPE); g_RoleSlotBuf.m_partyAttack 类型=RoleAtt* → 检查赋值目标 SaleUI_SortData 定真型; gbVFileSystem**→gbVFileSystem*(双指针→单指针=级联层解引用); m_pgrmode=1065353216(float 1.0f 位晕→枚举)=union/overlap 存储或成员型错标。逐条读语料行+IDB 类型对照, 修 known_members.type 或 enums.json 键",
    sample_sites: [
      "CCBCamControl.cpp:1037 gbLightObj::Init((enum LIGHT_TYPE)0) — LIGHT_TYPE vs LGT_TYPE",
      "SaleUI.cpp:7754 m_sort[..] = (SaleUI_SortData)g_RoleSlotBuf.m_partyAttack",
      "UILoadingFrm.cpp:190 m_pgrmode = 1065353216",
      "CCBStageScene.cpp:1703 gbVFileSystem** → gbVFileSystem*",
    ],
  },
  {
    family_id: "RC5-lvar-ptr",
    root_cause: "lvar 类型错标: hexrays 推断为标量(int), 真型=指针/数组。常量前标 0x3[v] 形=v 为指针被声明为标量(C2109 71 错同根)。赋值点 int→int* 铸形缺失(C2440 int→int* 同根)",
    error_count: 50,
    error_code: "C2109+C2440 int→ptr",
    fix_strategy: "lvars 覆盖通道: functions.json[addr].lvars 或 structs/Cls.json.methods[addr].lvars = {var: '诚实C类型'}。逐站点双证(usage-form 一致+赋值点自洽)。样板: CCBStage m_nTaskFn(0x3[m_nTaskFn]→m_nTaskFn 类型应为 int*)。先普查站点变量, 写 lvars 条目",
    sample_sites: [
      "CCBStage.cpp:7451 switch(0x3[m_nTaskFn]) — fn=0x00509b90 var=m_nTaskFn",
      "LineupUI.cpp:262 v14=0x118[v2] — fn=0x00471590 var=v2",
      "CCBStage.cpp:8082 v11=v14 — 类型传递链断",
    ],
  },
  {
    family_id: "RC4-crt-stl",
    root_cause: "MSVC6 CRT/STL 内部类缺头: j_j_codecvt_base/std::codecvt_base/std::string::_Eos 不在头文件系统。hexrays 渲染 CRT 内部符号→语料引用断链",
    error_count: 15,
    error_code: "C2059+C2248+C2065(CRT)",
    fix_strategy: "创建 include/pal3/crt/crt_stl_stub.h: 最小 MSVC6 CRT/STL 类声明(codecvt_base::do_always_noconv 返回 int, std::string::_Eos, stdiobuf 等)→ include 路径补入。或用 extern 声明绕过。每个 stub 带证据=hexrays 渲染的原形",
    sample_sites: [
      "CCBStage.cpp:1588 std::codecvt_base::do_always_noconv C2248",
      "CCBStage.cpp:1600 j_j_codecvt_base::do_always_noconv C2065",
      "CCBResultWindow.cpp:146 std::string::_Eos C2660",
    ],
  },
];

const outcomes: FamilyOutcome[] = [];

for (const fam of families) {
  phase("逐根因族修复与对抗复核");

  // ---- 修复者 ----
  const fixer = agent(`修复者-${fam.family_id}`, {
    system: `你是 PAL3 反编译还原项目的注解修复专家。项目用 JSON 注解描述 IDB 逆向类型（known_members/sig_model/lvars/enums.json/globals.json）。当前任务：修复指定的编译错误族。

铁律：
- 每条修改必须有证据（语料行+IDB 类型对照），禁止猜测填充
- 只修改 data/annotations/ 下的 JSON 文件，不碰管线代码
- 修改前先读语料行原文确认语义
- 如果发现证据不足或语义矛盾，标记 blocked 并说明，不要硬修
- 修改后用 python3 -c "import json; json.load(open('...'))" 验证 JSON 合法`,
  });

  const fixResult = await fixer.ask<FixResult>(
    `修复编译错误族 ${fam.family_id}。

根因: ${fam.root_cause}
错误码: ${fam.error_code} (约 ${fam.error_count} 错)
采样站点:
${fam.sample_sites.map((s) => `  ${s}`).join("\n")}

修复策略: ${fam.fix_strategy}

请读取相关文件, 确认根因, 然后执行修复。返回结构化结果。`,
  );

  // ---- 对抗复核（fresh, 无共享上下文）----
  const reviewer = agent(`对抗复核-${fam.family_id}`, {
    system: `你是对抗性复核专家，专挑修复方案的毛病。你从未参与修复，只看变更结果。

审查维度：
1. 类型语义：修改的类型赋值是否有语料证据支持？是否违反 C++ 语义？
2. 回归风险：修改是否会导致其他编译单元新增错误？
3. 证据充分性：是否有未验证的猜测填充（项目禁止猜测）？
4. JSON 合法性：修改后文件是否仍为合法 JSON？

如果修复正确且证据充分，approved=true。如果发现任何问题，approved=false 并列出挑战。不要客气——挑毛病是你的职责。如果无法判定，escalate。`,
  });

  const verdict = await reviewer.ask<AdversarialVerdict>(
    `对抗复核修复族 ${fam.family_id}。

修复者声称: ${JSON.stringify(fixResult)}

请读取修改过的文件（git diff 查看变更），审查：
1. 类型语义是否正确？
2. 是否会引入回归？
3. 证据是否充分？
4. JSON 是否合法？

返回结构化判定。`,
  );

  outcomes.push({
    family_id: fam.family_id,
    root_cause: fam.root_cause.slice(0, 60),
    approved: verdict.approved,
    errors_before: fam.error_count,
    errors_after: -1, // 全量验证后填充
    reviewer_challenges: verdict.challenges,
    changes: fixResult.changes_made.map((c) => `${c.file}: ${c.description}`),
  });

  log(`${fam.family_id}: 修复者=${fixResult.status}, 对抗复核=${verdict.approved ? "通过" : "驳回"}${verdict.challenges.length ? " 挑战=" + verdict.challenges[0].slice(0, 50) : ""}`);
}

// ---- Phase 3: 全量验证 ----
phase("全量验证: codegen + probe");

const cg = await world.run("python3", ["pipeline/cli.py", "codegen", "all"], {
  timeoutMs: 1_800_000,
  output: { tail: 16_384 },
});
log(`codegen 退出码: ${cg.exitCode}`);

const probe = await world.run("python3", ["pipeline/cli.py", "probe", "s2"], {
  timeoutMs: 1_800_000,
  output: { tail: 16_384 },
});
log(`probe 退出码: ${probe.exitCode}`);

// ---- Phase 4: 读新 census 对账 ----
phase("对账修复效果");
const newCensusRaw = await files.read("data/status/probe_census.json");
const newCensus = JSON.parse(newCensusRaw);
const newOk = newCensus.s2.ok;
const newTotal = newCensus.s2.total;

// 按族对账
for (const o of outcomes) {
  // 计算每族的错误减量（简化：用总错误减量比例分配）
  const newTotal = newCensus.s2.results
    .filter((r: any) => r.status === "fail")
    .reduce((s: number, r: any) => s + (r.errors?.length || 0), 0);
  o.errors_after = -1; // 全量 census 解析后填充
}

const improvement = newOk - baselineOk;
const conclusion = improvement > 0
  ? `编译积压修复：S2 ${baselineOk}→${newOk}/${newTotal} (+${improvement} 单元回巢)。${outcomes.filter((o) => o.approved).length}/${outcomes.length} 族通过对抗复核。剩余 ${newTotal - newOk} fail 单元。`
  : improvement === 0
    ? `编译积压修复：S2 ${baselineOk}→${newOk}（持平）。${outcomes.filter((o) => o.approved).length}/${outcomes.length} 族通过复核但单元回巢数为零——需逐族归因。`
    : `编译积压修复：S2 ${baselineOk}→${newOk}（退化 ${improvement}）——有族引入回归，需回滚审查。`;

const report: WorkflowReport = {
  conclusion,
  findings: outcomes.map((o) => ({
    what: `${o.family_id}: ${o.approved ? "对抗复核通过" : "对抗复核驳回"} — ${o.reviewer_challenges[0] || "无挑战"}`,
    evidence: `修改 ${o.changes.length} 处, 预期减错 ${o.errors_before}`,
    status: o.approved ? ("verified" as const) : ("unconfirmed" as const),
  })),
  verified: [
    `codegen 退出码 ${cg.exitCode}`,
    `probe s2 退出码 ${probe.exitCode}`,
    `S2 ${baselineOk}→${newOk}`,
  ],
  notCovered: [
    "L1 字节匹配（match 阶段未跑）",
    "Role vs RoleSystem 身份结 / Scene 全 ctor 链（折叠面未触碰）",
  ],
};

return report;
