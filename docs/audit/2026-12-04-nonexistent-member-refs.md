# 生成码“引用注解不存在成员（83 处）”归属定谳（#389）

结论先说：**83 处不能按“成员不存在”理解。** 当前 229 单元生成树逐行复算：
- 只看本类 `known_members` 的朴素扫描：4,4187 个 `this->` 引用中，本类表缺失 3,345 次 / 439 个 (类,名) 对；
- 递归解析 `bases` 后：16 次 / **5 个对**，且 5 个全部后随 `::`（`this->UIListBox::`、`this->UIWnd::` 等）——是**基类限定语**，不是成员访问；
- 再排除 `this->X::` 与合成补位：**真正缺失成员 0 次 / 0 对**。
所以“83 处”是扫描口径产物（把类型名当成员，且未递归 bases）；卡面数字与当前树不可复现，见 §2。

## 1. 复跑与计数（本节命令均可原样执行）

树指纹：229 个 `.cpp`，内容 sha256（按路径+文件字节排序累计）`a24379d3c6…bd8894`；`probe_census.generated_at=2026-12-04T06:23:39`，`s2 total=229 ok=176 fail_own=53`。

```bash
python3 - <<'PY'
import json,re,glob,os,collections
ann={os.path.basename(p)[:-5]:json.load(open(p)) for p in glob.glob('data/annotations/structs/*.json')}
def own(d): return {m.get('name') for m in (d.get('known_members') or {}).values() if m.get('name')}
def bases(d): return [b.get('name') if isinstance(b,dict) else b for b in (d.get('bases') or [])]
def alln(c,seen=None):
    if seen is None: seen=set()
    if c in seen or c not in ann: return set()
    seen.add(c); s=own(ann[c])
    for b in bases(ann[c]):
        if isinstance(b,str): s|=alln(b,seen)
    return s
naive=rec=gen=0; npairs=set(); rpairs=set()
for f in glob.glob('pal3/src/**/*.cpp',recursive=True):
    cls=os.path.basename(f)[:-4]
    if cls not in ann: continue
    ns=own(ann[cls]); ans=alln(cls)
    for i,line in enumerate(open(f,encoding='utf-8',errors='ignore').read().splitlines(),1):
        for m in re.finditer(r'this->(\w+)',line):
            t=m.group(1)
            if t not in ns and t!=cls: naive+=1; npairs.add((cls,t))
            if t not in ans and t!=cls:
                rec+=1; rpairs.add((cls,t))
                if not line[m.end():m.end()+2]=='::': gen+=1
print('total refs',sum(len(re.findall(r'this->',open(f,encoding="utf-8",errors="ignore").read())) for f in glob.glob('pal3/src/**/*.cpp',recursive=True)))
print('naive',naive,len(npairs),'recursive',rec,len(rpairs),'genuine',gen)
PY
```
实测输出（06:23 树）：
```
total refs 44187
naive 3345 439 recursive 16 5 genuine 0
```

## 2. 与卡面“83 处”的差异

- “83”唯一文字出处是 `docs/audit/2026-12-04-style-cast-phase1.md:55-59`，作者承宇已在该文更正：seq1 的“83 处 base 名在注解找不到”**是错的**，逐类复核 base 名全部存在，真实处数为 `(char *)&this->member + N` 族 122 处；该文并明确写“生成码引用不存在成员的样本 0 条，不编造”。
- 另一可复现的近似数是 06:18 一次重生成后的 `recursive missing = 283 次 / 86 个对`（仍全为 `this->Base::...`）；随后同一脚本在 06:23 树为 16 次 / 5 对。**该计数随生成树快照变化**，83 不具备可复跑证据，不应写进任何门禁。
- 结论：卡面“83”应改为“基类限定语被正则误计”，而不是“异常成员数”。

## 3. 五个实例（覆盖四类；每条含生成码原文与注解证据）

| # | 文件:行 | 生成码原文 | 所在类 | 注解里是否存在 |
|---|---|---|---|---|
| 1 | `pal3/src/Combat/CCBRoleState.cpp:224` | `this->UIListBox::UIListBox();` | CCBRoleState | `bases=[UIListBox]`（`CCBRoleState.json:4-8`）；`known_members` 75 项无 `UIListBox` |
| 2 | `pal3/src/Scene/SceneObj.cpp:167` | `this->UIWnd::~UIWnd();` | SceneObj | `bases=[UIWnd]`（`SceneObj.json:3-7`）；`known_members` 46 项无 `UIWnd` |
| 3 | `pal3/src/Combat/CCBSkillWindow.cpp:36` | `return this->UIWnd::OnMessage(nVal, nVal2, nVal3);` | CCBSkillWindow | 本类 `bases=[UIFrameWnd]`（`:242-246`）；`UIFrameWnd.json` 的 bases 再指 `UIWnd` ⇒ 二跳基类 |
| 4 | `pal3/src/Combat/CCBControlWindow.cpp:414` | `this->UIWnd::ShowClipped(a2);` | CCBControlWindow | 本类 `bases=[UIFrameWnd]`（`:416-420`）⇒ UIWnd 为二跳基类 |
| 5 | `pal3/src/Misc/UIEmote.cpp:163` | `(**(int (***)(UIEmote *, _DWORD))this->scScriptInstance::_tail_000)(...)` | UIEmote | `bases=[scScriptInstance,GameObject]`（`UIEmote.json:262-266`）；`scScriptInstance.json` 的 `known_members=0`，但生成头 `pal3/src/Misc/scScriptInstance.h:14` 有 `_BYTE _tail_000[68];` |

复跑原文：
```bash
grep -n 'this->UIListBox::UIListBox' pal3/src/Combat/CCBRoleState.cpp
grep -n 'this->UIWnd::~UIWnd' pal3/src/Scene/SceneObj.cpp
grep -n 'this->UIWnd::OnMessage' pal3/src/Combat/CCBSkillWindow.cpp
grep -n 'this->UIWnd::ShowClipped' pal3/src/Combat/CCBControlWindow.cpp
grep -n 'this->scScriptInstance::_tail_000' pal3/src/Misc/UIEmote.cpp
grep -n '"bases"' -A4 data/annotations/structs/CCBRoleState.json
grep -n '_tail_000' pal3/src/Misc/scScriptInstance.h
```

## 4. 四类归属

- **A 基类构造函数限定**：`this->Base::Base()`（实例 1）。合法基类构造直调，`Base` 是类型名。
- **B 基类析构函数限定**：`this->Base::~Base()`（实例 2）。同上。
- **C 基类方法限定**：`this->Base::Method(...)`（实例 3、4）。`ast_transform` 为基类非虚直调生成限定形；`Base` 可为直接或二跳基类。
- **D 合成补位成员限定**：`this->Base::_tail_000`（实例 5）。`_tail_000` 是生成头对偏移 0 无名区的合成成员，不在注解但在头文件，编译合法。

## 5. 产生该形态的生成规则

1. `pipeline/gen/ast_transform.py:1855`：`new_text = 'this->%s::%s()' % (...)`（基类构造函数直调）。
2. 同文件 `:1880 / :1918`：`this->Cls::Cls(args)`（构造调用）。
3. 同文件 `:1931 / :1942 / :2014 / :2317`：`this->Base::Method(args)`（基类方法直调；`:1926-1930` 注释说明裸 `Base::Method` 会 C2352，故加 `this->`）。
4. `pipeline/gen/stages/emit_headers.py:3351`：`char _tail_%03X[%d]`（偏移 0 无名区合成补位成员）。
5. 扫描侧规则缺口：`pipeline/gen/annotation_view.py:89-100 member_names()` 只收集**本类** `known_members`，不递归 `bases`；任何以 `this->(\w+)` 取 token 的检查都会把 `this->Base::` 的 `Base` 当成缺失成员。

## 6. 最小修法（不动生成器）

生成码本身合法（MSVC6 接受 `this->Base::Method`，构造/析构直调合法；`_tail_000` 由头声明）。最小修法在**检查/统计侧**：

1. 正则改为 `this->(\w+)(::)?`；`::` 存在时按“限定类型”处理：校验它在本类 `bases` 递归链或等于本类，绝不进成员缺失集。
2. `member_names()` 增加 `include_bases=True` 的递归版本（或扫描器自行递归）；仅当 token 非限定、递归后仍不存在，才报 missing。
3. `_tail_`/`_gap_` 合成名以生成头声明为准豁免（`emit_headers.py:3351`），不进注解缺失集。
4. 若要防止未来真缺失，可加纯检查（不进编译门禁）：对每个 `this->token`（无限定）断言 token ∈ 本类递归成员集 ∪ 合成名；当前实测违例 0。

**不修风险**：83/86/16 这类数字随树漂移，继续被当“注解缺成员”会诱导错误改名、删代码、重复开卡；真正缺失成员（如果有）会淹没在类型名噪声里。**改生成器把限定形改成 `((Base*)this)->` 会改变 AST/生成文本并有字节风险，不采纳。**

## 7. 边界

- 本卡只读：只新增本 doc 与 `data/status/nonexistent_member_cases.json`，未改注解/生成器，未跑 codegen/match。
- 生成树在 06:15–06:23 被外部 `pipeline/cli.py loop` 重生成两次（目录一度只剩 43 个 cpp，后恢复 229）；本 doc 所有行号取自 06:23 的 229 树快照，树指纹见 §1。
- 5 个实例是当前树全部 `recursive missing` 对的可复现样本；没有为了凑“83”编造额外案例。
