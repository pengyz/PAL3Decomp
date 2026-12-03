# 尺寸后缀型伪语义名全库扫描 + lint 判据草案（#367，只读）
日期：2026-12-03　范围：`data/annotations/structs/*.json` 全量 886 个类定义文件
## §0 结论
- 全库 **0 个真伪类**（尺寸后缀冒充类名）；命中「类名以 ≥2 位数字结尾」只有 **2 条 SDK 类型**：`D3DXFLOAT16`、`IMAGE_OPTIONAL_HEADER32`——均属误报白名单。
- 历史上唯一真伪类是 `CCBTaskSlot208`（字节宽度当类名、成员拼自多个无关类），已按 #363 删除注解文件，**当前盘上不存在**（`ls data/annotations/structs/CCBTaskSlot208.json` → No such file）；#363 审计见 `docs/audit/2026-12-03-size-suffix-names.md`。
- 因此「建议删除清单」为空；lint 规则草案按「ERROR/WARN/白名单」三层给出，预期当前告警 = 0 ERROR + 2 WARN（白名单行）。
## §1 扫描命令（可复跑）
```bash
python3 - <<'PY'
import json,glob,re,os
pat=re.compile(r"(\d{2,})$")
for f in glob.glob("data/annotations/structs/*.json"):
    d=json.load(open(f)); n=d.get("name") or os.path.basename(f)[:-5]
    if pat.search(n):
        print(os.path.basename(f), n, d.get("binary_size"),
              len(d.get("known_data_members") or d.get("data_members") or {}),
              len(d.get("methods") or {}))
PY
```
输出 2 行：`D3DXFLOAT16.json`（2B，0 成员/0 方法）、`IMAGE_OPTIONAL_HEADER32.json`（248B，0/0）。
## §2 命中条目与「对象证据」三判据
| 类 | 文件 | size | 分配点 | ctor | identity | methods | 结论 |
|---|---|---|---|---|---|---|---|
| `D3DXFLOAT16` | `data/annotations/structs/D3DXFLOAT16.json` | 2 | 无独立分配点（SDK 头内联类型） | 无 | 无 | 0 | 白名单（DirectX SDK） |
| `IMAGE_OPTIONAL_HEADER32` | `data/annotations/structs/IMAGE_OPTIONAL_HEADER32.json` | 248 | 无独立分配点（PE 头结构，非游戏对象） | 无 | 无 | 0 | 白名单（Windows SDK） |

判据说明：①分配点=`operator new`/构造函数调用点；②ctor=二进制 ctor 入口；③identity=函数归属表（`function_identity`）引用；④methods=注解 methods 条目数。两条 SDK 条目四项全空，只有 size/成员布局被引用，不构成伪类。
## §3 伪类清单
**空**。判据（同时满足才算伪类）：
1. 名字以尺寸数字结尾（如 `Xxx208`），且同名语义另有真类型/真成员；
2. 至少一条真实证据：同偏移被另一类解释（跨类位面复用）、或该「类」只作为步长/常量出现、无独立分配点与 ctor；
3. 删除后 `check_annotations` 不新增错误。
本次扫描两条均只有 SDK 类型身份，无一命中以上判据；`CCBTaskSlot208` 曾满足判据 2（成员拼自 `CCBTask`/`CCBSkill`/`CActor` 等无关类），删除后未复现。
## §4 lint 规则草案（伪代码，不实现）
```text
for cls in structs/*.json:
    if re.search(r"\d{2,}$", cls.name):
        if is_sdk_type(cls.name, cls.header_path):   # D3DX*/IMAGE_*/HANDLE 等
            WARN  "SDK size-suffix type (whitelisted): %s" % cls.name
        elif no_alloc_site(cls) and no_ctor(cls) and identity_empty(cls):
            ERROR "size-suffix pseudo class: %s (no object evidence)" % cls.name
        else:
            INFO  "size-suffix but object evidence exists: %s" % cls.name
```
- 误报白名单：`D3DXFLOAT16`、`D3DXFLOAT16*`、`D3DXMATRIX*`、`IMAGE_OPTIONAL_HEADER32`、`HANDLE`、`HWND`、`RECT`、`POINT`（SDK/系统类型）。
- 预期告警数：当前 0 ERROR、2 WARN（两条白名单行）。
## §5 建议删除清单
无。
## §6 边界与复现
- 只读：未改注解/生成器；未跑 apply/export/codegen。
- 复现：§1 命令；如需核对白名单，`grep -n "D3DXFLOAT16\|IMAGE_OPTIONAL_HEADER32" include/pal3/gen/IMAGE_OPTIONAL_HEADER32.h include/pal3/gen/D3DXFLOAT16.h 2>/dev/null`。
