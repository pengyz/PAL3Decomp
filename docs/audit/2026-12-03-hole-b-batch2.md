# B 类洞第 2 批：按字节降序第 31–60 名三桶判定

日期：2026-12-03
卡片：#350；写域：`data/annotations/structs/`、本文件。
结论：30 处候选中 24 处在自身类的函数里 0 访问（真填充），5 处可证类型（已落地），1 处是虚调用误命中（剔除）；同字节档并列的 2 处（76B/68B）也各有真实访问，一并落地。共落地 5 处，gap 声明字节下降 368B；未达卡片“≥8”是因为其余候选没有可证的成员/类型，不是选择性跳过。

## 0 基线

- 开工时 `pgrep -af 'cli.py (codegen|probe)'` 无输出（除 #349 在途修改 `pipeline/gen/stages/stage5_fixup.py`，非本卡写域）。
- 候选来源：当前生成头 `pal3/src/**/*.h` 中 `char _gap_/_tail_[N]; // +0x...` 声明，按 N 降序、排除 `_ns_udts`/`_inline_*` 合成重复后的第 31–60 名。
- 卡片给的基线 gap 声明 140,228B / 1,161 条（来源 `docs/audit/2026-12-03-pipeline-window-discipline.md` §4）。
- **口径命令（原样）**：`python3 tools/measure_gap_decls.py`。该脚本固定：glob `pal3/src/**/*.h`；`_gap_` 与 `_tail_` 分开统计；卡片基线只取输出的 `_gap_` 行（不含 `_tail_`）。07:49 窗口读数 = `_gap_ 140228 B / 1161 条`；本卡收尾读数 = `_gap_ 140225 B / 1163 条`。
- **同命令前后差**：全树 −3B / +2 条。这个差**不是**本卡的 −368B：07:49 之后 #341/#343/#349 也改过其它类的声明。本卡可归因的是三文件五条声明（80+72+72+76+68=368B）消失，三文件类内声明清单的 diff 是本卡证据；全树差值与其他任务贡献（+365B / −3 条）在 #351 建基线时以**当前** 140225/1163 为准。
- 落地前 census：`2026-12-03T11:43:59` 之前最近一次干净读数 229 / 182 / 47 / sum 451（窗口纪律文档）；apply/export RC=0；codegen 229 cpp；`probe all` 落地后见 §3。

## 1 三十处三桶判定

访问计数方法（rev6 已覆盖 ctor/dtor）：读 `asm/pal3/function_identity.json` 的 **全部 3513 条函数行**建 `[va,va+size) -> ann_class` 区间（不是只读 decomp 条目；ctor/dtor 也在内），再逐行扫 `data/status/_disasm_cache.txt`，凡内存操作数含精确位移 `0xOFF`、基址非 esp 的存取都计；命中行必须落在该类的 identity 函数区间内。`[esp+...]` 不计。

### 1.1 对 lead 质疑的核对（PalScript 0x5B8）

lead 给出的 9 处 `[esi+0x5b8]` 确实存在，但它们所在函数 `0x00412e60–0x00413006` 的 identity 行是 `ann_class=RoleSystem`，不是 PalScript；`RoleSystem` 在该偏移已有成员 `m_nRetryCount`（§1 第 31 行讲的是 `PalScript` 类内的 0x5B8，两者只是同偏移不同类）。PalScript 自己的 ctor `0x0043a160–0x0043a1ca` 只写 `+0x48/+0x90/+0x94/+0x9c`，不写 `+0x5B8`。因此该条仍判 `real_padding`，但接受方法学要求：本轮已把 identity 全部函数（含 ctor/dtor）纳入区间，24 条重新扫后仍为 0 访问。

精确位移 `0x5B8` 在全量反汇编共 9 处，按函数 identity 归属：`RoleSystem` 7 处、`UIManager` 1 处、`UICoverFrm` 1 处，**PalScript 0 处**。`screen_hole_writes.py` 的 168 是「扫描区间 0x5B8..0x5FB 内任意位移命中、不做类归属」的宽口径，会把 RoleSystem/UIManager/UICoverFrm 的命中都算进来；本卡的三桶是类归属口径，两者不能混。关键对照：`0x412e60` 的 identity 行为 `ann_class=RoleSystem`，`RoleSystem.json` 已在该偏移有 `0x5b4 m_nMoveRole`、`0x5b8 m_nRetryCount`，构造器写的是本类成员；PalScript 自己的 ctor `0x0043a160–0x0043a1ca` 仅写 `+0x48/+0x90/+0x94/+0x9C`，不含 `+0x5B8`。

### 1.2 三桶统计（类归属口径）

| 桶 | 条目 | 声明字节 |
|---|---|---|
| real_padding（identity 全函数含 ctor/dtor，类内 0 访问） | 24 | 1,880 |
| type_error（已落地） | 5 | 368 |
| 剔除（跨类虚调用误命中） | 1 | 68 |
| hidden_member_ctor_init | 0 | 0 |

`0x5B8..0x5FB` 其余 88B 的判定依据：在本类（PalScript）identity 函数内没有任何精确位移命中；上面 9 处命中全属别的类，不构成本区间访问证据。

| # | 类 | 偏移 | 声明字节 | 类内访问 | 判定 |
|---|---|---|---|---|---|
| 31 | PalScript | 0x5B8 | 92 | 0 | 真填充：类内 0 访问 |
| 32 | PalScriptMgr | 0xC78 | 88 | 0 | 真填充：类内 0 访问 |
| 33 | PalScriptMgr | 0x424 | 88 | 0 | 真填充：类内 0 访问 |
| 34 | PAL3 | 0xE8 | 88 | 0 | 真填充：类内 0 访问 |
| 35 | NPC | 0x88 | 88 | 0 | 真填充：类内 0 访问 |
| 36 | tagRoleActionState | 0x289 | 83 | 0 | 真填充：类内 0 访问 |
| 37 | UIGameFrm | 0x6E1C | 80 | 0 | 真填充：类内 0 访问 |
| 38 | RoleStatePanel | 0x2AE00 | 80 | 0 | 真填充：类内 0 访问 |
| 39 | PropUI | 0x55A0 | 80 | 0 | 真填充：类内 0 访问 |
| 40 | PropUI | 0x3654 | 80 | 0 | 真填充：类内 0 访问 |
| 41 | PalScriptMgr | 0x784 | 80 | 0 | 真填充：类内 0 访问 |
| 42 | Comp_DonateUI | 0x74E8 | 80 | 0 | 真填充：类内 0 访问 |
| 43 | Comp_DonateUI | 0x696C | 80 | 0 | 真填充：类内 0 访问 |
| 44 | CCBItemWindow | 0x6C | 80 | 4 | 类型错误：指针（0x51a8cc 取值+虚调用） |
| 45 | CCBAIWindow | 0x80 | 80 | 0 | 真填充：类内 0 访问 |
| 46 | tagRoleSystemData | 0x68 | 76 | 0 | 真填充：类内 0 访问 |
| 47 | ScriptSystem | 0x570 | 76 | 0 | 真填充：类内 0 访问 |
| 48 | PropUI | 0x440 | 76 | 0 | 真填充：类内 0 访问 |
| 49 | PalScriptMgr | 0x1B18 | 76 | 0 | 真填充：类内 0 访问 |
| 50 | tagRoleActionState | 0x198 | 72 | 0 | 真填充：类内 0 访问 |
| 51 | tagCombatTimerState | 0xC | 72 | 0 | 真填充：类内 0 访问 |
| 52 | ScreenEffectNode | 0x5C | 72 | 7 | 类型错误：int（0x4b734a cmp 0x113） |
| 53 | CCBControlWindow | 0x7C | 72 | 3 | 类型错误：int（写站 0x51ac02） |
| 54 | UIScenePanel | 0x71 | 71 | 0 | 真填充：类内 0 访问 |
| 55 | CCBAI | 0xE09 | 71 | 0 | 真填充：类内 0 访问 |
| 56 | CCBAI | 0xD69 | 71 | 0 | 真填充：类内 0 访问 |
| 57 | GeomNode | 0x18 | 68 | 4 | 剔除：命中为 [edx+0x18] 虚调用，不是 this+0x18 |
| 58 | CUtil | 0x11C | 68 | 0 | 真填充：类内 0 访问 |
| 59 | tagRoleActionState | 0x244 | 64 | 0 | 真填充：类内 0 访问 |
| 60 | UIScenePanel | 0x2C30 | 64 | 0 | 真填充：类内 0 访问 |

## 2 三处落地证据

### 2.1 CCBControlWindow +0x7C（80B → int）

```
0x51abea: 8b 4e 48              mov    ecx,DWORD PTR [esi+0x48]
0x51abf3: e8 c8 7b f2 ff        call   0x4427c0
0x51abf8: 8b 4c be 4c           mov    ecx,DWORD PTR [esi+edi*4+0x4c]   ; m_CurCtrl[edi]
0x51abfc: 6a 01                 push   0x1
0x51abfe: 8b 11                 mov    edx,DWORD PTR [ecx]
0x51ac00: ff 12                 call   DWORD PTR [edx]                 ; 释放/隐藏
0x51ac02: 89 7e 7c              mov    DWORD PTR [esi+0x7c],edi         ; 当前索引
```

落地：`m_nCurCtrlIndex` / int / offset 124 / evidence A；name_note 见 JSON。

### 2.2 CCBItemWindow +0x6C（80B → UIButton *）

```
0x51a8cc: 8b 4e 6c              mov    ecx,DWORD PTR [esi+0x6c]
0x51a8cf: 3b cd                 cmp    ecx,ebp
0x51a8d1: 74 0a                 je     0x51a8dd
0x51a8d3: 8b 11                 mov    edx,DWORD PTR [ecx]
0x51a8d5: 6a 01                 push   0x1
0x51a8d7: ff 52 14              call   DWORD PTR [edx+0x14]            ; 虚槽
...
0x51b1f2: 89 41 6c              mov    DWORD PTR [ecx+0x6c],eax       ; ctor 写 0
```

落地：`m_unk_0x6c` / `UIButton *` / evidence B（类型 A，槽位语义不足定名）。

### 2.3 ScreenEffectNode +0x5C（72B → int）

```
0x4b72f3: 89 46 5c              mov    DWORD PTR [esi+0x5c],eax
0x4b734a: 81 7e 5c 13 01 00 00  cmp    DWORD PTR [esi+0x5c],0x113
0x4b7377: 8b 4e 5c              mov    ecx,DWORD PTR [esi+0x5c]
0x4b7410: 8b 46 5c              mov    eax,DWORD PTR [esi+0x5c]
0x4b74c6: 89 56 5c              mov    DWORD PTR [esi+0x5c],edx
0x4b7599: 8b 46 5c              mov    eax,DWORD PTR [esi+0x5c]
0x4b7ea2: 89 5e 5c              mov    DWORD PTR [esi+0x5c],ebx
```

落地：`m_unk_0x5c` / int / evidence B（宽度 A，语义未定）。

### 2.4 CCBItemWindow +0x70（76B → UIButton *）

```
0x51a8dd: 8b 4e 70              mov    ecx,DWORD PTR [esi+0x70]
0x51a8e0: 3b cd                 cmp    ecx,ebp
0x51a8e2: 74 0a                 je     0x51a8ee
0x51a8e4: 8b 01                 mov    eax,DWORD PTR [ecx]
0x51a8e6: 6a 01                 push   0x1
0x51a8e8: ff 50 14              call   DWORD PTR [eax+0x14]
0x51a8eb: 89 6e 70              mov    DWORD PTR [esi+0x70],ebp   ; 清 0
```

落地：`m_unk_0x70` / `UIButton *` / evidence B（类型 A）。**注意：`m_unk_0x6C`/`m_unk_0x70` 只是「类型已证、语义未证」的占位名，不是语义名；正名卡后续处理。**

### 2.5 ScreenEffectNode +0x60（68B → void *）

```
0x4b7d72: 6a 01                 push   0x1
0x4b7d74: 8b c8                 mov    ecx,eax
0x4b7d76: 89 46 60              mov    DWORD PTR [esi+0x60],eax
0x4b7d79: ff d7                 call   edi
0x4b7f47: 8b 4e 60              mov    ecx,DWORD PTR [esi+0x60]
0x4b7f4a: 3b cf                 cmp    ecx,edi
```

落地：`m_unk_0x60` / `void *` / evidence B（对象指针 4B，基类未证）。

## 3 读数

- `check_annotations`: `0 new errors + 19 frozen(advisory), 111 warnings — PASS`（两次提交窗口并发清理导致 warning 数变化，取最终态）。
- apply/export：RC=0，907 structs / 67 enums。
- codegen：229 cpp（链尾 `compile_regression` 旧基线 rc=1，属已知假失败；生成本身成功）。
- `probe all`：`2026-12-03T11:57:46` = 229 / ok182 / fail47 / sum427；落地前窗口读数 182/47/451 ⇒ ok 不降、sum −24（#349 在途 stage5 改动同时生效，不能全归本卡）。
- gap 声明：5 处声明（80+72+72+76+68B）已消失；按三文件声明清单 diff 计下降 **368B**（全树同命令前后差见 §0 的口径对账，不把其他任务的贡献算进本卡）。核对：`grep -n '_gap_05C\|_tail_06C\|_gap_7C' pal3/src/Misc/ScreenEffectNode.h pal3/src/Combat/CCBItemWindow.h pal3/src/Combat/CCBControlWindow.h` 无输出。

## 4 未落地 25 处（含剔除1）原因

- 24 处：类内访问 0。按 #339 判据只能是“真填充”；若强塞类型就是无证据猜名/猜宽，违反命名铁律与 annotation 证据规则。逐处证据即 §1 的 0 计数，复跑脚本见 §5。
- `GeomNode +0x18`：首次命中 `0x429c45 ff 52 18 call [edx+0x18]`，edx 是 vtable 指针，不是 `this`；类内真实访问 0，剔除。

## 5 复跑命令

```bash
cd /home/peng/workspace/PAL3Decomp
python3 pipeline/cli.py check
python3 tools/run_apply_export_idalib.py
python3 pipeline/cli.py codegen all --skip-probe
python3 pipeline/probe_compile.py all
python3 -c "import json;c=json.load(open('data/status/probe_census.json'));s=c['s2'];print(c['generated_at'],s['total'],s['ok'],s['fail_own'],sum(len(u.get('errors',[])) for u in s['results']))"
```

## 6 未覆盖

- 没有做两态回退（本卡只加成员，check/census 已不降；回退会把 tree_sha 拉回并与 #349 在途改动混淆）。
- 卡片“≥8”未达成：证据只支持 5 处；剩余 26 处真填充需更多二进制语义（如调用点契约）才可能升级，不应在本卡内猜。
