# #391 生成码非法名字：`UIFrameContainer_N` 消歧后缀泄漏（定谳与修复）

## 0. 结论

`UIFrameContainer_1/2` 不是 demangler 产物，也不是 demangle 失败；是**注解已经把
`0x00442e60/0x00442e80` 绑定为 `UIFrameContainer` 的 dtor 伴生体，但路由管线在四个
门口把它们全部拒绝**，于是落进 `free_functions`，并由「同名 extern 去重」加了 `_1/_2`。
修复后全库 `UIFrameContainer_[0-9]` = 0，三个调用单元转 ok；`free_functions` 由 93 错降到 54 错，
但首错仍是既有的 `'<': no conversion from 'void *' to 'int'`（C1003 截断族），未转 ok 的原因见 §4。

## 1. 来路（逐门追踪，均为只读核对）

| 门 | 位置 | 结果 |
|---|---|---|
| 候选收集 | `pipeline/gen/data.py` free 分支 | `_UIFrameContainer_2` 以 `_` 开头 ⇒ 先 `continue`，**候选都没进**，`decide_routing` 见不到 |
| G1 地址归属 | `pipeline/gen/reattrib.py` | 通过（注解 methods 有该 VA） |
| G2 类内撞名 | 同上 | `(UIFrameContainer, ~UIFrameContainer)` 有 4 址 ⇒ 拒绝（防 C2084） |
| G3 名字一致 | 同上 | decomp 裸名 `_UIFrameContainer_2` ≠ `~UIFrameContainer` ⇒ 拒绝（逐字相等） |
| G5 范围 | 同上 | 默认 `REATTRIB_SCOPE=batch0`，名不在 28 条名单 ⇒ 拒绝 |
| 发射兜底 | `pipeline/gen/stages/collect.py` else 分支 | 路由表无此址 ⇒ 当自由函数发射（`free_functions.cpp:4077/4089`） |

`0x00442e60/0x00442e80` **不在** `skip_functions`，也**不在** `entity_decisions` 的
`decision`；它们在 `data/annotations/structs/UIFrameContainer.json` 里是两条 `~UIFrameContainer`
（其中 0x00442e80 `role=complete_dtor`），与 N22 的 dtor 对偶同形。

## 2. 修复（单一读点 + 唯一源律）

1. `pipeline/gen/data.py`：`_` 前缀 thiscall 名也进 `_free_candidates`（仅当不是 `$/?/unknown_libname/nullsub`）。
   候选只喂 `decide_routing`，G1/G3/G5 会把无关名挡住。
2. `pipeline/gen/reattrib.py`：
   - G3 改为 `_name_matches_method()`：`_Cls_N` 归一为 `Cls`，`~Cls` 方法接受裸名 `Cls`；
   - G2 对 dtor 族放行（同一 `(Cls,~Cls)` 多址 = 完全形/删除形/伴生体，体发射由 `dtor_intent` 仲裁）；
   - G5 的 batch0 范围门对 dtor 族放行（地址身份由注解逐址绑定，非按名猜）。
3. `pipeline/gen/stages/collect.py`：路由进类的 dtor 条目先过 `dtor_intent.resolve_dtor_intent`，
   `body_emit=False` 的伴生体不追加定义（唯一源律：`0x00442390` 是定义源；实测
   0x00442e60/0x00442e80 均 `declaration_only, owner=0x00442390`）。
4. `pipeline/gen/ast_transform.py`：路由调用形对 `~` 方法恒发 0 实参
   （decomp 伴生形会多渲染一个 flags 形参，源级 dtor 调用不能转发）。

单测：`tests/test_reattrib_g3_norm.py`（6 条，含 G2 dtor 放行/非 dtor 仍拦截、
非匹配后缀仍拦截）+ `tests/test_routed_dtor_call.py`（2 条，dtor 丢多余实参、非 dtor 元数门不变）
= **8 passed**。

## 3. 全库扫描（命令与原文）

```text
$ grep -rn "UIFrameContainer_[0-9]" pal3/src | wc -l     # 修复前
6
$ grep -rn "UIFrameContainer_[0-9]" pal3/src | wc -l     # 修复后
0
```

修复前 6 行样例（原样）：

```text
pal3/src/free_functions.cpp:4081:  UIFrameContainer_2(_this, v3);
pal3/src/free_functions.cpp:4087:void UIFrameContainer_2(UIFrameContainer *_this, char a2)
pal3/src/Misc/CCBPanelSlot.cpp:143:  UIFrameContainer_2((UIFrameContainer *)this, nVal1);
pal3/src/Misc/UIAnimateCtrlEX.cpp:109:  UIFrameContainer_2((UIFrameContainer *)&this->m_ResultWnd, v2);
pal3/src/Misc/UICoverFrm.cpp:170:  UIFrameContainer_2((UIFrameContainer *)this->m_unk_0x520, v2);
```

另扫「类名形 + `_N` 后缀的自由函数名」（排除 `::` 成员与 `sub_/nullsub_`）：

```text
$ grep -rnE '^[A-Za-z_][A-Za-z0-9_ ]*[ *]+[A-Z][A-Za-z0-9]*_[0-9]+[ ]*\(' pal3/src --include=*.cpp | grep -v '::' | wc -l
5
```

5 条为 `Update_36` / `OnMessage_4590` / `Initialize_8190` 等**地址后缀型语义名**
（命名规则允许的过渡态，有 `source/basis`），不是本卡的类名泄漏形态；本卡不处理。

## 4. 四个单元（修复前 → 修复后）

`probe_census` 同一 229 单元集合；`generated_at` 以提交时现场为准。

| 单元 | 修复前 | 修复后 | 首错 |
|---|---|---|---|
| `Misc/CCBPanelSlot.cpp` | fail 1 | **ok 0** | 前：`'UIFrameContainer_2' : undeclared identifier` |
| `Misc/UIAnimateCtrlEX.cpp` | fail 1 | **ok 0** | 同上 |
| `Misc/UICoverFrm.cpp` | fail 1 | **ok 0** | 同上 |
| `free_functions.cpp` | fail 93 | fail 54 | 前后首错同：`'<' : no conversion from 'void *' to 'int'`（C1003 截断排在首位，非本卡名字缺陷） |

总账：`ok 176 → 179`（+3），`ok→fail = 0`（逐单元对比 `before/after` 快照）。
`free_functions.cpp` 未转 ok 的归因：它是 93→54 的改善（`UIFrameContainer_1/2` 两条定义
及其 8 处调用消失），但文件本身还压着 `void*` 算术/类型族错误，首错与名字缺陷无关；
修它属另一族（C2440/`void*` 比较），不在本卡范围。

`check_annotations` 尾行（提交前实测）：

```text
0 new errors + 18 frozen(advisory), 493 warnings — PASS
```

## 5. 边界

- 未改注解、未动 `#392` 的三条（`gbLightObj` 两参 ctor / `_ArraySlots` / `_ParticleEffect_0`）。
- `pal3/src` 不在 git 跟踪内，本卡以生成文本 + `probe_census` 快照为证据。
- 其它类若有同形「`_Cls_N` 伴生体」未绑定注解，本修复不覆盖（无地址身份不猜）。

## 6. 复现

```bash
python3 pipeline/gen/codegen.py all
python3 pipeline/cli.py probe all
python3 pipeline/check_annotations.py | tail -1
grep -rn "UIFrameContainer_[0-9]" pal3/src | wc -l   # 期望 0
python3 -m pytest -q tests/test_reattrib_g3_norm.py tests/test_routed_dtor_call.py
```
