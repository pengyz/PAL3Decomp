# [D] FAIL 两类收口：gbChain1DNode / gbLightObj（2026-12-06）

## 0. 结论

两类都是真多态（+0x0 有 vptr），`[D]` 报 FAIL 的根因不是注解缺 vtable，而是 `include/pal3/gen/` 下两个**未跟踪的旧 codegen 垫片**：

- `include/pal3/gen/gbChain1DNode.h`
- `include/pal3/gen/gbLightObj.h`

两个文件内容都只指向不存在的 `pal3/src/Misc/<Cls>.h`；`tools/codegen_invariants.py:55` 的 `handwritten_vptr_verdict` 会先命中这个**同名垫片**，只读垫片文本（没有 `virtual`），不会继续找 `include/gbengine/gbChain.h` / `gbSceneGraph.h` 里的真实类定义 ⇒ 误报“未找到生成头;手写头 bad”。

把两个垫片移到 `/tmp/shims495/` 后，`[D]` 立即 `PASS：110 个有 vtables 的类，生成头 +0x0 都有 vptr`。随后跑了一次 `codegen all --skip-probe`，两个垫片**没有被重新生成**（当前 `_manifest.expected_outputs` 也不含它们），修法持久。

## 1. 两类定谳

### gbChain1DNode

- vtable：`0x0056F3B8`；槽 0：`0x004B7090`（scalar deleting dtor）。
- 删除式：`0x004B7090` = 30B，`56 8b f1 e8 ...` → `call 0x004B70B0` + `operator delete` + `ret 4`。
- 完整式：`0x004B70B0` 体首 `c7 01 b8 f3 56 00`（`mov [ecx],0x56F3B8`），尾 `ret`。
- 尺寸算术：vptr 4B + `next` 4B = **8B**；PDB `gbChain1DNode` size=8，注解 `binary_size=8`，三处一致。
- 手写头：`include/gbengine/gbChain.h:16-28`，`class gbChain1DNode` 声明 `virtual ~gbChain1DNode()` ⇒ 编译器提供 +0x0 vfptr。

### gbLightObj

- 主 vtable：`0x0056AB34`；槽 0：`0x00423860`（scalar deleting dtor）。
- 次 vtable：`0x0056AB28`（对象 +8）；完整式 `0x00423880` 双写 `[esi]=0x56AB34`、`[esi+8]=0x56AB28`（MI 两 vptr）。
- 尺寸算术：基类 `gbVolumeModifier` 8B + 本体 208B = **216B**；PDB `gbLightObj` size=216，注解 `binary_size=216`，一致。
- 手写头：`include/gbengine/gbSceneGraph.h:97-123`，`class gbLightObj : public gbVolumeModifier` 含多个 `virtual` ⇒ +0x0 vfptr。

## 2. 落地 diff

- `data/annotations/structs/gbChain1DNode.json`：**无改动**（已有 `0x56F3B8` vtable 与槽 0）。
- `data/annotations/structs/gbLightObj.json`：**无改动**（已有 `0x56AB34`/`0x56AB28` 两表）。
- `include/gbengine/gbSceneGraph.h`：**无改动**（真实类已有 virtual）。
- 删除（移动到 `/tmp/shims495/`）：
  - `include/pal3/gen/gbChain1DNode.h`（未跟踪）
  - `include/pal3/gen/gbLightObj.h`（未跟踪）
- `tools/codegen_invariants.py`：**无改动**（`git diff -- tools/` 为空）。
- `sizeof` 前后：gbChain1DNode 8→8、gbLightObj 216→216（PDB/注解均未动）。

## 3. `[D]` 前后原文

前（06:15）：

```text
[D] FAIL（根因前置）：注解有 vtables 但生成头 +0x0 不是 vptr 的类 **2 个**
    gbChain1DNode            size=8        (未找到生成头; 手写头 bad: include/pal3/gen/gbChain1DNode.h)
    gbLightObj               size=216      (未找到生成头; 手写头 bad: include/pal3/gen/gbLightObj.h)
```

后（06:27:20）：

```text
[D] PASS：110 个有 vtables 的类，生成头 +0x0 都有 vptr
```

## 4. `check` 与读数

- `python3 pipeline/cli.py check`（06:27:20）：`0 new errors + 17 frozen(advisory), 44 warnings — PASS`。
- 持久性：`codegen all --skip-probe` 后两个 shim 不存在；`find pal3/src -name '*.cpp' | wc -l` = **229**。
- `python3 pipeline/probe_compile.py s2`：`S2 cpp: 195/229 ok | own-fail 34 | imported-only 0`；census `generated_at=2026-12-06T06:27:50`，total 229 / ok 195 / fail_own 34 / sum(errors)=**114**（≤120）。
- `ok→fail`：0（probe 前后无新增单元失败）。

## 5. 复跑

```bash
python3 pipeline/cli.py check
python3 pipeline/probe_compile.py s2
ls include/pal3/gen/gbChain1DNode.h include/pal3/gen/gbLightObj.h  # 应均为不存在
```

## 6. 边界

- 未改注解、未改手写头、未改检查器、未 waive。
- 两个 shim 是未跟踪的生成残留（不在 `_manifest.expected_outputs`），移动而非删除，备份在 `/tmp/shims495/`。
- `git status` 中本卡只新增本 doc；`data/annotations/globals.json` 的 M 是 #493 未提交改动，不属本卡。
