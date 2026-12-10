# #639 fail_own 6 单元收尾：逐单元根因 + 三单元转 ok

日期：2026-12-10 · 卡：`#639`（ok 225→≥228、总错误 20→≤14，ON/OFF 两态）

## 0. 结论（两态实测）

| 指标 | OFF（`PAL3_DISABLE_639_CLEANUP=1 PAL3_DISABLE_639_CTORDECL=1`） | ON（默认） |
|---|---|---|
| S2 单元 | 231 | 231 |
| ok | **225** | **228** |
| own-fail | 6 | **3** |
| 总错误 | **20** | **12** |
| check_annotations | `0 new errors, 8 warnings — PASS` | `0 new errors, 8 warnings — PASS` |
| `tree_sha(pal3/src)` | `c7c7cc0cb208163885a465a276353f62b61f03da92cd6e6678459e15f2a9000b`（996 文件） | `243d5fb34e81c841cfa0b651dd8562db45c17a639f325ae78b2487365364cf63`（996 文件） |
| census 时间戳 | `2026-12-10T09:15:43` | `2026-12-10T09:26:12` |

ON 树由同一 `codegen all --skip-probe` 恢复，sha 与归档 `/tmp/t639_ON` 一致（无漂移）。

## 1. 转 ok 的三个单元与根因

| 单元 | OFF 首错 | 根因 | ON |
|---|---|---|---|
| `pal3/src/UI/UIManager.cpp` | C2039 `gbFogParam` 无成员 `type` | decomp 写 `gfxMgr->FogParam.type`，SDK 头成员名是 `mode` | ok |
| `pal3/src/Misc/MainPropUI.cpp` | C2065 `SceneMgr_FormatStatusCaption` | plan `entity_decisions.json` 裁该名为 `type=skip`（误归到结构体、已移除），生成代码无声明；它不在 `functions.json`（0x401820 ArraySort 在，故跳过） | ok |
| `pal3/src/Combat/CCBStageCam.cpp` | C2512 `RoleCamera` 无默认 ctor | `RoleCamera : gbCamera`（`gbCamera(gbGfxManager*)` 无默认 ctor），RoleCamera 注解无 ctor ⇒ 隐式默认 ctor 被删 | ok |

## 2. 五条通用修（`stage5_fixup.py` 末尾 `_fix_639_cleanup`，env `PAL3_DISABLE_639_CLEANUP`）

1. **operator 名被 `_PmfToInt` 截断**：`_PmfToInt(gbVec3D::operator)-` → `_PmfToInt(&gbVec3D::operator-)`（UIBigMap L282/289 的 C2833/C2059/C2143 消失）。
2. **类名当算术 cast**：`(float)((OpenSceneFile)(expr))` → `(float)((expr))`（UIBigMap L523 C2440 消失）。
3. **函数指针 cast 参数 `LONG*`→`int*`**，并对该行调用实参补 `(int*)`（UIBigMap L1763 C2664）。
4. **plan `type=skip` 且无声明函数名 → 绝对地址调用** `((void (__cdecl *)(...))0xVA)(`（数据驱动：只取 plan 里 `type=skip`、名字是合法标识符、且不在 `functions.json` 的条目；当前命中 `SceneMgr_FormatStatusCaption`(0x00493E40) 与 `_sdtor_2`）。
5. **SDK 成员别名**：`gbFogParam.type` → `gbFogParam.mode`。

另：`emit_headers.py` 的类头发射在类无 ctor 注解、且某基类无零参 ctor 时补一条 `Cls();` **声明**（只声明不定义，env `PAL3_DISABLE_639_CTORDECL`）。该规则使 28 个头文件新增声明，CCBStageCam 由 C2512 转 ok；机制是让派生类的合成默认 ctor 有可调用的基类默认 ctor 声明。

## 3. 未转 ok 的三个单元（诚实留白）

- `CCBStage.cpp` 8 条：L3174 gbVec3D→float、L5248/5250 pmf↔int、L6561 `->ProcessKeyboard`、L8303 cdecl fnptr→pmf、L8581 C2064、L10069/10258 `aWd`/`aWe`。属 vec/pmf/寄存器别名深家族，本轮不动。
- `UIBigMap.cpp` 1 条：L284 `_PmfToInt(&gbVec3D::operator-)` 调用第 2 实参是值 `*((gbVec3D *)&nVal)`，而 cast 的形参是 `gbVec3D *`（C2664）。属 cast 类型与实参语义不匹配，需按 operator- 签名重写调用形，非文本修。
- `StateUI.cpp` 3 条：L2191/2209/2213 函数指针三级间接（`void (__cdecl ***)(...)`）实参与 cast 形失配，属独立家族。

## 4. 复跑方法

```bash
# ON
python3 pipeline/gen/codegen.py all --skip-probe
python3 pipeline/cli.py probe all
python3 pipeline/cli.py check

# OFF
PAL3_DISABLE_639_CLEANUP=1 PAL3_DISABLE_639_CTORDECL=1 \
  python3 pipeline/gen/codegen.py all --skip-probe
python3 pipeline/cli.py probe all
python3 pipeline/cli.py check
```

测试：`pytest tests/test_639_fail_units2.py`（5 passed）、`tests/test_637_fail_units.py`（4 passed）。

## 5. 边界

- ctor 声明规则影响 28 个头（声明非定义）；若后续某类需要带参构造，注解层加 ctor 方法后本声明会被自动抑制（`_has_default_ctor` 命中）。
- skip 名绝对地址调用是编译期修，运行期语义不保证（不作为本卡验收）。
- operator 修补只认 `_PmfToInt(Cls::operator)` 形；UIBigMap 剩余实参失配未覆盖。

## 6. 证据

- `pipeline/gen/stages/stage5_fixup.py`：`_fix_639_cleanup`/`_639_skip_call_map`/`_639_*_RX`。
- `pipeline/gen/stages/emit_headers.py`：`_needs_default_ctor_decl` + `generate_header` 内声明发射。
- `tests/test_639_fail_units2.py`（5 条）。
- ON 归档 `/tmp/t639_ON`；ON sha `243d5fb3…`、OFF sha `c7c7cc0c…`。
