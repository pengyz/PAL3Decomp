# `_tail_` 空洞首批落地（#536）

日期：2026-12-07。范围：`data/annotations/structs/` 中 3 个类的 `_tail_` 前缀拆出 **8 个有访问证据的成员**；`binary_size` 与既有成员 offset 不变。

## 0. 口径

- 候选来自 #534 的 `data/status/tail_holes_zero_hit.json`（population=228）。
- 只拆 `_tail_` 内**有 `[reg+disp]` 指令/反编译用法**的区段；无访问字节继续保留为 `_tail_`/填充。
- 成员类型按访问宽度定；数组长度由下一已知字段边界界定。

## 1. 8 处落地

| # | 类 | 偏移 | 改前 | 改后 | 证据（≥2 条原文） |
|---|---|---|---|---|---|
| 1 | UIRenderObj | 0x0C | `_tail_000[32]` 字节区 | `int m_nTextureFrameIndex` | `0x5416a8 8b 4e 0c mov ecx,[esi+0xc]`；decomp ctor 以该值作索引 `[4*v2+16]` |
| 2 | UIRenderObj | 0x10 | 同上 | `int m_aTextureFrameIDs[3]` | `0x5416bc 8b 74 8e 10 mov esi,[esi+ecx*4+0x10]`；decomp `*(_DWORD*)&tail[4*v2+16]` |
| 3 | UIRenderObj | 0x1C | 同上 | `char m_bDrawCursor` | `0x541666 8a 46 1c mov al,[esi+0x1c]`；`test al,al; je` 仅在内层条件为真时画光标 |
| 4 | UIRenderObj | 0x1D | 同上 | `char m_bRenderEnabled` | `0x54165b 8a 46 1d mov al,[esi+0x1d]`；外层 `test al,al; je` 为总开关 |
| 5 | EffMultiPassNode | 0x0C | `_tail_000[32]` | `void * m_pPassArray` | `0x4c2721 8b 46 0c mov eax,[esi+0xc]`；decomp `operator delete(*(void**)(arr+v6)); v6+=152` |
| 6 | EffMultiPassNode | 0x1C | 同上 | `int m_nPassCount` | `0x4c2703 8b 46 1c mov eax,[esi+0x1c]`；`jle` 与 decomp `while(v5 < tail[28])` |
| 7 | RenderTargetNode | 0x58 | `_tail_000[96]` | `int m_nParticleGroupIndex` | `0x4bd903 8b 46 58 mov eax,[esi+0x58]`；decomp `v3=tail[88]; result=v3-1; tail[88]=-1` |
| 8 | RenderTargetNode | 0x5C | 同上 | `gbParticleEffect * m_pParticleEffect` | `0x4bd90e 8b 4e 5c mov ecx,[esi+0x5c]`；`call [eax+0x14]`，decomp ReleaseDefault 虚调用后清零 |

未拆的字节：UIRenderObj `_tail_000[12]` + 0x1E–0x1F 填充；EffMultiPassNode `_tail_000[12]` + 0x10–0x1B 填充；RenderTargetNode `_tail_000[88]`。均无访问证据，不做猜测命名。

## 2. `_tail_` 总量变化

| 类 | binary_size 前/后 | `_tail_`+保留填充字节 前 | 后 |
|---|---|---|---|
| UIRenderObj | 32 / 32 | 32 | 14 |
| EffMultiPassNode | 32 / 32 | 32 | 24 |
| RenderTargetNode | 96 / 96 | 96 | 88 |
| 合计 | — | **160** | **126（−34B）** |

既有成员 key 均未改：三类的 `0x0` 仍在，仅 `type` 缩短；新增成员都在原 `_tail_` 区内，未移动任何既有偏移。

## 3. 校验

```
$ python3 pipeline/cli.py check
...
0 new errors + 17 frozen(advisory), 66 warnings — PASS

$ git diff --stat -- data/annotations/structs/UIRenderObj.json data/annotations/structs/EffMultiPassNode.json data/annotations/structs/RenderTargetNode.json
 ... 3 files changed, 59 insertions(+), 10 deletions(-)

$ git status --porcelain pal3/src | wc -l
0
```

census 由 lead 在窗口内复跑附 `generated_at`；本卡未跑 codegen，`pal3/src` 保持 0 改动。

## 4. 复跑命令

```bash
python3 pipeline/cli.py check
git diff --stat -- data/annotations/structs/UIRenderObj.json data/annotations/structs/EffMultiPassNode.json data/annotations/structs/RenderTargetNode.json
git status --porcelain pal3/src | wc -l
```

## 5. 边界

- 只证到成员宽度与用法；未证深层业务语义（如 `m_bDrawCursor` 与 `m_bRenderEnabled` 的具体开关来源）。
- `m_pParticleEffect` 类型取反编译 `gbParticleEffect *`；`m_pPassArray` 保持 `void *`（数组元素152B，未证元素类型）。
