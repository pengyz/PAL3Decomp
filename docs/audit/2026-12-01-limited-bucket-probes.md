# 受限桶前五名：解除路径设计（零落地）

## 0. 摘要

- 数据源：`data/status/probe_census.json` 的 s2（`generated_at=2026-11-30T01:50:13`，当场读）；受限桶 5 条与 #145 三桶分类一致，**5 条全取**（`fail_own` 快照）。
- 每条的现状错误原文/行号来自 census 的 `error_list`；机制判断只到「能区分下一步」的粒度，三态判定是设计判定，不是已落地结论。
- 零落地：只写本文件与 JSON；未改注解、未跑 apply/export/codegen/probe/match、未 commit。

## 1. 五条总表

| # | 单元 | 错误数 | 三态判定 | 关键机制（一句话） |
|---|---|---|---|---|
| 1 | `pal3/src/Data/PAL_GDB.cpp` | 3 | ②需改工具 | `_DWORD pOut[5]` 展成 `unsigned long[5]`，游标却生成 `unsigned int *`；C2065 是局部名丢失 |
| 2 | `pal3/src/GameBase/GRPinput.cpp` | 15 | ②需改工具 | COM AddRef/Release 内联被渲染成 `IDirectInputDevice8A` 值对象（SDK 里是纯虚接口） |
| 3 | `pal3/src/Misc/RoleCamera.cpp` | 1 | ②需改工具 | `SetListenerOrientation` 实参是 `(gbVec3D *)&expr`，ref_params 只处理 `*var/&var` |
| 4 | `pal3/src/Misc/gbCamera.cpp` | 1 | ①（待宽度探针定案） | 注解 `ViewMatrix` 是 64B 矩阵，decomp 却 `(int)` 判空 |
| 5 | `pal3/src/Scene/CameraCtrl.cpp` | 11 | ②为主 + ①为辅 | decomp 有 `&pOut[0].x`、源码丢了 `&`；另混 `_DWORD` 映射与 cast 名不一致 |

## 2. 逐条设计

### 2.1 PAL_GDB.cpp（3 条）

- 首错：`C2440: '=' : cannot convert from 'unsigned long [5]' to 'unsigned int *'` — `pal3/src/Data/PAL_GDB.cpp:746`（同类 758）；另有 `C2065: 'index_0'` — `:1045`。
- 机制：源码 `_DWORD pOut[5];`（`PAL_GDB.cpp:626`），`ida_defs.h` 的 `_DWORD` 展开为 `unsigned long`；下标游标 `v25/v27` 被生成成 `unsigned int *`（`:746/:758`）。decomp 侧同函数是 `_DWORD pOut[5]`（`asm/pal3/decomp/PAL_GDB_SelectBestTargetint_0049c660.json`）。
- 判别性探针：
  ```bash
  grep -n 'typedef.*_DWORD\|define _DWORD' include/pal3/ida_defs.h
  sed -n '626p;746p;758p' pal3/src/Data/PAL_GDB.cpp
  ```
  看点：`_DWORD` 的真实 typedef、pOut 与游标的声明。
  - 若 `_DWORD=unsigned long` ⇒ 根因在 codegen 类型映射（②），改映射把 `_DWORD` 统一为 `unsigned int`。
  - 若 pOut 已是 `unsigned int` ⇒ 只是游标类型生成错（①，改游标声明或加 cast）。
- 三态：**②需改工具**。改造点 `pipeline/gen/` 的 ida 类型映射表 + `index_0` 局部名丢失的 emit 分支；影响面为所有 `_DWORD` 局部/成员，先只做 SelectBestTarget 的 scoped 验证，全链不得增错。
- 放弃边界：映射改动使其它单元 C2440/C2664 增加 >0 ⇒ 回退，改单点 cast（①）；仍不成立转③。

### 2.2 GRPinput.cpp（15 条）

- 首错：`C2664: ... cannot convert parameter 2 from 'int' to 'int *'` — `pal3/src/GameBase/GRPinput.cpp:40`（44/59/63 同型）；`C2259: 'IDirectInputDevice8A' : cannot instantiate abstract class` — `:789`；`C2678: binary '=='` — `:826`；`C2440: 'GRPinput *const' → 'unsigned long'` — `:800`。
- 机制：`include/pal3/ida_defs.h:37` 已 `#include <dinput.h>`，`IDirectInputDevice8A` 是 Windows SDK 的纯虚接口；decomp 把 COM 的 `AddRef/Release` 内联序列（`m_lpDIDKeyboard[-1]` 读 refcount、`operator delete`）渲染成值对象 `IDirectInputDevice8A v9;`（`GRPinput.cpp:790` 附近），随后赋值/比较/`new` 都按值对象走。
- 判别性探针：
  ```bash
  sed -n '785,833p' pal3/src/GameBase/GRPinput.cpp
  grep -n 'IDirectInputDevice8A v9\|m_lpDIDKeyboard\[-1\]' pal3/src/GameBase/GRPinput.cpp
  ```
  看点：值对象是否只服务 refcount 释放块。
  - 只服务 refcount ⇒ codegen 未识别 COM Release 模式（②）。
  - 存在真实字段访问 ⇒ decomp 真把接口当对象（①，15 点逐改指针/`_BYTE`）。
- 三态：**②需改工具**。改造点 `pipeline/gen/stages/stage5_fixup.py` 增加 COM refcount 内联识别（`T v9 = ptr[-1]; if(!*(_BYTE*)&v9) delete...(v8)` ⇒ `_BYTE v9 = *((_BYTE*)ptr-4)` 保留 delete）；`int`→`int*` 属 ref/地址丢失的另一类。
- 放弃边界：识别需跨两个以上 stage 且 GRPinput 剩余错误 ≤3 时转③（Windows SDK 抽象接口与源码级等价物不可得）。

### 2.3 RoleCamera.cpp（1 条）

- 首错：`C2664: 'SetListenerOrientation' : cannot convert parameter 1 from 'struct gbVec3D *' to 'struct gbVec3D &'` — `pal3/src/Misc/RoleCamera.cpp:174`。
- 机制：decomp 实参是 `(gbVec3D *)&this->m_side.y`（`asm/pal3/decomp/RoleCamera_UpdateAudioListenerint_int_00534cf0.json:24`），签名取引用。`SetListenerOrientation` 已在 `pipeline/gen/tables.py` 的 `_GB_REF_PARAM_FUNCS`（34 项，命中），但 `ref_params.py` 只改写 `*var`/`&var`，未处理 `(T *)&expr` 的显式 cast 指针实参。
- 判别性探针：
  ```bash
  python3 - <<'PY'
  from pipeline.gen.tables import _GB_REF_PARAM_FUNCS as T
  print('SetListenerOrientation' in T)
  PY
  python3 - <<'PY'
  import json
  s=json.load(open('asm/pal3/decomp/RoleCamera_UpdateAudioListenerint_int_00534cf0.json'))['decompiled_c']
  print([l for l in s.splitlines() if 'SetListenerOrientation' in l])
  PY
  ```
  看点：table 命中 + 实参带 `(gbVec3D *)&`。
  - 命中且带 cast ⇒ ref_params 需增加 `(T *)&expr` ⇒ `*(T *)&expr`（②）。
  - 未命中或无 cast ⇒ ①补 table / 改该行实参。
- 三态：**②需改工具**（一处 pattern，通用）；影响面=所有 ref 参数调用点，需全库 probe 对照 C2664 增减。
- 放弃边界：pattern 使其它单元 C2664 增 ⇒ 回退改单行①；都不成立转③（仅 1 条，收益低）。

### 2.4 gbCamera.cpp（1 条）

- 首错：`C2440: 'type cast' : cannot convert from 'struct gbMatrix4' to 'int'` — `pal3/src/Misc/gbCamera.cpp:11`。
- 机制：源码 `result = (int)this->ViewMatrix;`；注解 `ViewMatrix@0x94` 为 `gbMatrix4`（`data/annotations/structs/gbCamera.json:60`），decomp 却按指针/整数判空。`0x94` 是已知成员最后一个，`binary_size=376`，其后无成员约束 ⇒ 布局只由该成员宽度决定。
- 判别性探针：
  ```bash
  # IDA 只读（降级 objdump）：
  objdump -d --start-address=0x4be460 --stop-address=0x4be4c0 original/PAL3.exe | grep -n '94h'
  ```
  看点：`[reg+0x94]` 是 4B `mov eax,[reg+94h]` 还是 64B 矩阵访问/传址。
  - 仅 4B ⇒ 注解类型错（①：`gbMatrix4`→`gbMatrix4 *`，最后成员、binary_size 不变）。
  - 有 64B 访问 ⇒ 注解对，是 codegen cast 错（②）。
- 三态：**①（待探针确认宽度）**；未确认前保持受限，不猜。
- 放弃边界：IDA 与 objdump 两路都读不出宽度 ⇒ 保持受限；连续两轮同探针无判别结果 ⇒ 转③。

### 2.5 CameraCtrl.cpp（11 条）

- 代表错：`C2440 float→float*` — `:236`；`C2664 'sin': float*→double` — `:239`；`C2664 'GetPosition': float→float*` — `:1023`（1068/1185 同型）；`C2440 'unsigned long [5]'→'int *'` — `:2011`；`C2664 'unsigned short *'→'unsigned __int16 *'` — `:2823`（2895 同型）；`void*`→`const char*` — `:3102/3114`。
- 机制：至少三类混在一起。①地址丢失：decomp 是 `RoleSystem::GetPosition(g_pRoleSystem, &pOut[0].x, 0);`（`asm/pal3/decomp/CameraCtrl_UpdateInternalfloat_0041d9a0.json:411`），源码 `:1023` 写成 `GetPosition(pOut[0].x, 0)`，丢了 `&`。②`_DWORD` 映射（同 2.1，`:2011`）。③cast/typedef 名不一致（`unsigned short*` vs `unsigned __int16*`、`void*`→`const char*`）。
- 判别性探针：
  ```bash
  python3 - <<'PY'
  import json
  s=json.load(open('asm/pal3/decomp/CameraCtrl_UpdateInternalfloat_0041d9a0.json'))['decompiled_c']
  print([l.strip() for l in s.splitlines() if 'GetPosition' in l][:2])
  PY
  grep -n 'GetPosition(pOut\[0\].x' pal3/src/Scene/CameraCtrl.cpp
  ```
  看点：decomp 带 `&`、源码缺 `&`。
  - 带 `&` 而源码缺 ⇒ ②地址保留规则（可一次清 1023/1068/1185）。
  - decomp 无 `&` ⇒ ①改 sig_model（`float*`→值参）。
- 三态：**②为主 + ①为辅**。改造点 `stage5_fixup.py` 的指针/引用实参规则；`GetPosition` 的 sig_model 与 `:2011` 数组元素类型单独①。
- 放弃边界：地址规则使其它单元 C2664 净增 ⇒ 回退只做①；剩余 >5 条且两轮无净降 ⇒ 转③。

## 3. 「受限」与「放弃」的边界规则

把一条从受限移到放弃，满足任一即可（写进本文件，后续不再逐轮重议）：

1. 同一个判别性探针连续两次跑不出可区分结果（两路证据互相抵消，且没有新数据源）；
2. 修复需要改两个以上 codegen stage，而该单元错误数 ≤2；
3. 机制依赖 Windows SDK 抽象接口 / CRT 的语义，源码级无等价物；
4. 按设计修完后全链 probe 无净降（错误数不减、S2 单元不增）。

反向（放弃→受限）只在出现新判别探针（IDA 新数据、新 decomp、新 SDK 头）能把「两路都可能」收敛成单路时。

三态分界：改一个注解字段/一行生成码且不改变其它单元 ⇒ ①；需要改 `pipeline/gen` 里被全库复用的表/规则 ⇒ ②；两者都不成立且收益低于成本 ⇒ ③。

## 4. 复现命令

```bash
python3 - <<'PY'
import json
c=json.load(open('data/status/probe_census.json'))
print(c['generated_at'], c['s2']['fail_own'])
names=['Data/PAL_GDB.cpp','GameBase/GRPinput.cpp','Misc/RoleCamera.cpp','Misc/gbCamera.cpp','Scene/CameraCtrl.cpp']
for n in names:
    u=next(x for x in c['s2']['results'] if n in x['file'])
    print(n, u['status'], len(u.get('errors',[])), u['errors'][0])
PY
```

## 5. 零落地与 sha

- 未改 `data/annotations/`、未跑 apply/export/codegen/probe/match、未 commit。
- 本文件行数与 JSON sha 在提交串里给出；JSON 顶层 `entries` 5 条与 `boundary_rule`。
