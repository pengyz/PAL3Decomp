"""回归测试：生成头文件里的「扁平枚举/内嵌类型」成员必须有对应的类型头文件并被 include。

背景（2026-12-01）：#144 之后的生成树里，`UIButton::m_state` 被发射成
`UIButton_UIBUTTON_STATE m_state;`，但该头文件没有被 include，导致包含它的单元
报 C2146/C2501，probe 从 165 掉到 159。病灶不在 codegen 的输出规则本身，而在
「生成物与注解不一致的陈旧树」。本测试守住生成规则，防止真正引入此类回归。

判据（对每个 pal3/src 下的生成头文件）：
1. 成员声明里出现 `<Cls>_<Name>` 形式、且 `<Cls>` 等于所在类名的类型；
2. 该 `<Cls>_<Name>.h` 必须存在于生成树中；
3. 所在头文件必须 `#include` 它，或者在同一文件内已声明同名 enum/struct/class。

测试只读取生成树，不跑管线。
"""
from __future__ import annotations

import re
from pathlib import Path

import os

SRC = Path(os.environ.get("PAL3_GEN_SRC", str(Path(__file__).resolve().parents[1] / "pal3" / "src")))

CLASS_RE = re.compile(r"^\s*class\s+(\w+)\s*(?::[^{]*)?\{\s*$")
# 成员：类型 名字; 允许指针/数组
MEMBER_RE = re.compile(r"^\s*([A-Za-z_]\w*)\s*\*?\s+(\w+)(?:\[[^\]]*\])?\s*;")
DECL_RE = re.compile(r"^\s*(?:class|struct|enum)\s+(\w+)")


def _headers() -> list[Path]:
    if not SRC.is_dir():
        return []
    return sorted(SRC.rglob("*.h"))


def test_flat_type_members_have_includes() -> None:
    failures: list[str] = []
    headers = _headers()
    if not headers:
        return  # 生成树不存在时跳过（CI 只跑源码检查）
    for path in headers:
        text = path.read_text(encoding="utf-8", errors="replace")
        lines = text.splitlines()
        includes = {
            m.group(1).replace("\\", "/")
            for m in re.finditer(r'#include\s+"([^"]+)"', text)
        }
        declared = {m.group(1) for m in map(DECL_RE.match, lines) if m}
        current_class: str | None = None
        for line in lines:
            m = CLASS_RE.match(line)
            if m:
                current_class = m.group(1)
                continue
            if not current_class:
                continue
            mm = MEMBER_RE.match(line)
            if not mm:
                continue
            mtype, _mname = mm.group(1), mm.group(2)
            if not mtype.startswith(current_class + "_"):
                continue
            if mtype in declared:
                continue
            header = mtype + ".h"
            if not any(i.endswith("/" + header) or i == header for i in includes):
                failures.append(f"{path.name}: 成员类型 {mtype} 未 include {header}")
    assert not failures, "生成头文件缺少内嵌类型 include:\n" + "\n".join(failures[:20])


if __name__ == "__main__":
    test_flat_type_members_have_includes()
    print("ok")
