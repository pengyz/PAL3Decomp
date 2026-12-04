# Hex-Rays 边界机器证据：lvar 类型与 ITP_ASM 行 dump（#413）

> 范围：只读。主函数 `UIFrameWnd::ProcessTimer`（`0x00478880`）与 `UISceneMap::ValidateInput`（`0x00449f70`）；
> 补充 ITP_ASM 样本 `PAL3::Update`（`0x004055d0`）与 SaleUI cast 样本 `SaleUI::LoadState`（`0x0045b7a0`）。
> 工具：idalib 9.1（`original/PAL3.exe.i64`，与管线同一 IDB）。本卡不改注解、不改管线。

## 0. 结论先说

1. **lvar 类型是 IDB 注解的投影，不是 Hex-Rays 自行“猜错”**：主函数参数的 `BOOL`/`unsigned int` 与当前注解一致（§1）。
2. **主函数没有 ITP_ASM 行**（`asm_line_count=0`）；另取 `PAL3::Update` 找到 22 条 `__asm` 行（§2），证明 `__asm` 行会被原样带出、栈变量名是 `var_10`/`pData` 这类 IDA 栈名。
3. **`SaleUI::LoadState` 的 `v7` 是 cast 链产物，不是 IDB 用户局部类型**（§3.3）；`_fix_stale_pointer_lvar` 应**保留但收窄到 cast 形态**，不能靠改 `m_aRoleAttSlots` 注解解决。
4. 机器码读 `al`/有符号比较，指向原源码声明（`char`/`int`），属于注解/源码声明层；Hex-Rays 只是按当前 `BOOL`/`unsigned int` 注解生成。

## 1. 主函数 lvar dump（原文）

数据文件：`data/status/hexrays_boundary/lvar_dump_413.json`（四函数、全部 lvar、全部 pseudocode 行；主函数 53+6 个）。
字段：`name`、`type`、`in_asm`、`is_fake_var`、`width`。

### UIFrameWnd::ProcessTimer (`0x478880`，size=841)

| name | type | in_asm | is_fake_var | width |
|---|---|---|---|---|
| `this` | `UIFrameWnd *` | False | False | 4 |
| `bEnable` | `BOOL` | False | False | 4 |
| `bReset` | `BOOL` | False | False | 4 |
| `nInterval` | `int` | False | False | 4 |
| `nParam` | `int` | False | False | 4 |
| `result` | `BOOL` | False | False | 4 |
| `` | `int` | False | False | 4 |
| `v7` | `unsigned __int32` | False | False | 4 |
| `TickCount` | `DWORD` | False | False | 4 |
| `v9` | `DWORD` | False | False | 4 |
| `v10` | `unsigned __int32` | False | False | 4 |
| `v11` | `char` | False | False | 1 |
| `v12` | `signed __int32` | False | False | 4 |
| `v13` | `signed __int32` | False | False | 4 |
| `v14` | `signed __int32` | False | False | 4 |
| `v15` | `signed __int32` | False | False | 4 |
| `right` | `LONG` | False | False | 4 |
| `v17` | `signed __int32` | False | False | 4 |
| `v18` | `signed __int32` | False | False | 4 |
| `v19` | `LONG` | False | False | 4 |
| `v20` | `LONG` | False | False | 4 |
| `v21` | `LONG` | False | False | 4 |
| `v22` | `LONG` | False | False | 4 |
| `m_pfather` | `UIWnd *` | False | False | 4 |
| `v24` | `LONG` | False | False | 4 |
| `v25` | `LONG` | False | False | 4 |
| `v26` | `signed __int32` | False | False | 4 |
| `v27` | `signed __int32` | False | False | 4 |
| `v28` | `signed __int32` | False | False | 4 |
| `v29` | `signed __int32` | False | False | 4 |
| `top` | `LONG` | False | False | 4 |
| `v31` | `signed __int32` | False | False | 4 |
| `v32` | `signed __int32` | False | False | 4 |
| `v33` | `signed __int32` | False | False | 4 |
| `v34` | `signed __int32` | False | False | 4 |
| `v35` | `signed __int32` | False | False | 4 |
| `bottom` | `LONG` | False | False | 4 |
| `v37` | `signed __int32` | False | False | 4 |
| `Color` | `signed __int32` | False | False | 4 |
| `v39` | `signed __int32` | False | False | 4 |
| `v40` | `signed __int32` | False | False | 4 |
| `left` | `LONG` | False | False | 4 |
| `v42` | `LONG` | False | False | 4 |
| `v43` | `LONG` | False | False | 4 |
| `v44` | `signed __int32` | False | False | 4 |
| `v45` | `signed __int32` | False | False | 4 |
| `v46` | `signed __int32` | False | False | 4 |
| `m_id` | `signed __int32` | False | False | 4 |
| `v48` | `signed __int32` | False | False | 4 |
| `v49` | `signed __int32` | False | False | 4 |
| `v50` | `signed __int32` | False | False | 4 |
| `v51` | `LONG` | False | False | 4 |
| `v52` | `UIWnd *` | False | False | 4 |

### UISceneMap::ValidateInput (`0x449f70`，size=105)

| name | type | in_asm | is_fake_var | width |
|---|---|---|---|---|
| `this` | `UISceneMap *` | False | False | 4 |
| `dwVal` | `unsigned int` | False | False | 4 |
| `result` | `unsigned int` | False | False | 4 |
| `v3` | `char *` | False | False | 4 |
| `v4` | `int` | False | False | 4 |
| `v5` | `int` | False | False | 4 |

## 2. ITP_ASM 行文本 dump

### 2.1 主函数：0 行（如实记录）

```json
"asm_line_count": 0,
"asm_lines": []
```

### 2.2 `PAL3::Update`（`0x004055d0`，size1531）：22 行

来源：`grep -n "__asm" pal3/src/GameBase/PAL3.cpp` 命中行 594/599/631/636/758/763/774/805/814/824/855；反查函数为 `PAL3::Update`。

```text
`0x4055d0`  __asm
`0x4055d0`  __asm { fstp    g_fGameTimer }
`0x4055d0`  __asm
`0x4055d0`  __asm { fstp    g_fTimeScale }
`0x4055d0`  __asm { fld     [esp+28h+dt] }
`0x4055d0`  __asm { fstp    [esp+30h+result]; result }
`0x4055d0`  __asm { fld     [esp+28h+dt]; jumptable 00405676 case 3 }
`0x4055d0`  __asm { fstp    [esp+28h+pData] }
`0x4055d0`  __asm { fld     [esp+28h+dt] }
`0x4055d0`  __asm { fstp    [esp+30h+result]; pData }
`0x4055d0`  __asm
`0x4055d0`  __asm { fstp    g_fFadeAngle }
`0x4055d0`  __asm
`0x4055d0`  __asm { fld     [esp+2Ch+dt] }
`0x4055d0`  __asm { fstp    [esp+30h+result]; result }
`0x4055d0`  __asm
`0x4055d0`  __asm
`0x4055d0`  __asm { fstp    [esp+28h+var_10] }
`0x4055d0`  __asm
`0x4055d0`  __asm
`0x4055d0`  __asm { fld     [esp+2Ch+dt] }
`0x4055d0`  __asm { fstp    [esp+30h+result]; result }
```

> 其中 `[esp+28h+var_10]` 的 `var_10` 是 IDA 栈变量名；`pData`/`result` 是 Hex-Rays 已命名的栈变量。这是“`__asm` 行原样带出”的直接样本。
>
> 计数口径：`PAL3::Update` 共 56 个 lvar，其中 `in_asm()=True` 的只有 14 个（`dt/_AX/_EBP/_ESI/result/resulta/resultb/resultc/pData/pDataa/...`）；`__asm` 行有 22 条。`in_asm` 标记的是“出现在 asm 中的变量”，不是“行数”，两者不要求相等；按真实值写，没有为了对齐 22 而改数。

### 2.3 主函数 pseudocode 首尾（供对照）

```
BOOL __thiscall UIFrameWnd::ProcessTimer(UIFrameWnd *this, BOOL bEnable, BOOL bReset, int nInterval, int nParam)
{
  BOOL result; // eax
  unsigned __int32 v7; // ebp
  DWORD TickCount; // eax
  DWORD v9; // eax
  unsigned __int32 v10; // ecx
  char v11; // bl
... 共 350 行 ...
          return UIWnd::SetRect(v52, &this->m_fontcolor);
        }
      }
    }
    return UIWnd::SetRect(v52, &this->m_fontcolor);
  }
  return result;
}
```

```
unsigned int __thiscall UISceneMap::ValidateInput(UISceneMap *this, unsigned int dwVal)
{
  unsigned int result; // eax
  char *v3; // esi
  int v4; // edx
  int v5; // edi

  result = dwVal;
... 共 26 行 ...
    *((_DWORD *)v3 + 23) = v5;
    return CCBRoleState::CalcSpringForce(
             (CCBRoleState *)this,
             *((_DWORD *)&this->m_compass.m_childs.m_pData + 119 * dwVal),
             v5);
  }
  return result;
}
```

## 3. 「Hex-Rays 文档化边界」与「我们的分层判断」

### 3.1 Hex-Rays 文档化边界（工具事实）

- lvar 类型来自 IDB 类型/注解；`BOOL`、`unsigned int` 是当前 IDB 里的声明类型，dump 原样呈现。
- `ITP_ASM` 是 Hex-Rays 内部 lvar 类型之一，用于内联汇编/无法用 C 表达的指令；它是否出现取决于函数体。`PAL3::Update` 的 22 条 `__asm` 行是实例。
- IDAPython 9.1 的 `lvar_t.in_asm()` 是**方法**（`/home/peng/ida-pro-9.1/python/ida_hexrays.py:4002`），必须调用后取布尔；`is_fake_var` 是属性。本 IDB 没有可直接 dump ITP_ASM 行文本的公开接口，只能从 pseudocode 行文本里找 `__asm` 标记。

### 3.2 `_fix_stale_pointer_lvar` 的收窄判据与现有代码核查

**收窄后的判据**（本卡建议，非本卡改代码）：只处理同时满足

1. 声明是单个 `_DWORD *vN`（或 `unsigned long *`/`ULONG *`）；
2. 唯一赋值右侧是 `.dword[...]` 视图 **或** 显式 `&...` cast；
3. 该变量在函数体内无 `*vN`、`vN->`、`&vN`。

**现有代码是否已满足收窄**（核查命令原文）：

```bash
grep -n "_fix_stale_pointer_lvar" -A20 pipeline/gen/stages/stage5_fixup.py
```

当前实现（`pipeline/gen/stages/stage5_fixup.py:2160-2197`）：

- 只匹配 `(?:unsigned long|_DWORD|ULONG)\s*\*\s*(v\d+)` 声明，已排除 `int **` 等其它指针形；
- 只认 RHS 含 `.dword[`，且用 `\*\s*name` / `name->` / `&name` 三项否定“有指针用法”；
- 结论：**现有代码已满足「单赋值 + `.dword[` 视图 + 无指针解引用」这一半；没有「显式 `&...` cast」分支**。因此“收窄”不需要回退现有逻辑，只需另卡补 cast 分支；不能把它当“已完全满足新判据”。

> 关键反证：`m_aRoleAttSlots` 的 `unsigned char[17504]` 是 A 级（`0x45ACFB rep stosd`、`0x45A868 mov [esi+0x178],ebx`）。它是 17504B 缓冲区，注解不能用指针表达；`v7=(int **)&...` 只能由生成器侧窄规则处理。**不要反过来改 `m_aRoleAttSlots` 为指针。**

### 3.3 我们的分层判断：主函数

- **注解层**：`ProcessTimer` 的 `bEnable/bReset` 为 `BOOL`；`ValidateInput` 的 `dwVal` 为 `unsigned int`。lvar dump 与注解完全一致。
- **机器码层**：truth 中 ProcessTimer 读 `al`，ValidateInput 用有符号 `cmp/jge/jl`；提示原源码更可能是 `char`/`int`。
- **生成器层**：生成侧按 `BOOL`/`unsigned int` 发出 4 字节读写与无符号比较；这是注解投影的下游结果。
- **结论**：本卡没有机器证据支持“ITP_ASM 边界”解释这两处差异；支持的是“注解类型与源码类型不一致”。若要修，应改注解 `BOOL→char`、`unsigned int→int`（另卡落地）。

### 3.4 `_fix_stale_pointer_lvar` 的判定（对 `SaleUI::LoadState`）

`SaleUI::LoadState`（`0x0045b7a0`）中 decomp 原文：

```c
_BYTE *m_aRoleAttSlots; // ebx
int **v7; // edi
...
m_aRoleAttSlots = this->m_aRoleAttSlots;
...
v7 = (int **)&this->m_aRoleAttSlots[15504];
```

相关 lvar dump：

### PAL3::Update (`0x4055d0`)

| name | type | in_asm | is_fake_var | width |
|---|---|---|---|---|
| `this` | `PAL3 *` | True | False | 4 |
| `dt` | `float` | True | False | 4 |
| `v2` | `double` | True | False | 8 |
| `result` | `double` | True | False | 8 |
| `resulta` | `double` | True | False | 8 |
| `resultb` | `double` | True | False | 8 |
| `resultc` | `double` | True | False | 8 |
| `pData` | `float` | True | False | 4 |

### SaleUI::LoadState (`0x45b7a0`)

| name | type | in_asm | is_fake_var | width |
|---|---|---|---|---|
| `this` | `SaleUI *` | True | False | 4 |
| `arg0` | `const void *` | True | False | 4 |
| `m_aRoleAttSlots` | `_BYTE *` | True | False | 4 |
| `v7` | `int **` | True | False | 4 |
| `v16` | `int *` | True | False | 4 |

- `v7`：`type=int **`、`has_user_type=False`、`typed=True`、`defea=0x45b84d`；其赋值右侧是显式 cast `(int **)&this->m_aRoleAttSlots[15504]`。
- `m_aRoleAttSlots`：`type=_BYTE *`、`typed=False`；成员注解是 `unsigned char[17504]`（SaleUI.json `known_members["0x178"]`，A 级：ctor `0x45ACFB rep stosd 0x1118` 清零、`0x45A868 mov [esi+0x178],ebx`）。
- 判定：**没有 IDB 用户局部类型**（`has_user_type=False`）；`int **` 是 Hex-Rays 按 cast 链推出来的。改注解把 `m_aRoleAttSlots` 标成指针会破坏 17504B 缓冲区语义，不是正解。
- 因此：`_fix_stale_pointer_lvar` **保留**，但**收窄到 cast 形态**（RHS 含 `&...` 显式 cast 或 `.dword[...]` 视图形、单赋值、无指针解引用），不按“所有 pointer lvar”处理。
- 该函数当前生成树没有 `#408` 应用（`grep -rn '#408' pal3/src` 0 命中）；本条是“规则该不该留”的机器证据，不是现场 bug。

## 4. 复跑命令

```bash
# 1) lvar + pseudocode + __asm 行 dump（idalib 库模式，无 HTTP 看门狗）
/home/peng/.local/ida-mcp-venv/bin/python /tmp/dump_hexrays_413b.py

# 2) 统计
python3 - <<'PY'
import json
d=json.load(open('data/status/hexrays_boundary/lvar_dump_413.json'))
for n,x in d.items():
    print(n, x['ea'], 'size', x['size'], 'lvars', len(x['lvars']),
          'in_asm', sum(v['in_asm'] for v in x['lvars']),
          'fake', sum(v['is_fake_var'] for v in x['lvars']),
          'asm_lines', x['asm_line_count'])
PY

# 3) ITP_ASM 行文本检索
grep -n '__asm' pal3/src/GameBase/PAL3.cpp | head -20
```

## 5. 写域与 git status 原文

本卡只写：`docs/audit/2026-12-04-hexrays-boundary-evidence.md`、`data/status/hexrays_boundary/lvar_dump_413.json`。

```text
M data/status/adjudication_queue.json
 M pipeline/_logs/loop_apply.log
 M pipeline/_logs/loop_codegen.log
 M pipeline/_logs/loop_export.log
 M pipeline/_logs/loop_probe.log
 M pipeline/gen/stages/stage5_fixup.py
 M thirdparty/ghidra-mcp
 M thirdparty/pal3-redivivus
?? data/status/hexrays_boundary/
?? docs/audit/2026-12-04-asm-diff-batch2.md
?? docs/audit/2026-12-04-hexrays-boundary-evidence.md
```

> 原文中的 `M pipeline/gen/stages/stage5_fixup.py`、`pipeline/_logs/*`、`data/status/adjudication_queue.json`、`thirdparty/*` 都是开工前已存在的并发改动，不是本卡改的；本卡没有 `data/annotations/`、`pipeline/` 的改动。

## 6. 边界

- 主函数只 dump 两个；ITP_ASM 样本只取 `PAL3::Update`，不外推到全库。
- `in_asm()` 是方法调用后的布尔值，与“有 ITP_ASM 行”不是同义词；本卡不据此下结论。
- `SaleUI::LoadState` 当前不在生成树（skip/excluded），只能从 decomp 与 IDB lvar 取证；规则收窄建议需另卡实现。
