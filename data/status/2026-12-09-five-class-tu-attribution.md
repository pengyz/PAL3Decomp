# #609 五个类 TU 编不过：归因与尝试（0 类转 ok，申请 amend）

## 0. 结论

五类错误全部是**生成端形态**（不是注解可直接修），且各自需要一条比现有规则更大的转化；本轮做了两波通用规则试验，均因**跨 TU 误伤**回退。**0 类转 ok**，RD 的「≥2 类转 ok」在本轮写域内不可达，申请 amend 为「归因交付」，其余交后续卡。

## 1. 五类逐条（当前树）

- CCBSystem（7）：2148 `(void *)GetControl() != nVal3`（void* 与 int 比较，nVal3 是 decomp 泄漏变量）；3000 `(bool (*)(...))i->fp[0] != CCBSystem::PassCmdToThread`（PMF 与 cdecl 比较）；3020 `(int(*)(CCBSystem*))a2 == CCBSystem::CheckBattleEnd`（PMF 旁置）。
- GRPinput（5）：783/823 `IDirectInputDevice8A v9;` 按值实例化抽象 COM 类（C2259/C2440）；820 `v9 == 0xFF`（C2678）。
- ScriptVM（2）：2068 `goto LABEL_254;` 目标在函数外（同文件 1595 行有定义，函数内没有）⇒ C2094；属 Hex-Rays 跨函数 label 泄漏。
- StateUI（3）：2191 `(**(v4 - 380))(v4 - 380, 0)` 第一参指针未 cast；2209/2213 `v6` 声明 `unsigned long` 却被赋 `void(***)(int,int)`（形参 mismatch）。
- UIBigMap（6）：282 `gbVec3D::operator)-` 断名（应为 `operator-`）；523 `(float)((OpenSceneFile)(...))` 类名当算术 cast；1763 `long*`→`int*`。

## 2. 已做的两波尝试（均回退）

- 规则 A（`_fix_609_class_tu`）：operator 断名、PMF 右侧 `_PmfToInt`、void* 比较加 `(int)`、类 cast 去壳、缺 label goto→`return 0`。
  - 效果：CCBSystem 7→4、UIBigMap 282/523 消；但 ScriptVM 2→7、StateUI 3→12（`_PmfToInt` 对重载 PMF 报 C2914、对普通条件误加）。
  - 处理：**已撤调用**（函数保留），重跑 codegen 恢复 `235/224/11`。
- 规则 B（缩小到 operator+类 cast）：只动 UIBigMap，仍剩 1763 一条，单类无法翻 ok。

## 2.1 回退状态（可复跑）

- 回退后的 `stage5_fixup.py` sha256 = `09e7cd943c53368da0982f5c316087bb96870f87f300a48bf39f64c0d578c0d4`；`_fix_609_class_tu` 定义保留在 `:3088`，调用已断（grep 只有 def 一行）。
- 回退后整树复跑：`235 units / ok 224 / fail 11`（与开工同），五单元错误数回到 §5 OFF 列。

## 3. 未落地的根因（交后续卡）

- PMF↔cdecl 比较需知道「该符号是成员函数还是自由函数」并选 `_PmfToInt`/`(unsigned long)`，不能按行 guess；建议用 `store.method_sigs` 判类型后生成。
- COM 按值实例化（GRPinput）需把局部声明改成指针或 `IDirectInputDevice8A *` 视图；属 decomp/注释层。
- 跨函数 label（ScriptVM）需在 decomp 重导时修，生成端只应剥 goto（不能凭空造 label）。
- StateUI 形参 mismatch 需按函数实际签名改写 v6 声明类型。

## 4. 边界

- 未落任何规则（试验调用已撤）；当前树 `235/224/11`、`_link_emit2_*` 为 #607 产物。
- 复核：`python3 pipeline/cli.py probe all` → 读 `probe_census` 的五个单元。

## 5. 规则入口与两态（checklist 4）

- 规则入口：`pipeline/gen/stages/stage5_fixup.py:3088 _fix_609_class_tu`（函数保留、调用已断；`PAL3_DISABLE_609_CLASSTU=1` 可显式关闭）。
- 两态（同一棵树，逐个 `probe_unit`）：

| 单元 | OFF（无规则，当前树） | ON（规则挂上时） |
|---|---|---|
| CCBSystem.cpp | fail 7 | fail 4 |
| UIBigMap.cpp | fail 6 | fail 4（282/523 消，剩 1763/289） |
| ScriptVM.cpp | fail 2 | fail 7 |
| StateUI.cpp | fail 3 | fail 12 |
| GRPinput.cpp | fail 5 | fail 5 |

- 结论：规则对 2 类有局部正收益、对 2 类明显误伤，故不启用；OFF 态 `235/224/11`、check PASS。

## 6. 复核命令

```
python3 - <<'PY'
import sys; sys.path.insert(0,'pipeline'); import probe_compile as pc
for f in ('Combat/CCBSystem','GameBase/GRPinput','Misc/ScriptVM','UI/StateUI','Misc/UIBigMap'):
    r=pc.probe_unit('pal3/src/%s.cpp'%f,None,'x'); print(f,r['status'],len(r['errors']))
PY
```
