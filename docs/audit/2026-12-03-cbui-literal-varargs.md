# #207 CCBUIPanel 字面量地址 / UIPushButton varargs 整改（读数待树恢复）

> 任务：`tsk_01M8NKEP8WJ8EPHAM40TNB`（#207，lead 裁定 A′：① + ② 本卡做，③ 另开卡；后按 C 口径交）。
> 零落地之外的两处改动：`data/annotations/globals.json`（新增两条字面量地址的全局视图）、
> `pipeline/gen/stages/emit_cpp.py`（varargs 自由函数按 `...` 发射）。
> 本卡**没有**改 `_read_init_value`（归 #209），**没有**改 `pipeline/gen/stages/emit_headers.py` 的其它逻辑。

## 1. ① CCBUIPanel 4 条：字面量地址 → 全局视图

### 1.1 二进制证据

```
0x004545d4  mov  eax, 0x56b220          ; 表基址（不是单个 DWORD）
0x004545d9  cmp  edx, [eax]             ; 以 [eax] 读首元素
0x004545e1  cmp  eax, 0x56b22c          ; 表尾（3 * 4 = 12 字节之后）
```

`0x56b220..0x56b22c` 是一张 **3 个 DWORD 的表**（值 `0xC2,0xC3,0xC4`，即 194/195/196），
不是单独一个字面量；`0x56b22c` 是紧随其后的跳过登记地址（`&off_56B22C` 取址形态）。

### 1.2 病灶

- `0x56b220` 被 IDA 标为 `skip(rdata:compiler_generated)`，且 `literal_pool.json` 里有
  `"0x0056b220": {"type": "DWORD", ...}` ⇒ `stage4_substitution.py:_try_literal_replacement()`
  把 `*(DWORD*)0x56b220` 内联成 `0xC2` ⇒ 生成源码出现 `(int)0xC2` 赋给 `const int *` 的 3 条
  C2440；`&off_56B22C` 因地址未登记为可寻址全局 ⇒ C2065。
- `_try_literal_address()` 只处理 `dword_/byte_/word_/off_/flt_/unk_/stru_/asc_` 前缀且在
  `skip_globals` 里的名字；此前 `off_56B22C` 未登记。

### 1.3 改法（本卡落地）

`data/annotations/globals.json` 文本插入两条（+10 行，不动其它条目）：

| 地址 | name | type | source |
|---|---|---|---|
| `0x0056b220` | `g_CBUICommandIdTable` | `int[3]` | `0x4545d4/0x4545d9/0x4545e1` 三指令（表基址/首元素/表尾） |
| `0x0056b22c` | `off_56B22C` | `skip` | 紧随表尾的取址目标；`&off_56B22C` 需走 `_try_literal_address` |

同时从 `literal_pool.json` 删除这两个地址的自动条目（否则
`check_annotations.py` 报 `POOL-GLOBAL-MUTEX: 字面量同时存在于 literal_pool 与 globals`）。

### 1.4 生成侧证据

```
$ grep -n "g_CBUICommandIdTable" pal3/src/globals.cpp
13:int g_CBUICommandIdTable[3] = {194};
```

> 说明：`_read_init_value()` 目前仍只读元素 0（首元素 194），其余元素零填充；
> 按 `[N]` 读满 `.data` 属 #209（本卡按 lead 口径未改该函数）。

## 2. ② UIPushButton 4 条：varargs 自由函数声明

### 2.1 二进制证据

```
0x00540b20  ...        ; 函数体
0x00540b1c  ret        ; 无栈清理 ⇒ cdecl
0x00540b3b  mov  eax, [esp+0x38]   ; 读第 13 个参数
0x00540b4d  mov  eax, [esp+0x44]   ; 读第 15 个参数
```

### 2.2 病灶

`functions.json` 中 `0x00540B20` 的 `sig_model = {return:void, cc:cdecl, params:[], varargs:true}`，
但 `emit_cpp.py` 的 `_emit_free_functions_header()` 没有消费 `varargs`，生成
`void UIInitSystem(void);` ⇒ 4 条 C2660（不收 5 个参数）。

### 2.3 改法

`pipeline/gen/stages/emit_cpp.py` 新增 21 行：读 `functions.json` 中
`varargs == true` 且 `params` 为空的函数名集合，发射时把 `(void)` 换成 `(...)`
（与头文件声明一致；不影响非 varargs 函数）。

### 2.4 生成侧证据

```
$ grep -n "UIInitSystem" pal3/src/free_functions.h
219:void UIInitSystem(...);
```

## 3. 读数（树 P0 前后对照）

`#214` 修树前两次读数（不得算作本卡退化）：

| 项 | 16:32（复用他人树） | 16:36（自跑 codegen） |
|---|---|---|
| probe | `229 / ok 0 / fail_own 61 / 总错 883` | `229 / ok 0 / fail_own 61 / 总错 2264` |
| 三单元 | 全 fail，首错 `Misc/gbVFileSystem.h:8 C2011` | 7/9/7 条，首错 `Misc/UIButton.h:27 C2146/C2501` |

病灶（lead 实读定位、`#214` 修）：`gbVFileSystem.h` 第 5/6 行 include 重复 + 第 8 行重复定义 class；`UIButton.h` 类内枚举被写成扁平名 `UIButton_UIBUTTON_STATE`（`emit_headers.py:3121` 的 `_flat` 重写 + `0e0e68c55`/`cf395fbb8` 迁移冲突）。

**`#214` 后（17:19，持锁 `codegen all --skip-probe → probe all → match`）**：

| 项 | 读数 |
|---|---|
| census | `229 / ok 168 / fail_own 61 / 总错误 509`（`generated_at` 由脚本写空，文件 mtime `17:19:32`） |
| 三单元 | `CCBUIPanel.cpp ok 0`、`UIPushButton.cpp ok 0`、`UIScenePanel.cpp ok 0`（`errors=[]`） |
| match | `previous 207 -> current 217`、semantic `12 -> 13`、population `1273/1389 -> 1346/1459`、`rebaseline null`、LOST **0** |
| check | `0 new errors + 22 frozen(advisory), 113 warnings — PASS` |

对照验收线：`ok ≥ 166` ✓（168）、总错误 `≤ 560` ✓（509）、`L1 ≥ 198` ✓（217）、8 条 LOST 全部回到比对（LOST 0）✓。

## 2.1 ③ UIScenePanel 2 条：证据与「不改」结论

`UIScenePanel.cpp` L1061（`C2440`/`C2227`）来自一处被 Hex-Rays 判成 `double` 的实参：

```
0x0044df23  cmp dword ptr [eax+0x1fd38], ebx
0x0044df2b  mov ecx, [eax+0x1fd30]
0x0044df31  push ecx
0x0044df32  call 0x00456200
```

- 调用点 `0x456200` 为 cdecl、单参（`push ecx` 后直接 `call`），`skip_functions.json` 里登记名是
  `TaskBookUI::_todo_456200`（名字本身无语义，属待正名对象）。
- 位面 `v35` 在反编译里是 `double`，但调用点只传 4 字节 ⇒ **不能据此把参数类型定成 `double`**；
  也不足以把它改成某个指针类型（无类内 `this` 访问、无返回值使用）。
- 结论：**缺证据，保持原样**，不在本卡改写 `skip_functions.json` 或 `TaskBookUI` 方法名；
  按 lead 裁定转 ③ 独立卡（含 `0x456200` 的语义命名）。

## 4. 本卡 gate（可跑的那部分）

```
$ python3 pipeline/check_annotations.py
0 new errors + 22 frozen(advisory), 114 warnings — PASS
```

（删除 `literal_pool` 两条（`0x0056b220`/`0x0056b22c`）后由 `2 new` 转 `0 new`；第三条 `0x0056b3c8` **未删**、`grep -c 56b3c8` = 1；已 `json.load` 校验文件合法。）

改动面：`git diff --stat` = `globals.json +10`、`emit_cpp.py +21`、
`literal_pool.json -10`；未改 `pal3/src`（生成物）、未改 `s4_baseline`。

## 5. 树恢复后的复跑链

```bash
python3 pipeline/cli.py codegen all --skip-probe   # 预期 rc=0（当前会因 compile_regression 陈旧基线 rc=1）
python3 pipeline/cli.py probe all
python3 pipeline/cli.py match
python3 - <<'EOF'
import json; s=json.load(open('data/status/probe_census.json'))['s2']
print(s['total'], s['ok'], s['fail_own'], sum(len(r['errors']) for r in s['results']))
EOF
```

验收口径（lead 裁）：check `0 new + 22 frozen`、census `ok ≥ 163`、总错误不增（536 起）、
match `L1 ≥ 198` 且 8 条 LOST 至少回 7。

## 6. 已知缺口（不在本卡）

- 数组元素值只发首元素（`= {194}`）⇒ #209 按 `[N]` 读 `.data`。
- `TaskBookUI::_todo_456200` 的 double 参数（UIScenePanel 2 条）⇒ lead 裁另开卡（③）。
- 生成树 P0（枚举头、gbVFileSystem 重复定义）⇒ #214。
