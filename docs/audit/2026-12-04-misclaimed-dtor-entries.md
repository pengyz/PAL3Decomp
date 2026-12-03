# 三处 dtor / adjustor thunk 抢注条目清理（#393）

依据 #392 的二进制取证（`docs/audit/2026-12-04-three-invalid-names-evidence.md`），清理三处把“adjustor thunk 或他类 dtor”挂在错误类上的注解条目。

## 1. 改前/改后对照

| 类 / 地址 | 改前条目 | 改后条目 | 理由（#392 地址+指令原文） |
|---|---|---|---|
| `ArraySlots` / `0x0044AB40` | `methods["0x0044ab40"]`：`~ArraySlots`，`flags=["dtor","deleting"]`，sig `CCBAIWindow* thiscall(int)` | **删除条目**（methods 3 项） | `0x44AB40 = sub ecx,0x44; jmp 0x44A7D0`（8B，无 ret）。目标 `0x44A7D0` 是 `~UICaption` 删除式：`call 0x44A7F0` → flag → `operator delete 0x541D10`；`0x44A7F0` 写 `[ecx]=0x56AFB0`、`[ecx+0x44]=0x56AFA4`。该 thunk 是 UICaption 第二基的析构跳板，不属 ArraySlots。 |
| `ParticleEffect` / `0x004BD850` | `methods["0x004bd850"]`：`~ParticleEffect`，`flags=["dtor","deleting"]`，sig `int thiscall(int)` | **删除条目**（methods 8 项） | `0x4BD850` 删除式：`call 0x4BD870` → flag → `operator delete 0x541D10`；`0x4BD870` 写 `[ecx]=0x56F4B0` 后 `jmp 0x4B6FB0`；ctor `0x4BD830` 也写 `0x56F4B0` ⇒ 归属 `RenderTargetNode`。ParticleEffect 真 dtor 在 `0x4BC790/0x4BC7B0`（表 `0x56F4A0`）。 |
| `ParticleEffect` / `0x004BD870` | `methods["0x004bd870"]`：`GetManagedTexture`，`role="complete_dtor"`，sig `void thiscall(int)` | **删除条目** | 同上：`0x4BD870 complete 写 [ecx]=0x56F4B0; jmp 0x4B6FB0`，是 `RenderTargetNode` 的完整析构，不是 ParticleEffect 的 GetManagedTexture。 |
| `gbLightObj` / `0x0042C8D0` | `methods["0x0042c8d0"]`：`GetCGEntry`，sig `int thiscall(char)`；vtable `0x56AB28`/`external` slot2 名 `GetCGEntry` | **改挂**：name `gbLightObj_dtorAdjustorThunk`，`role="adjustor_thunk"`，`product_of="0x00423860"`，sig `void* thiscall(int flags)`；两处 vtable slot2 同步改名，source 写明 thunk 语义 | `0x42C8D0 = sub ecx,8; jmp 0x423860`（8B，无 ret）；`0x423860` 是 `~gbLightObj` 删除式：`call 0x423880` → flag → `operator delete 0x541D10`，`0x423880` complete 写 `0x56AB34`。这是 `~gbLightObj` 的 +8 adjustor thunk，原 `GetCGEntry(int,char)` 是把 thunk 当方法体，导致生成码把 dtor 目标当两参 ctor。 |

## 2. 为什么删除 / 为什么不改挂

- `ArraySlots 0x44AB40`：真正宿主是 UICaption，UICaption 的 dtor 已有自己的注解（`UICaption.json` / 表 `0x56AFA4` slot0），ArraySlots 自己没有可挂的槽；如果硬挂成 `adjustor_thunk`，会把 UICaption 的析构产物记到 ArraySlots 名下，属于换一种抢注。因此删除，不保留第二归属。
- `ParticleEffect 0x4BD850/0x4BD870`：真正宿主是 `RenderTargetNode`，而本卡 writeScope 不含 `RenderTargetNode.json`，不能把条目改挂到正确的类；留在 ParticleEffect 下做 `adjustor_thunk/complete_dtor` 会继续制造“ParticleEffect 拥有 RenderTargetNode 析构”的假象。因此删除；correct 挂账留给后续 `RenderTargetNode.json` 卡。
- `gbLightObj 0x42C8D0`：thunk 确实在 gbLightObj 自己的 vtable `0x56AB28` slot2 中，不能删除（否则 slot→methods 路由断链）。但它不是独立可调用成员、也不是 `GetCGEntry`，所以保留条目、改挂为 `adjustor_thunk`，并同步 vtable 槽名；不把它写成 `~gbLightObj` 方法，避免与 `0x423860/0x423880` 两个 dtor 产物同名同签冲突。

## 3. binary_size 未变（grep 原文）

```
$ grep -n '"binary_size"' data/annotations/structs/ArraySlots.json data/annotations/structs/ParticleEffect.json data/annotations/structs/gbLightObj.json
data/annotations/structs/ArraySlots.json:3: "binary_size": 96,
data/annotations/structs/ParticleEffect.json:3: "binary_size": 362860,
data/annotations/structs/gbLightObj.json:3: "binary_size": 216,
```

三个类均未改 `binary_size`。

## 4. check 尾行

```
$ python3 pipeline/cli.py check
0 new errors + 18 frozen(advisory), 494 warnings — PASS
```

（`[D] FAIL` 仍是 gbChain1DNode/gbLightObj 的 check 盲区，属 #372/#391 范围；本次未改生成器。）

## 5. 未触碰 pipeline/gen 与 #392 doc

本卡只改三个 JSON 文件：

```
$ git status --porcelain data/annotations/structs/ArraySlots.json data/annotations/structs/ParticleEffect.json data/annotations/structs/gbLightObj.json
 M data/annotations/structs/ArraySlots.json
 M data/annotations/structs/ParticleEffect.json
 M data/annotations/structs/gbLightObj.json
```

`docs/audit/2026-12-04-three-invalid-names-evidence.md` 无改动。`pipeline/gen/` 下的 `M` 是开工前既有的并发改动，不属于本卡写入；本卡未执行 `apply/export/codegen/probe`。

## 6. 复跑命令

```bash
python3 pipeline/cli.py check
grep -n '"binary_size"' data/annotations/structs/{ArraySlots,ParticleEffect,gbLightObj}.json
git status --porcelain data/annotations/structs/{ArraySlots,ParticleEffect,gbLightObj}.json
```
