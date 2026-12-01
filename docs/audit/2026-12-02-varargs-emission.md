# varargs 签名发射复核与接通（#270）

日期：2026-12-02　范围：codegen 签名发射层　落地：否（只改生成器）

## 1. 结论

`sig_model.varargs=true` 原先是**半接通**：

- 只有 `emit_cpp.py` 一处补丁：当 `varargs=true` 且 **params 为空** 时把 `(void)` 改成 `(...)`，因此 `UIInitSystem`/`UIDestorySystem` 这类无参变参函数正确；
- 有显式参数的变参函数**没有**补 `...`：`Logger::FormatException(char *msg)`、`LogMessage(char *Format)` 生成声明缺 `...`；
- 根因是 `annotation_view.sm_text()` 组装参数串时不读 `varargs`，类头（`generate_header` 的方法行）与自由函数头（`free_functions.h`）两条发射路径都不补。

## 2. 改法

| 文件 | 改动 |
|---|---|
| `pipeline/gen/annotation_view.py` | `sm_text()` 在 `sm['varargs']` 为真时把 `'...'` 并入参数串（无参→`(...)`，有参→`p, ...`）；自由函数/类方法共用 |
| `pipeline/gen/stages/emit_headers.py` | 新增 `_add_varargs()`（幂等、支持行尾 `// 注释`、`(void)`→`(...)`）；`collect_methods()` 按注解 varargs 地址表补；`generate_header` 返回前行级兜底 `_amend_varargs_in_lines()` |
| `pipeline/gen/stages/emit_cpp.py` | 删除只处理空参的旧 `_varargs_names` 补丁；`free_functions.h` 结尾按注解名表行级兜底 |
| `pipeline/gen/stages/recover_extern_decls.py` | 回收的裸函数声明若在 varargs 表内也补 `...` |
| `pipeline/gen/codegen.py` | 最后一步对 `free_functions.h` 做一次名字表兜底（防声明来自其它通道） |
| `tests/test_sm_text_varargs.py` | 3 条：有参变参、无参变参、普通函数不变 |

注解 varargs 共 11 条（functions 4：`Initialize_8190`/`LogMessage`/`UIInitSystem`/`UIDestorySystem`；structs 7：`Logger::FormatException`、`PAL3::ReadRegistryValue`/`WriteRegistryValue`/`WriteRegistryDword`/`WriteRegistryKey`/`WriteRegistry` 等）。

## 3. 读数（同一工作树、串行 codegen）

改后声明：

```
pal3/src/free_functions.h:138:FILE * LogMessage(char *Format, ...);
pal3/src/GameBase/Logger.h:34:    char * FormatException(char *msg, ...);  // 0x0053cef0
pal3/src/free_functions.h:202:void UIDestorySystem(...);
pal3/src/free_functions.h:203:void UIInitSystem(...);
```

| 项 | 值 |
|---|---|
| `codegen.py all` | rc=0，229 cpp / 995 文件 |
| tree_sha（逐文件 sha256 排序后聚合） | 改前 `b97665107898ba4693c698a5a568bc9a07d102b96622eb25c8e94b7ba4dc9e9c`；改后 `056ddb3bd90ae58873ed99096e211b70b1ae9c32e66a4ec29a2ffb3f7bfb0c62` |
| 声明变化面 | 仅 2 个文件：`GameBase/Logger.h`、`free_functions.h`（其余 993 文件 sha 不变） |
| `check_annotations` | `0 new errors + 22 frozen(advisory), 113 warnings — PASS` |
| 单测 | `tests/test_sm_text_varargs.py` 3 passed |

## 4. 复现

```bash
cd /home/peng/workspace/PAL3Decomp
grep -n "FormatException" pal3/src/GameBase/Logger.h
grep -n "LogMessage\|UIInitSystem\|UIDestorySystem\|Initialize_8190" pal3/src/free_functions.h
python3 -m pytest -q tests/test_sm_text_varargs.py
python3 pipeline/gen/codegen.py all
python3 pipeline/check_annotations.py 2>/dev/null | tail -1
```

## 5. 边界

- 未改 `data/annotations/**`、未 rebaseline；只动生成器与单测。
- 未跑 `probe`/`match`（本卡验收只看声明是否发 `...`，且 probe 会被其它卡并行重建影响）。
- 本卡不改调用点：`UIInitSystem` 等调用方原本就按变参传参，声明补齐后编译更宽松，不影响字节等价。
