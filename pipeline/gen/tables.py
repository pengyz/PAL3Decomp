import re
"""共享逻辑表 · 阶段 3（合成物/名字形态判据）。

## 引用表单一真源（2026-12-06 · #500）

`_GB_REF_PARAM_FUNCS` 的历史硬编码表（34 键）**已删除**：运行期唯一真源是
`pipeline/gen/ref_params.py::_build_ref_tables()` 从 `data/gbengine_registry.jsonl`
按 demangle 的 AAU/ABU 引用拼写派生的表（golden-lock 见
`data/status/gen_ref_funcs_golden_20261125.json`）。stage3/stage5 不再从本模块
导入该符号——双副本分叉消除（分叉键与处置见
`docs/audit/2026-12-06-gb-ref-param-funcs.md`）。
"""
# [T4 2026-10-28·spec #5] 合成物判定（dtor 报告 A-E 字节形+名形）：编译器再生件禁手写。
# 名形判据：*_adjthunk（sub this+forward）/ _scalar_dtor_* / ~X_addr / compiler_init_*
_SYNTH_PAT = re.compile(r'(_adjthunk|_scalar_dtor_|_sdtor_|^~\w+_[0-9a-fA-F]{4,}$|^compiler_init_)')


def is_synthesized_member(name):
    """True=编译器合成物（源写 ~X()+delete/静态对象即再生，禁手写——防 LNK2005）。"""
    return bool(_SYNTH_PAT.search(name or ''))
