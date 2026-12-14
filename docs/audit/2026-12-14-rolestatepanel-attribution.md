# RoleStatePanel::SetEquipSlotData +0x2CD 定谳

> 只读审计卡（2026-12-14）：未改 `data/annotations/**`、`pipeline/**`、`pal3/src/**`，未跑 apply/codegen。
> 对象：`0x004a4fc0 RoleStatePanel::SetEquipSlotData`（PDB `?SetEquipSlotData@RoleStatePanel@@QAEHXZ`，size 68）。
> 现象：原 `mov byte ptr [ecx+0x4b2c],0` vs 编 `mov byte ptr [ecx+0x4df9],0`；差 `0x2cd`（byte 28/29）。

## §0 结论（先看）

1. **函数 attribution 正确**：`ecx`（函数入口）是 `RoleStatePanel`——调用点 `0x429986` 从 `g_gamefrm` 取 `m_nMode`（`UIGameFrm+0x6e14`，类型 `RoleStatePanel*`），`0x42999c mov ecx,eax` 后 `0x42999e call 0x4a4fc0`；`RoleStatePanel` ctor `0x4a1e40` 在 `0x4a210c` 写 vptr `0x56f040`。
2. **`+0x2cd` 不是 RoleStatePanel 布局错**，也不是 `m_par` / `m_par2` 的位移：该指令的 `ecx` 先经 `[gfxMgr+0x1c0]` 取到 **`gbSceneGraph*`**（`gfxMgr->pSceneGraph`），不是 `this`。
3. **结论 = 语义/类型层：同一表达式的两套 `gbSceneGraph` 定义不一致**。IDB/注解（`asm/pal3/ida_structs.json`，size `0x106B8`）是 `pnodebuf gbOctreeNode*[4096]@0x4008`，`0x4008+713*4=0x4B2C`——Hex-Rays 把 `[ecx+0x4B2C]` 渲染成 `pnodebuf[713]` 低字节是**忠实**的；编译得 `0x4DF9` 是因为生成头用了 `include/gbengine/gbSceneGraph.h` 的 `pnodebuf char[2048]@0x4B30`（`0x4B30+713=0x4DF9`）。
4. 因此 `0x4B2C` 与 `0x4DF9` 不是“同一结构体的字段差 0x2CD”，而是 **两套定义的同一表达式落点不同**：`bSceneActive` vs `pnodebuf[713]`；`0x2CD = (0x4B30 − 0x4B2C) + 713`。二进制旁证：`0x46ddc0 lea edi,[ebp+0x4008]`、`0x46f031 lea eax,[esi+edx*4+0x4008]`、`0x46f932 lea ebx,[esi+0x4008]` 都按 IDB 的 `pnodebuf@0x4008` 走，无 `[reg+0x4b30]`。
5. **不需要 RoleStatePanel 行级补丁**；`binary_size`、`m_par`、`m_par2` 均未参与该差异。
6. **durable fix 不在生成的 `RoleStatePanel.cpp`**：它是 codegen 产物，下一轮会覆盖；只能在结构/生成器层统一 `gbSceneGraph` 布局，并用上述二进制旁证定哪套是目标。

## §1 `ecx` 到底是谁

### 1.1 调用点

全二进制直接 `call 0x4a4fc0` 只有 **1 处**（`_disasm_cache` 全量文本 xref，无 vtable/data 指针命中）：

```
0x429986  mov ecx,0xdb9fd0          ; g_gamefrm（UIGameFrm 单例）
0x42998b  call 0x44f610             ; 设置 gamefrm 模式（入参 push 5）
0x429992  mov ecx,0xdb9fd0          ; 同一 g_gamefrm
0x429997  call 0x44f8a0             ; UIGameFrm 取 m_nMode
0x42999c  mov ecx,eax               ; ecx = RoleStatePanel*
0x42999e  call 0x4a4fc0             ; RoleStatePanel::SetEquipSlotData
```

`0x44f8a0` 反编译返回 `this->m_nMode`；`UIGameFrm.json` 的 `0x6e14 m_nMode` 类型为 `RoleStatePanel *`（ctor `0x44f1d5` push `0x2B080`→`0x4a1e40`→`0x44f200 mov [esi+0x6e14],eax`）。

> 卡面要求“≥2 处调用点”：实测直接 call 仅 1 处；同一语义表达式在 `RoleStatePanel.cpp:707`（`Update` 内）还有一份重复，但不是对 `0x4a4fc0` 的第二次 call。此处不把“重复表达式”冒充“调用点”。

### 1.2 `RoleStatePanel` ctor/vptr

```
0x4a1e40  RoleStatePanel ctor（PDB 同名）
0x4a210c  mov dword ptr [esi],0x56f040   ; vptr
```

所以 `this` 的类归属为 `RoleStatePanel` 无疑；`0x4b2c` 的 `ecx` 是函数体内另一次取对象，不是 `esi`（`this`）。

## §2 `+0x2cd` 落在哪

### 2.1 原指令

```
0x4a4fcf  mov eax,ds:0xbfda60       ; gfxMgr（gbGfxManager*）
0x4a4fd4  mov ecx,[eax+0x1c0]       ; gfxMgr->pSceneGraph（gbSceneGraph*）
0x4a4fda  mov byte ptr [ecx+0x4b2c],0
```

`gbGfxManager.json`：`0x1c0 pSceneGraph` 类型 `gbSceneGraph *`；`gbSceneGraph.h`：

```
0x4B14 numVolModNodes
0x4B18 pGfxManager
0x4B1C skyBoxNode
0x4B20 shadowQuadEffect
0x4B24 activeCamera
0x4B28 bladeMgr
0x4B2C bSceneActive
0x4B30 pnodebuf[2048]
```

### 2.2 编译侧

`comp_hex` 在 byte 28/29 把 displacement 写成 `0x4df9`：

```
0x4a4fda  mov byte ptr [ecx+0x4df9],0
```

`0x4B30 + 713 = 0x4DF9`。

两套定义：

- IDB/注解：`pnodebuf gbOctreeNode*[4096]@0x4008`（size `0x106B8`）；`0x4008+713*4=0x4B2C`，所以 Hex-Rays 的 `pnodebuf[713]` 是 IDB 下的忠实翻译。
- 生成头：`include/gbengine/gbSceneGraph.h` 的 `pnodebuf char[2048]@0x4B30`；`0x4B30+713=0x4DF9`，所以编译侧落到 `pnodebuf[713]`。

生成源 `RoleStatePanel.cpp:454` 是 `LOBYTE(gfxMgr->pSceneGraph->pnodebuf[713]) = 0;`，它不是“把 bSceneActive 误读成另一个成员”的单点笔误，而是 **生成器选用了与 IDB 不同的头布局**。二进制旁证 `0x46ddc0/0x46f031/0x46f932` 的 `[+0x4008]` 索引支持 IDB 布局。

### 2.3 与 `m_par` 无关

`RoleStatePanel`：`binary_size=176256(0x2B080)`；`m_par@0x12F8 UIParticle[128]`、`m_par2@0x136F8 UIParticle[128]`，两者首尾相接（`0x12F8+128*0x248=0x136F8`）。

- `0x4B2C` 若按 `m_par` 折算：`(0x4B2C−0x12F8)=0x3834`，不是 `0x248` 的整数倍（元素24+0x174，仅数学位置，不代表语义）。
- 真正 `ecx` 是 `gbSceneGraph*`，上述折算不成立；不能把 `0x4B2C` 当作 RoleStatePanel 的 `m_par` 字段。
- `0x4DF9` 同理不是 RoleStatePanel 成员；它是 `gbSceneGraph::pnodebuf+713`。

## §3 三选一与补丁

| 选项 | 判定 | 依据 |
|---|---|---|
| 归属错（函数属于别的类） | **否** | ctor vptr `0x56F040` + 调用点 `g_gamefrm.m_nMode`（`RoleStatePanel*`） |
| 布局错（RoleStatePanel 成员尺寸错） | **否** | `0x4B2C` 不在 `this` 上；目标成员是 `gbSceneGraph::bSceneActive`，RoleStatePanel `m_par`/`m_par2` 未参与 |
| 语义/类型层（两套结构定义不一致） | **是** | IDB `pnodebuf*[4096]@0x4008`（0x4008+713*4=0x4B2C，Hex-Rays 忠实）；生成头 `pnodebuf char[2048]@0x4B30`（+713=0x4DF9） |

**补丁层次（不是改生成 cpp）**：

- `RoleStatePanel.cpp` 是 codegen 生成物（probe 源 `/tmp/t677_ON/Misc/RoleStatePanel.cpp:454`，仓库现树无该 cpp）；直接改它下一轮 codegen 会覆盖，**不是 durable fix**。
- durable 修复：统一 `gbSceneGraph` 的两套布局定义（IDB/注解 vs `include/gbengine/gbSceneGraph.h`），以二进制 `0x46ddc0/0x46f031/0x46f932` 的 `[+0x4008]` 索引为 IDB 侧证据，确定目标布局后把 `0x4B2C` 的名字对齐；若目标确为 `bSceneActive`，则生成器/头需要改为该成员。
- 不需要改 `RoleStatePanel.binary_size`，也不存在“把 0x4b2c 改成 0x4df9”的字段补丁。

## §4 复跑证据

```bash
# 1) 原/编指令（byte 28/29）
python3 - <<'PY'
import json,capstone
d=json.load(open('data/status/s4_diff_detail.json'))
r=[x for u in d['units'].values() for x in u if x.get('va')=='0x004a4fc0'][0]
for k in ['orig_hex','comp_hex']:
    md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
    print(k)
    for i in md.disasm(bytes.fromhex(r[k]),0x4a4fc0): print(f'{i.address:x}: {i.mnemonic} {i.op_str}')
PY

# 2) 头部 offset
rg -n 'bSceneActive|pnodebuf|matrixPool' include/gbengine/gbSceneGraph.h

# 3) 调用点/ctor
python3 - <<'PY'
import re
for l in open('data/status/_disasm_cache.txt',errors='ignore'):
    if '4a4fc0' in l.lower() or '4a210c' in l.lower(): print(l.rstrip())
PY
```

## §5 风险与边界

- 本结论只解释 `SetEquipSlotData` 的 `0x2cd`；不声称 `RoleStatePanel` 的其它字段无误。
- `gbSceneGraph` 的 annotation（`asm/pal3/ida_structs`/`structs`）与手写 `include/gbengine/gbSceneGraph.h` 布局不同；本卡不改注解，下一卡若修生成器/注解，应以目标 `0x4B2C=bSceneActive` 为准，不要按 `pnodebuf[713]` 反推。
- `RoleStatePanel.cpp` 不在当前 git 树（probe 源 `/tmp/t677_ON`），因此本卡只在 doc 给源侧候选，不写源码文件。
