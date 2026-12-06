# C2440 注解侧成因落地与生成器交接

- 开工 census `2026-12-06T08:45:53`：229/195/116，C2440 **26 条**（卡面 25 是更早快照，新增 PalScriptMgr.cpp:359）。
- 收盘 census `2026-12-06T09:12:10`：**229/196/108**，C2440 **24 条**；ok 由 195→196、sum 116→108（下降含并发修复，本卡只认 gbBink 一处）。
- check `0 new errors + 17 frozen(advisory), 44 warnings — PASS`（apply/export 后）。
- 本卡只改 `data/annotations/structs/gbBinkVideo.json` 一行；`binary_size=1835912`、known_members offset 零变化。

## 1. 注解侧落地（1 条）

| 类/方法 | 地址 | 改前 | 改后 | 二进制证据 | 等级 |
|---|---|---|---|---|---|
| `gbBinkVideo::Method` | 0x0053F4C0 | `sig_model.return = "_DWORD *"` | `"gbBinkVideo*"` | 函数体 `mov eax,ecx; ret`（EAX=this），不返回 `_DWORD*`；原返回型只是 mangle `?Method@gbBinkVideo@@QAEPAV_DWORD@@PAV3@@Z` 的声明，和体不一致 | A |

- 对应错误：`Misc/gbBinkVideo.cpp:2620 C2440 'return' : cannot convert from 'class gbBinkVideo *const' to 'unsigned long *'`；改后该条消失。
- 为何不是生成器：生成器只是忠实发射 `return this;`；错在注解把 ABI 声明写成 `_DWORD*`，与二进制体返回 this 矛盾。指针返回 ABI 不变（EAX），无布局变化。
- diff：`git diff --stat data/annotations/structs/gbBinkVideo.json` = `1 file changed, 1 insertion(+), 1 deletion(-)`。

## 2. 其余 23 条（生成器/局部类型/写域外）

| # | 单元:行 | 左值/上下文 | 右值 | 归类 | 去向 |
|---|---|---|---|---|---|
| 1 | Combat/CCBStage.cpp:5247 | `v30` 成员函数指针 | `&CCBStage::Proc...` unsigned long | 生成器：局部函数指针类型 | 生成器线 |
| 2 | Combat/CCBStage.cpp:5249 | `v30` 转 int | 成员函数指针 | 同上 | 生成器线 |
| 3 | Combat/CCBStage.cpp:7903 | gbVec3D 回调 | 空类型 cast | decomp 回调类型 | 生成器线 |
| 4 | Combat/CCBStage.cpp:8302 | `nEffLinker` 成员指针 | cdecl 函数指针 | 生成器局部转换 | 生成器线（#499 已记） |
| 5 | Combat/CCBStageScene.cpp:1684 | `v23[0]` unsigned long | `pszRoleDir` char* | decomp 局部数组类型 | 生成器线 |
| 6 | Effect/CEffModel.cpp:116 | return void* | ctor 调用 CEffModel | 生成器缺 (void*)cast | 生成器线（#430 已记） |
| 7 | GameBase/GRPinput.cpp:823 | IDirectInputDevice8A | int cast | SDK 类型/decomp | 生成器/SDK |
| 8 | GameBase/PAL3.cpp:2442 | `*(v3-2)` char | pNewBuffer | decomp 局部 char* 缓冲指针 | 生成器线 |
| 9 | GameBase/SoundContext.cpp:39 | `this[431]` SoundContext | PAL_GDB* | **注解误归属候选 B**：SoundContext size=4 的假壳，方法 max_offset>1700 | 注解审计另卡 |
| 10 | GameBase/SoundContext.cpp:42 | `this[432]` SoundContext | SkillUI* | 同上 | 注解审计另卡 |
| 11 | Misc/RoleAtt.cpp:113 | 函数指针数组 | 带 RoleAtt* 的签名 | decomp 函数指针类型 | 生成器线 |
| 12 | Misc/UIBigMap.cpp:282 | gbVec3D 回调 | 空类型 cast | decomp 回调类型 | 生成器线 |
| 13 | Misc/UIBigMap.cpp:576 | `(OpenSceneFile)v16` | gbSound3DNode* | 生成器：类值/指针混用 | 生成器线 |
| 14 | Misc/UIBigMap.cpp:725 | `(OpenSceneFile)v33` | unsigned long* | 同上 | 生成器线 |
| 15 | Misc/UIGameFrm.cpp:723 | `i` unsigned long* | char* 首地址 | decomp 局部指针类型 | 生成器线 |
| 16 | Misc/gbBinkVideo.cpp:1420 | unsigned long | BinkClose void | SDK void 原型/生成器 cast | 生成器/SDK |
| 17 | Role/RoleSystem.cpp:7178 | `pnVal` int* | `(int**)v15` | decomp 局部/参数指针级 | 生成器线 |
| 18 | Scene/CameraCtrl.cpp:236 | `v7` float* | float 表达式 | decomp 寄存器错型 | 生成器线 |
| 19 | Scene/CameraCtrl.cpp:237 | `m_fFOV` float | v7 float* | 同上 | 生成器线 |
| 20 | Script/PalScript.cpp:5835 | int cast | inline union 值 | inline union 值 cast | 生成器线（#434 域） |
| 21 | UI/PropUI.cpp:1424 | `v24+68` 写 | char* m_pData | decomp 局部类型 | 生成器线 |
| 22 | UI/StateUI.cpp:2209 | 函数指针类型 | 参数 unsigned long/int 差 | decomp 函数指针签名 | 生成器线 |
| 23 | free_functions.cpp:1555 | `v15` void** | g_pScriptObjArray void* | 全局注解类型（globals 域） | globals 另卡 |
| 24 | free_functions.cpp:9333 | PAL3* cast | g_CurrentTime double | 全局类型/生成器 cast | globals/生成器 |

- 另 2 条开工时存在、收盘消失（非本卡注解改动）：PalScriptMgr.cpp:359 签名语法错（generator 输出损坏，apply/export+regen 后消失）、gbBinkVideo.cpp:2620（本卡落地）。
- 因此 C2440 26→24：本卡 1，外部/并发 1。

## 3. 生成器交接清单

1. 局部函数指针/成员函数指针类型（#1–4、11、22）。
2. decomp 回调/局部变量指针级别（#3、5、8、12、15、17–19、21）。
3. 类值/指针混用与缺 cast（#6、13、14、16）。
4. SDK 类型（#7 IDirectInputDevice8A、#16 BinkClose）。
5. inline union 值转换（#20）。
6. globals 域（#23、#24）——不在本卡写域。

## 4. 门禁

- `sum` 116→108（≤114）；`ok` 195→196（≥195）；ok→fail 0（两态 ok 单元集合未减少）。
- `check` 收盘 `0 new errors + 17 frozen(advisory), 44 warnings — PASS`。
- `git diff --stat data/annotations/structs/gbBinkVideo.json`：1/1，`binary_size` 1835912 未变，known_members 未动。

## 5. 复跑

```
python3 tools/run_apply_export_idalib.py
python3 pipeline/cli.py codegen all --skip-probe
python3 pipeline/probe_compile.py all
python3 - <<'PY'
import json
c=json.load(open('data/status/probe_census.json'))
print(c['generated_at'], c['s2']['ok'], sum(len(r['errors']) for r in c['s2']['results']))
print('C2440',sum(1 for r in c['s2']['results'] for e in r['errors'] if e['code']=='C2440'))
PY
python3 pipeline/cli.py check
```
