"""gbVisNode +0x44: header and annotation must agree on pCullObj / gbOctreeNode*.

Evidence: data/pdb/pdb_export.json (PAL3A PDB reference) and
asm/pal3/ida_structs.json both place `pCullObj: gbOctreeNode *` at offset 68 (0x44).
The hand-written engine header previously carried `int field_44` instead, which made
generated code that reaches this member through an inherited access fail with C2039
(e.g. pal3/src/Misc/ScreenEffectRingNode.cpp ScreenEffectRingNode::Destroy @0x4bf1d0).

Layout is checked by the compiler (offsetof/sizeof static asserts), not by string match.
"""
import json
import os
import re
import subprocess
import sys
import tempfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HEADER = os.path.join(REPO, "include", "gbengine", "gbVisNode.h")
STRUCT = os.path.join(REPO, "data", "annotations", "structs", "gbVisNode.json")
CL = os.path.join(REPO, "tools", "compilers", "msvc6.0", "Bin", "CL.EXE")


def _win(path: str) -> str:
    return "Z:" + path.replace("/", "\\")


def _annotation_member(off: str):
    with open(STRUCT, encoding="utf-8") as fh:
        data = json.load(fh)
    return data["known_members"][off]


def test_annotation_declares_pcullobj_pointer():
    member = _annotation_member("0x44")
    assert member["name"] == "pCullObj"
    assert member["type"].replace(" ", "") == "gbOctreeNode*"


def test_header_declares_same_member_type():
    with open(HEADER, encoding="utf-8") as fh:
        text = fh.read()
    assert "class gbOctreeNode;" in text, "forward declaration missing"
    match = re.search(r"^\s*(?:class\s+)?(\w+)\s*\*\s*pCullObj\s*;", text, re.M)
    assert match, "header does not declare pCullObj pointer at +0x44"
    assert match.group(1) == "gbOctreeNode"
    assert "int field_44;" not in text, "legacy placeholder still present"


def test_compiler_layout_matches_binary():
    src = """
#include <stddef.h>
#include "gbengine/gbVisNode.h"
typedef char assert_size[(sizeof(gbVisNode) == 0x58) ? 1 : -1];
typedef char assert_cull_obj[(offsetof(gbVisNode, pCullObj) == 0x44) ? 1 : -1];
typedef char assert_cull_prev[(offsetof(gbVisNode, pCullPrev) == 0x48) ? 1 : -1];
typedef char assert_cull_next[(offsetof(gbVisNode, pCullNext) == 0x4c) ? 1 : -1];
int main(void) { return 0; }
"""
    with tempfile.TemporaryDirectory() as tmp:
        cpp = os.path.join(tmp, "layout.cpp")
        with open(cpp, "w", encoding="utf-8") as fh:
            fh.write(src)
        cmd = [
            "wine", _win(CL), "/nologo", "/TP", "/c", "/W3", "/O2", "/MT",
            "/Fo" + _win(os.path.join(tmp, "layout.obj")), _win(cpp),
            "/I" + _win(os.path.join(REPO, "include")),
            "/I" + _win(os.path.join(REPO, "pal3", "src")),
            "/I" + _win(os.path.join(REPO, "tools", "compilers", "msvc6.0", "Include")),
            "/I" + _win(os.path.join(REPO, "tools", "vc6", "Include")),
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True)
        assert proc.returncode == 0, proc.stdout + proc.stderr


if __name__ == "__main__":
    sys.exit(0)
