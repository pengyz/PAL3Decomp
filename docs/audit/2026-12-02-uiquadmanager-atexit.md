# UIQuadManager::atexit 实参签名归因修（InitUIQuadManagerSingleton 应零参）

> 卡：#283。现场：`pal3/src/UI/UIQuadManager.cpp:17 atexit(InitUIQuadManagerSingleton)` 报 C2664；本卡只改 `data/annotations/functions.json` 一行 + 本 doc。

## 0. 结论（谁错了、错在哪一帧）

**错在注解层**：`functions.json` 里 `0x00541630` 的 `sig_model.return` 写成了 `"void unknown_libname_522"`（把旧 IDA 合成名当成了返回类型）。`sm_text()` 渲染成 `void unknown_libname_522 __cdecl ()` —— 这不是合法 C 类型，`apply_annotations` 的 SetType 对这条失败，IDB 里函数原型仍是 Hex-Rays 推断的 `void __cdecl(gbRefObject **a1)`；export 因此产出带 1 个参数的 decomp 签名，codegen 把 `free_functions.h` 声明发成 `void InitUIQuadManagerSingleton(gbRefObject **a1);`，`atexit`（`void (__cdecl *)(void)`）收不了它 ⇒ C2664。

**二进制真值**：`0x00541630` 是 10 字节 thunk `mov ecx,0x1894D90; jmp 0x541490`（`objdump -d --start-address=0x541630 --stop-address=0x54163a`），自身不读栈参数、`ecx` 写死单例地址 ⇒ 真实原型是 `void __cdecl(void)`，**零参**。

## 1. 改前 / 改后

改前（annotation）：
```json
"sig_model": {"return": "void unknown_libname_522", "cc": "cdecl", "params": [], ...}
```
改后：
```json
"sig_model": {"return": "void", "cc": "cdecl", "params": [], ...}
```
diff：`data/annotations/functions.json | 2 +-`（1 insertion / 1 deletion，只动这一行）。

## 2. 原样报错前后对照（单 TU 编译，同命令）

改前（把 `free_functions.h` 临时退回 1 参声明，编译后恢复）：

```
status fail
{'file': 'pal3/src/UI/UIQuadManager.cpp', 'line': 17, 'code': 'C2664',
 'msg': "'atexit' : cannot convert parameter 1 from 'void (class gbRefObject ** )' to 'void (__cdecl *)(void)'"}
```

改后（零参声明）：

```
status ok  errors 0  warns 61  secs 1.75
```

命令（同一 `probe_compile.probe_unit`，仅源码声明不同）：
```python
import sys; sys.path.insert(0,'pipeline')
import probe_compile as pc
print(pc.probe_unit('pal3/src/UI/UIQuadManager.cpp', None, 'c283before'))  # 旧声明
print(pc.probe_unit('pal3/src/UI/UIQuadManager.cpp', None, 'c283after'))   # 新声明
```

## 3. IDB/导出刷新（证据链）

```
$ /home/peng/.local/ida-mcp-venv/bin/python tools/run_apply_export_idalib.py   # RC=0，exported 3585
$ python3 -c "import json;d=json.load(open('asm/pal3/decomp/InitUIQuadManagerSingleton_00541630.json'));print(d['signature'])"
void __cdecl()
```
随后 `python3 pipeline/gen/codegen.py all` RC=0，生成：

```
pal3/src/free_functions.h:118:void InitUIQuadManagerSingleton(void);
pal3/src/UI/UIQuadManager.cpp:17:    atexit(InitUIQuadManagerSingleton);
```

（注：Hex-Rays 体里仍留一个未初始化 `v0` 的读，属反编译残渣，不影响 ABI/本次结论。）

## 4. 门禁

```
$ python3 pipeline/cli.py probe all
S1 headers: 743/766 ok  (62s)
S2 cpp: 168/229 ok | own-fail 61 | imported-only 0  (23s)
```
`ok=168 ≥ 167`，`s2.results` 中无 `UIQuadManager` 条目（失败单元只有 61 个 own-fail，`sum(errors)=500`）。

```
$ python3 pipeline/check_annotations.py | tail -1
0 new errors + 20 frozen(advisory), 113 warnings — PASS
```

`regression_detector` 报 6 条「真新增 (code,msg)」是相对 11-30 旧基线的跨树差异（本卡前后只改一行注解），不在本卡范围。

## 5. 边界

- 只改 `data/annotations/functions.json` 一行 + 本 doc；未改 `pal3/src`、未 rebaseline。
- 跑过 `apply→export`（刷新 `asm/pal3/ida_structs.json` 与 decomp）与 `codegen/probe`，均为验证性质；锁 `data/status/PIPELINE.lock` 建后已删。
- 观察（另卡）：`0x00541490`（thunk 目标）与 `crt_sub_00541490` 的命名/签名未在本卡处理。
