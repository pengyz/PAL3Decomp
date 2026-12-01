# codegen 硬编码扫描：按具体名字/地址分支（#269，只读清单）

## 0. 口径

- 范围：任务点名的七个文件 `pipeline/gen/stages/stage4_substitution.py`、`stage5_fixup.py`、`pipeline/gen/ast_transform.py`、`stages/emit_headers.py`、`stages/emit_cpp.py`、`stages/collect.py`、`data.py`。
- 入选判据：分支/查表键是**具体类名、具体函数名或具体 VA**（能指到某一个游戏实体），而非系统类型关键字（`int/DWORD/BOOL`…）或通用语言 token。
- 扫描方法（可复跑）：
```bash
python3 - <<'PY'
import re
files=['pipeline/gen/stages/stage4_substitution.py','pipeline/gen/stages/stage5_fixup.py','pipeline/gen/ast_transform.py','pipeline/gen/stages/emit_headers.py','pipeline/gen/stages/emit_cpp.py','pipeline/gen/stages/collect.py','pipeline/gen/data.py']
addr=re.compile(r'0x00[0-9a-fA-F]{6}\b')
name=re.compile(r"['\"](?:[A-Z][A-Za-z0-9_]{2,}|gb[A-Z]\w+|CCB\w+|UI[A-Z]\w*|C[A-Z][a-zA-Z0-9_]{2,})['\"]")
for f in files:
    for i,l in enumerate(open(f,encoding='utf-8',errors='replace'),1):
        s=l.strip()
        if not s or s.startswith('#'): continue
        n=len(set(name.findall(s)))
        if addr.search(s) or (n>=2 and re.search(r'(\bin\s*[\(\[\{]|==|\.get\(|=)',s)):
            print(f'{f}:{i}: {s[:160]}')
PY
```
- 排除项（不算「具体名字」）：系统类型/关键字白名单（如 `emit_headers.py:1605-1613` 的标量族、`ast_transform.py:626-629/1449-1451/1831-1834`、`stage5_fixup.py:1274/1351 _PTR_ALIAS`、`emit_cpp.py:640/1225-1229`）、Win32/D3DX SDK 类型名集合、`COERCE_*` 指令 token。

## 1. 逐条清单

| # | file:line | 原文（截断） | 分类 | 处置 | 删掉会怎样（依据） |
|---|---|---|---|---|---|
| 1 | `stage4_substitution.py:1643-1652` | `_PTR_DISGUISE_STRIDE4 = {('UIPushButton','CreateWithTextures','p_m_rect'): {'va':'0x00440810','stride':4,...}}` | 按具体类+方法+变量名特化，内嵌 VA | 迁移：搬 `data/annotations/` 数据表（证据已写齐） | 唯一消费点 `:1788`（`grep -c _PTR_DISGUISE_STRIDE4`=2 定义+1 用）；删则该站点查空、不替换，**1 个站点**受影响；无对应单测（建议迁表时补） |
| 2 | `stage4_substitution.py:2341` | `_bo = {('CCBRoleState','TaskMgr_SceneObjParam_SceneObj'): 40}` | 按类+基类名→偏移特化 | 迁移：读 `store` 的类型层次（基类偏移注解） | 传给 `rewrite_base_offset_read`；删则默认空表、该形不再改写。单测 `test_base_offset_form.py:15/28` **自带显式表**，删生产默认值不影响测试 ✓ |
| 3 | `stage4_substitution.py:2276` | `fix_fnptr_qualified_call(result, base_names={'UIWnd','gbRefObject','ObjectInfoBase'})` | 按具体基类名白名单 | 通用化：改从 `store` 的类型层次推「有哪些基类」 | 删则 fn-ptr 限定形族不再识别这三类；`grep -c fix_fnptr_qualified_call pipeline/gen/test_*.py`=8（`test_fnptr_extend.py` 6 处），可先跑测试估影响 |
| 4 | `ast_transform.py:894` | `_WINQAPI_FN_NAMES = ('lstrcatA','lstrcpyA','lstrcmpA','lstrlenA','wsprintfA')` | 按具体 Win32 API 名白名单 | 保留：Win32 导入名是外部事实，不是游戏实体 | 删则 `lstrcpyA` 等 fnptr cast 不补 `__stdcall`（cdecl 清栈错）；`grep -rn _WINQAPI_FN_NAMES`=2（定义+用） |
| 5 | `collect.py:22-70` | `CLASS_DIRS = {'CCBSystem': 'Combat', 'UIRoleSelectDialog': 'UI', ...}`（约 80 个类） | 按具体类名→目录映射 | 保留（架构路由）：它是「类归属目录」的唯一来源，迁注解需先建目录字段；本轮不动 | 删则类落 fallback 目录；`grep -c CLASS_DIRS`=1 定义，无单测；属产品结构选择，建议另卡迁移 |
| 6 | `data.py:554-559` | `if _short not in ('Destroy','Create',...,'CCBAI','MoveWindow'):` | 通用短名 + **2 个具体类名**（`CCBAI`/`MoveWindow`）混装 | 拆：`CCBAI`/`MoveWindow` 两条从短名表移出、单独注理由 | 删/改只影响 thunk 短名注册的排除；`grep -rn "'CCBAI'.*'MoveWindow'"` 1 处；属「名字白名单+特例」混装，建议通用化时拆开 |
| 7 | `data.py:349-354` | `self.game_classes.update(['gbVec3D','gbVec2D',...,'basic_string'])` | 具体引擎类型名单 | 保留：类型分类基线（与 `CLASS_DIRS` 同性质） | 删则这些类型不判游戏类、可能走系统类型分支；`grep -c "game_classes.update"`=1 |
| 8 | `emit_headers.py:38-40` | `_MACRO_CONFLICT_NAMES = {'CreateDialog','CreateWindow',...,'DefWindowProc'}` | 按具体 Win32 API 名集合 | 保留：宏冲突名单由 SDK 头决定 | 删则这些函数名在宏/成员冲突检测里失明；`grep -c _MACRO_CONFLICT_NAMES`=2 |
| 9 | `emit_headers.py:2261-2264` | `_D3DX_TYPES = {'D3DXVECTOR2',...}` | SDK 类型集合 | 保留：D3DX 头事实 | 删则 D3DX 类型被当游戏类前向声明、按值成员缺定义；`grep -c _D3DX_TYPES`=3（定义+2 用） |
| 10 | `stage4_substitution.py:128`、`emit_cpp.py:345` | `if va in (0x01010101, 0x00FFFFFF, 0x01234567):` | **哨兵值**，非具体 VA | 保留：通用占位哨兵 | 删则该类哨兵不被识别、可能当有效地址；无单测，属通用常量 |
| 11 | `stage4_substitution.py:1646` | `'va': '0x00440810'` | 单站点 VA，嵌在 #1 表内 | 随 #1 一起迁数据表 | 同 #1（同一站点，不重复计） |

## 2. 汇总

- **可立即清理：0 处**。本清单里没有「纯调试/死分支」可按名字直接删的项。
- **需 Human/架构拍板：3 处** —— #1（STRIDE4 表迁注解数据）、#2（`_bo` 表改从类型层次推）、#3（`base_names` 白名单通用化）；#6 的 `CCBAI/MoveWindow` 两特例建议并入同批。
- **建议保留：7 处** —— #4/#5/#7/#8/#9/#10（+ #6 的其余通用短名）。保留理由统一是「外部 SDK/系统事实」或「产品目录路由」，不是可推导的游戏实体分支。
- 附：本清单未覆盖 `reattrib.py ROUTED_BATCH0_NAMES`、`textutil.py _GLUE_NAMES`（不在任务点名七文件内，另行评估）。

## 3. 边界

只读：仅新增本 doc；未改任何代码/注解，未跑 apply/export/codegen/probe/match。行号以当前盘上文件为准（mtime 见 `ls -l` 各文件）。
