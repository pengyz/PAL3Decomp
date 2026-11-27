# UIScenePanel 占位正名（#78）

结论先行：57 个占位条目里，只有 `+0x48`、`+0x4C` 两个成员有 A 级证据支持改名/改型（`float m_fScaleX` / `float m_fScaleY`）；其余 54 个占位成员与 1 个 `_gap_` 声明在 UIScenePanel 自己的方法体内**没有任何以 `this` 为基址的可锚定访问**，本卡只补 `name_note` 记录已排查过的访问形态与缺什么证据，不改名、不改类型、不改布局。`binary_size` 保持 14236 不变。

## 1. 取证方法与语料指纹

- 方法集：`data/annotations/structs/UIScenePanel.json` 的 `methods` 共 16 个，其中 11 个有 `asm/pal3/decomp/*.json` 的 `size_bytes`。
- 跨度法：对每个 offset，只在「方法 VA → VA+size_bytes」的精确指令区间内计命中，避免相邻类（同文件内多类方法地址相近）被窗口法误计。
- 语料指纹：`asm/pal3/decomp` 共 3587 个 json，最新 mtime 2026-11-27 01:37:23；本轮 apply+export（`tools/run_apply_export_idalib.py`，APPLY_RC=0）后重建，mtime 更新到 2026-11-28 02:58 之后。
- 反汇编源：`data/status/_disasm_cache.txt`（格式 `  ADDR:\tBYTES\tINSN`）。

## 2. 两个有证据的改名（A 级）

### 2.1 `+0x48` → `float m_fScaleX`

- 反编译 `UIScenePanel::Render`（0x43AD40）原文：
  - `v7 = (double)left ** (float *)&this->m_unk_0x48;`
  - `v6 = (1.0 - *(float *)&this->m_unk_0x48) * (double)((left + right) / 2);`
  - 即 `x' = left*s + midX*(1-s)`；`s=1` 贴左边，`s=0` 收到中心 ⇒ 向中心收缩比率。
- 指令：`43ad6d fsub DWORD PTR [esi+0x48]`、`43ad96 fmul DWORD PTR [esi+0x48]`。
- 同函数 `UIScenePanel::CreateSettingsUI`（0x44C140）：`lea ebp,[esi+0x48]` 后连续拷 16B（0x48/0x4C/0x50/0x54）到栈再 `call 0x43DD60`（`UIListBox::SetSelTexture`）；0x50/0x54 已是 `m_nWndWidth/Height` ⇒ 4 字段作为 selection 矩形整体传递。
- 结论：类型 `float`、语义为选择框左上角收缩比例，`evidence_level: A`。

### 2.2 `+0x4C` → `float m_fScaleY`

- 同函数：`v9 = (1.0 - *(float *)&this->m_unk_0x4c) * (double)((top + bottom) / 2);`、`v38 = (__int64)((double)top * *(float *)&this->m_unk_0x4c + v9);`
- 指令：`43adbe fsub DWORD [esi+0x4c]`、`43adcd fmul DWORD [esi+0x4c]`、`43addf fmul DWORD [esi+0x4c]`（三者均 DWORD 浮点访问 0x4c）。
- 结论：`float m_fScaleY`，`evidence_level: A`。

生成物验证：`pal3/src/Misc/UIScenePanel.cpp:92` `v4 = 1.0 - this->m_fScaleX;`、`:98` `v7 = (double)v29 * this->m_fScaleX;`、`:102-104` 同形使用 `m_fScaleY`；头 `pal3/src/Misc/UIScenePanel.h:20-21` 为 `float m_fScaleX; // +0x48` / `float m_fScaleY; // +0x4C`（此前是 `*(float*)&m_unk_0x48` 的位面转换，现在是真字段访问）。

## 3. 57 个占位条目逐条交代

计数口径：56 个占位名（含本卡改名的 2 个）合计 10,642B（与卡面字节一致），另有 1 条 `m_gap_0x3799`（3B）——卡面「57 占位 / 10,642B」= 57 条目、字节只算占位。

| 偏移 | 名称 | 类型 | 到下一成员跨度(B) | 证据级 | name_note（已核形态 / 缺证） |
|---|---|---|---|---|---|
| 0x48 | m_fScaleX | float | 4 | A | Render（0x43AD40）纹理矩形横向插值实证：`v7 = (double)left * *(float*)&this->m_unk_0x48; ``v6 = (1.0 - *(float*)&this->m_unk_0x48) * (double)((left+right)/2);` ⇒ x' = lef... |
| 0x4C | m_fScaleY | float | 4 | A | Render 纵向插值实证：`v9=(1.0-*(float*)&this->m_unk_0x4c)*(double)((top+bottom)/2);` `v38=(__int64)((double)top* *(float*)&this->m_unk_0x4c + v9);` ⇒ y' = top*s + m... |
| 0x15C | m_nTodo_15C | int | 4 | unverified | UIScenePanel 全部有体方法（方法 VA + decomp size_bytes 精确跨度）扫描，0 次访问（语料 asm/pal3/decomp 3587 文件、方法跨度表 /tmp/ccct78/ph_table.md）；编译器兜底布局 int/char[] 与 binary_size 无冲突，缺「... |
| 0x160 | m_nTodo_160 | int | 4 | unverified | UIScenePanel 全部有体方法（方法 VA + decomp size_bytes 精确跨度）扫描，0 次访问（语料 asm/pal3/decomp 3587 文件、方法跨度表 /tmp/ccct78/ph_table.md）；编译器兜底布局 int/char[] 与 binary_size 无冲突，缺「... |
| 0x204 | m_nTodo_204 | int | 4 | unverified | UIScenePanel 全部有体方法（方法 VA + decomp size_bytes 精确跨度）扫描，0 次访问（语料 asm/pal3/decomp 3587 文件、方法跨度表 /tmp/ccct78/ph_table.md）；编译器兜底布局 int/char[] 与 binary_size 无冲突，缺「... |
| 0x208 | m_unk_0x208 | unsigned char[638] | 638 | - | UIScenePanel 全部有体方法（方法 VA + decomp size_bytes 精确跨度）扫描，0 次访问（语料 asm/pal3/decomp 3587 文件、方法跨度表 /tmp/ccct78/ph_table.md）；编译器兜底布局 int/char[] 与 binary_size 无冲突，缺「... |
| 0x488 | m_unk_0x488 | unsigned char[1264] | 1264 | - | UIScenePanel 全部有体方法（方法 VA + decomp size_bytes 精确跨度）扫描，0 次访问（语料 asm/pal3/decomp 3587 文件、方法跨度表 /tmp/ccct78/ph_table.md）；编译器兜底布局 int/char[] 与 binary_size 无冲突，缺「... |
| 0x97C | m_unk_0x97c | unsigned char[148] | 148 | - | UIScenePanel 全部有体方法（方法 VA + decomp size_bytes 精确跨度）扫描，0 次访问（语料 asm/pal3/decomp 3587 文件、方法跨度表 /tmp/ccct78/ph_table.md）；编译器兜底布局 int/char[] 与 binary_size 无冲突，缺「... |
| 0xA14 | m_unk_0xa14 | unsigned char[148] | 148 | - | UIScenePanel 全部有体方法（方法 VA + decomp size_bytes 精确跨度）扫描，0 次访问（语料 asm/pal3/decomp 3587 文件、方法跨度表 /tmp/ccct78/ph_table.md）；编译器兜底布局 int/char[] 与 binary_size 无冲突，缺「... |
| 0xAAC | m_unk_0xaac | unsigned char[148] | 148 | - | UIScenePanel 全部有体方法（方法 VA + decomp size_bytes 精确跨度）扫描，0 次访问（语料 asm/pal3/decomp 3587 文件、方法跨度表 /tmp/ccct78/ph_table.md）；编译器兜底布局 int/char[] 与 binary_size 无冲突，缺「... |
| 0xB44 | m_unk_0xb44 | unsigned char[148] | 148 | - | UIScenePanel 全部有体方法（方法 VA + decomp size_bytes 精确跨度）扫描，0 次访问（语料 asm/pal3/decomp 3587 文件、方法跨度表 /tmp/ccct78/ph_table.md）；编译器兜底布局 int/char[] 与 binary_size 无冲突，缺「... |
| 0xBDC | m_unk_0xbdc | unsigned char[240] | 240 | - | UIScenePanel 全部有体方法（方法 VA + decomp size_bytes 精确跨度）扫描，0 次访问（语料 asm/pal3/decomp 3587 文件、方法跨度表 /tmp/ccct78/ph_table.md）；编译器兜底布局 int/char[] 与 binary_size 无冲突，缺「... |
| 0xCD0 | m_unk_0xcd0 | unsigned char[148] | 148 | - | UIScenePanel 全部有体方法（方法 VA + decomp size_bytes 精确跨度）扫描，0 次访问（语料 asm/pal3/decomp 3587 文件、方法跨度表 /tmp/ccct78/ph_table.md）；编译器兜底布局 int/char[] 与 binary_size 无冲突，缺「... |
| 0xD68 | m_unk_0xd68 | unsigned char[148] | 148 | - | UIScenePanel 全部有体方法（方法 VA + decomp size_bytes 精确跨度）扫描，0 次访问（语料 asm/pal3/decomp 3587 文件、方法跨度表 /tmp/ccct78/ph_table.md）；编译器兜底布局 int/char[] 与 binary_size 无冲突，缺「... |
| 0xE00 | m_unk_0xe00 | unsigned char[240] | 240 | - | UIScenePanel 全部有体方法（方法 VA + decomp size_bytes 精确跨度）扫描，0 次访问（语料 asm/pal3/decomp 3587 文件、方法跨度表 /tmp/ccct78/ph_table.md）；编译器兜底布局 int/char[] 与 binary_size 无冲突，缺「... |
| 0xEF4 | m_unk_0xef4 | unsigned char[1260] | 1260 | - | UIScenePanel 全部有体方法（方法 VA + decomp size_bytes 精确跨度）扫描，0 次访问（语料 asm/pal3/decomp 3587 文件、方法跨度表 /tmp/ccct78/ph_table.md）；编译器兜底布局 int/char[] 与 binary_size 无冲突，缺「... |
| 0x13E0 | m_nTodo_13E0 | void * | 4 | unverified | 2026-11-28 #78 复核：1 次 lea（44bac5/44c0b8/44cc8a 中本类跨度内 1 处）作对象基址传给 memset 形态调用；仅取址无字段语义；缺「可命名的语义锚点」（具名调用/字符串/PDB 成员），故只登记证据不改名 |
| 0x13E4 | m_unk_0x13e4 | unsigned char[3324] | 3324 | - | UIScenePanel 全部有体方法（方法 VA + decomp size_bytes 精确跨度）扫描，0 次访问（语料 asm/pal3/decomp 3587 文件、方法跨度表 /tmp/ccct78/ph_table.md）；编译器兜底布局 int/char[] 与 binary_size 无冲突，缺「... |
| 0x20E0 | m_nTodo_20E0 | void * | 4 | unverified | 2026-11-28 #78 复核：1 次 lea 作对象基址传给 memset 形态调用；仅取址无字段语义；缺「可命名的语义锚点」（具名调用/字符串/PDB 成员），故只登记证据不改名 |
| 0x20E4 | m_unk_0x20e4 | unsigned char[2076] | 2076 | - | UIScenePanel 全部有体方法（方法 VA + decomp size_bytes 精确跨度）扫描，0 次访问（语料 asm/pal3/decomp 3587 文件、方法跨度表 /tmp/ccct78/ph_table.md）；编译器兜底布局 int/char[] 与 binary_size 无冲突，缺「... |
| 0x2B60 | m_nTodo_2B60 | int | 4 | unverified | 2026-11-28 #78 复核：3 处按**字节**读写（44c773 mov BYTE [esi+0x2b60],1 / 44c8fe mov [..],al / 44da33 mov al,BYTE [..]）；当前 4B int 布局与下一成员 0x2b64 相接，改 unsigned char 需显式... |
| 0x2B64 | m_nTodo_2B64 | int | 8 | unverified | 2026-11-28 #78 复核：3 处浮点运算（44da47 fadd DWORD [esi+0x2b64] / 44da4d fst DWORD [..]）⇒ 语义是 float 累加量，但无具名调用点可锚定用途；缺「可命名的语义锚点」（具名调用/字符串/PDB 成员），故只登记证据不改名 |
| 0x2B6C | m_nTodo_11116 | UIWnd | 68 | unverified | 2026-11-28 #78 复核：3 处：ctor 44bb3d 与 CreateSettingsUI 44c044 lea 后调 CCBResultWindow::Create，44c323 取首 DWORD⇒ 子对象确为 CCBResultWindow；但其 180B 布局与现有 0x2bb0 char[8... |
| 0x2BB0 | m_unk_0x2bb0 | unsigned char[88] | 88 | - | UIScenePanel 全部有体方法（方法 VA + decomp size_bytes 精确跨度）扫描，0 次访问（语料 asm/pal3/decomp 3587 文件、方法跨度表 /tmp/ccct78/ph_table.md）；编译器兜底布局 int/char[] 与 binary_size 无冲突，缺「... |
| 0x2C08 | m_nTodo_2C08 | int | 4 | unverified | 2026-11-28 #78 复核：2 处 DWORD 写（44c387 =1 / 44e142 =0）无读取语义；缺「可命名的语义锚点」（具名调用/字符串/PDB 成员），故只登记证据不改名 |
| 0x2C0C | m_nTodo_2C0C | int | 4 | unverified | UIScenePanel 全部有体方法（方法 VA + decomp size_bytes 精确跨度）扫描，0 次访问（语料 asm/pal3/decomp 3587 文件、方法跨度表 /tmp/ccct78/ph_table.md）；编译器兜底布局 int/char[] 与 binary_size 无冲突，缺「... |
| 0x2C10 | m_nTodo_2C10 | int | 4 | unverified | UIScenePanel 全部有体方法（方法 VA + decomp size_bytes 精确跨度）扫描，0 次访问（语料 asm/pal3/decomp 3587 文件、方法跨度表 /tmp/ccct78/ph_table.md）；编译器兜底布局 int/char[] 与 binary_size 无冲突，缺「... |
| 0x2C14 | m_nTodo_2C14 | int | 4 | unverified | 2026-11-28 #78 复核：2 处 DWORD 清零（44c381/44e13a）无读取语义；缺「可命名的语义锚点」（具名调用/字符串/PDB 成员），故只登记证据不改名 |
| 0x2C18 | m_nTodo_2C18 | int | 4 | unverified | UIScenePanel 全部有体方法（方法 VA + decomp size_bytes 精确跨度）扫描，0 次访问（语料 asm/pal3/decomp 3587 文件、方法跨度表 /tmp/ccct78/ph_table.md）；编译器兜底布局 int/char[] 与 binary_size 无冲突，缺「... |
| 0x2C1C | m_nTodo_2C1C | int | 4 | unverified | UIScenePanel 全部有体方法（方法 VA + decomp size_bytes 精确跨度）扫描，0 次访问（语料 asm/pal3/decomp 3587 文件、方法跨度表 /tmp/ccct78/ph_table.md）；编译器兜底布局 int/char[] 与 binary_size 无冲突，缺「... |
| 0x2C20 | m_nTodo_2C20 | int | 4 | unverified | UIScenePanel 全部有体方法（方法 VA + decomp size_bytes 精确跨度）扫描，0 次访问（语料 asm/pal3/decomp 3587 文件、方法跨度表 /tmp/ccct78/ph_table.md）；编译器兜底布局 int/char[] 与 binary_size 无冲突，缺「... |
| 0x2C24 | m_unk_0x2c24 | unsigned char[8] | 8 | - | UIScenePanel 全部有体方法（方法 VA + decomp size_bytes 精确跨度）扫描，0 次访问（语料 asm/pal3/decomp 3587 文件、方法跨度表 /tmp/ccct78/ph_table.md）；编译器兜底布局 int/char[] 与 binary_size 无冲突，缺「... |
| 0x2C2C | m_nTodo_11308 | UIWnd | 68 | unverified | 2026-11-28 #78 复核：3 处：ctor 44bb4d 与 CreateSettingsUI 44c034 lea 后调 CCBResultWindow::Create，44c3ae 取首 DWORD⇒ 第二个 CCBResultWindow 子对象；同上布局冲突；缺「可命名的语义锚点」（具名调用/字... |
| 0x2C70 | m_unk_0x2c70 | unsigned char[88] | 88 | - | UIScenePanel 全部有体方法（方法 VA + decomp size_bytes 精确跨度）扫描，0 次访问（语料 asm/pal3/decomp 3587 文件、方法跨度表 /tmp/ccct78/ph_table.md）；编译器兜底布局 int/char[] 与 binary_size 无冲突，缺「... |
| 0x2CC8 | m_nTodo_2CC8 | int | 4 | unverified | 2026-11-28 #78 复核：3 处 DWORD（4477fe 写 0x592 常量、44781c/447856 读）⇒ 像资源/表索引，无具名锚点；缺「可命名的语义锚点」（具名调用/字符串/PDB 成员），故只登记证据不改名 |
| 0x2CCC | m_nTodo_2CCC | int | 4 | unverified | UIScenePanel 全部有体方法（方法 VA + decomp size_bytes 精确跨度）扫描，0 次访问（语料 asm/pal3/decomp 3587 文件、方法跨度表 /tmp/ccct78/ph_table.md）；编译器兜底布局 int/char[] 与 binary_size 无冲突，缺「... |
| 0x2CD0 | m_nTodo_2CD0 | int | 4 | unverified | UIScenePanel 全部有体方法（方法 VA + decomp size_bytes 精确跨度）扫描，0 次访问（语料 asm/pal3/decomp 3587 文件、方法跨度表 /tmp/ccct78/ph_table.md）；编译器兜底布局 int/char[] 与 binary_size 无冲突，缺「... |
| 0x2CD4 | m_nTodo_2CD4 | int | 4 | unverified | 2026-11-28 #78 复核：3 处 DWORD 读写（44784a 写 eax、44c408/44e154 清零）无具名锚点；缺「可命名的语义锚点」（具名调用/字符串/PDB 成员），故只登记证据不改名 |
| 0x2CD8 | m_nTodo_2CD8 | int | 4 | unverified | UIScenePanel 全部有体方法（方法 VA + decomp size_bytes 精确跨度）扫描，0 次访问（语料 asm/pal3/decomp 3587 文件、方法跨度表 /tmp/ccct78/ph_table.md）；编译器兜底布局 int/char[] 与 binary_size 无冲突，缺「... |
| 0x2CDC | m_nTodo_2CDC | int | 4 | unverified | UIScenePanel 全部有体方法（方法 VA + decomp size_bytes 精确跨度）扫描，0 次访问（语料 asm/pal3/decomp 3587 文件、方法跨度表 /tmp/ccct78/ph_table.md）；编译器兜底布局 int/char[] 与 binary_size 无冲突，缺「... |
| 0x2CE0 | m_nTodo_2CE0 | int | 4 | unverified | UIScenePanel 全部有体方法（方法 VA + decomp size_bytes 精确跨度）扫描，0 次访问（语料 asm/pal3/decomp 3587 文件、方法跨度表 /tmp/ccct78/ph_table.md）；编译器兜底布局 int/char[] 与 binary_size 无冲突，缺「... |
| 0x2CE4 | m_unk_0x2ce4 | unsigned char[8] | 8 | - | UIScenePanel 全部有体方法（方法 VA + decomp size_bytes 精确跨度）扫描，0 次访问（语料 asm/pal3/decomp 3587 文件、方法跨度表 /tmp/ccct78/ph_table.md）；编译器兜底布局 int/char[] 与 binary_size 无冲突，缺「... |
| 0x2E44 | m_unk_0x2e44 | unsigned char[48] | 48 | - | UIScenePanel 全部有体方法（方法 VA + decomp size_bytes 精确跨度）扫描，0 次访问（语料 asm/pal3/decomp 3587 文件、方法跨度表 /tmp/ccct78/ph_table.md）；编译器兜底布局 int/char[] 与 binary_size 无冲突，缺「... |
| 0x2FCC | m_unk_0x2fcc | unsigned char[48] | 48 | - | UIScenePanel 全部有体方法（方法 VA + decomp size_bytes 精确跨度）扫描，0 次访问（语料 asm/pal3/decomp 3587 文件、方法跨度表 /tmp/ccct78/ph_table.md）；编译器兜底布局 int/char[] 与 binary_size 无冲突，缺「... |
| 0x3154 | m_unk_0x3154 | unsigned char[48] | 48 | - | UIScenePanel 全部有体方法（方法 VA + decomp size_bytes 精确跨度）扫描，0 次访问（语料 asm/pal3/decomp 3587 文件、方法跨度表 /tmp/ccct78/ph_table.md）；编译器兜底布局 int/char[] 与 binary_size 无冲突，缺「... |
| 0x32DC | m_unk_0x32dc | unsigned char[48] | 48 | - | UIScenePanel 全部有体方法（方法 VA + decomp size_bytes 精确跨度）扫描，0 次访问（语料 asm/pal3/decomp 3587 文件、方法跨度表 /tmp/ccct78/ph_table.md）；编译器兜底布局 int/char[] 与 binary_size 无冲突，缺「... |
| 0x3464 | m_unk_0x3464 | unsigned char[48] | 48 | - | UIScenePanel 全部有体方法（方法 VA + decomp size_bytes 精确跨度）扫描，0 次访问（语料 asm/pal3/decomp 3587 文件、方法跨度表 /tmp/ccct78/ph_table.md）；编译器兜底布局 int/char[] 与 binary_size 无冲突，缺「... |
| 0x35EC | m_unk_0x35ec | unsigned char[28] | 28 | - | UIScenePanel 全部有体方法（方法 VA + decomp size_bytes 精确跨度）扫描，0 次访问（语料 asm/pal3/decomp 3587 文件、方法跨度表 /tmp/ccct78/ph_table.md）；编译器兜底布局 int/char[] 与 binary_size 无冲突，缺「... |
| 0x3608 | m_nTodo_3608 | unsigned char | 1 | unverified | UIScenePanel 全部有体方法（方法 VA + decomp size_bytes 精确跨度）扫描，0 次访问（语料 asm/pal3/decomp 3587 文件、方法跨度表 /tmp/ccct78/ph_table.md）；编译器兜底布局 int/char[] 与 binary_size 无冲突，缺「... |
| 0x3609 | m_nTodo_3609 | unsigned char | 3 | unverified | UIScenePanel 全部有体方法（方法 VA + decomp size_bytes 精确跨度）扫描，0 次访问（语料 asm/pal3/decomp 3587 文件、方法跨度表 /tmp/ccct78/ph_table.md）；编译器兜底布局 int/char[] 与 binary_size 无冲突，缺「... |
| 0x360C | m_nTodo_360C | int | 4 | unverified | UIScenePanel 全部有体方法（方法 VA + decomp size_bytes 精确跨度）扫描，0 次访问（语料 asm/pal3/decomp 3587 文件、方法跨度表 /tmp/ccct78/ph_table.md）；编译器兜底布局 int/char[] 与 binary_size 无冲突，缺「... |
| 0x3610 | m_nTodo_3610 | int | 4 | unverified | UIScenePanel 全部有体方法（方法 VA + decomp size_bytes 精确跨度）扫描，0 次访问（语料 asm/pal3/decomp 3587 文件、方法跨度表 /tmp/ccct78/ph_table.md）；编译器兜底布局 int/char[] 与 binary_size 无冲突，缺「... |
| 0x3614 | m_nTodo_3614 | int | 4 | unverified | UIScenePanel 全部有体方法（方法 VA + decomp size_bytes 精确跨度）扫描，0 次访问（语料 asm/pal3/decomp 3587 文件、方法跨度表 /tmp/ccct78/ph_table.md）；编译器兜底布局 int/char[] 与 binary_size 无冲突，缺「... |
| 0x3631 | m_nTodo_3631 | unsigned char | 1 | unverified | UIScenePanel 全部有体方法（方法 VA + decomp size_bytes 精确跨度）扫描，0 次访问（语料 asm/pal3/decomp 3587 文件、方法跨度表 /tmp/ccct78/ph_table.md）；编译器兜底布局 int/char[] 与 binary_size 无冲突，缺「... |
| 0x3632 | m_nTodo_3632 | unsigned char | 2 | unverified | UIScenePanel 全部有体方法（方法 VA + decomp size_bytes 精确跨度）扫描，0 次访问（语料 asm/pal3/decomp 3587 文件、方法跨度表 /tmp/ccct78/ph_table.md）；编译器兜底布局 int/char[] 与 binary_size 无冲突，缺「... |
| 0x3798 | m_unk_0x3798 | unsigned char | 1 | - | 2026-11-28 #78 复核：4 处字节写（44c2e6 0 / 44c888 1 / 44c8f7 0）⇒ bool 形状态位，但字段语义无锚点；缺「可命名的语义锚点」（具名调用/字符串/PDB 成员），故只登记证据不改名 |
| 0x3799 | m_gap_0x3799 | unsigned char[3] | 3 | A | 填充 3B（R8-T2 提交 29e62c06b 引入），无任何访问；保留为 gap 声明，不计入占位字节 |

## 4. 未证实清单（不写进结论）

- `+0x2E0`（旧卡面称 int，宽度疑为 byte）：本类方法内 0 命中；此前看到的 `mov BYTE PTR [edi+0x2e0]` 全部在 `lea edi,[esi+0x65cc]`/`[esi+0x6474]` 子对象之后，属子对象偏移，不是 UIScenePanel+0x2E0。
- `+0x22C`（旧卡面称 float 数组）：本类方法内 0 命中，无 `fstp`/数组下标访问证据。
- `+0x2B6C` / `+0x2C2C`：命中是 `CCBResultWindow::Create((CCBResultWindow *)&this->m_nTodo_11116/11308)` 的子对象起点，但现有类型 `UIWnd`（`UIWnd` 68B）与 `CCBResultWindow` 的 180B 冲突；改布局风险高，本卡只登记不修（见 §6）。
- `+0x13E0` / `+0x20E0`：只作 `memset` 基址（`push 0xd0` = 208B），不构成字段语义。
- `+0x2B60`（BYTE 写）/`+0x2B64`（`fadd DWORD`）/`+0x2CC8`（写 0x592）/`+0x3798`（bool 形写入）：有访问但无类内锚点（无同名 getter/setter、无跨方法一致用法）。

## 5. 读数（本卡返工轮，独占窗口）

前置：03:04:37 `ps` 无管线进程；`git status data/annotations/structs/UIScenePanel.json` 仅本卡改动；JSON `binary_size=14236`、100 成员、16 方法。

| 项 | 结果 | 命令 |
|---|---|---|
| apply+export | `APPLY_RC=0`（904 structs / 67 enums） | `python3 tools/run_apply_export_idalib.py`（/tmp/ccct78/apply.log） |
| check | `0 new errors + 34 frozen(advisory), 111 warnings — PASS` | `python3 pipeline/check_annotations.py` |
| codegen | `CODEGEN_RC=0`（715 头 / 228 cpp），`[codegen-invariant] OK` | `python3 pipeline/cli.py codegen all --skip-probe` |
| probe | census `2026-11-28T03:07:01` = 229 / ok **164** / fail_own **65** / 错误 **556**；PROBE_RC=1 仅因外部真新增（PAL3.cpp 21→27，7×C2660；SaleUI 35→33，C2107×4/C2102×2）与 `[vanished] CCCTData.cpp`（#58 既有红） | `python3 pipeline/cli.py probe all`（/tmp/ccct78/probe.log） |
| match | `MATCH_RC=0`；ratchet `L1 204→204`、semantic 12→12、population `1234/1349→1234/1349`、coverage 101→101；无 LOST/GAIN；`s4_baseline.json` 无 rebaseline 键 | `python3 pipeline/cli.py match`（/tmp/ccct78/match.log） |

`UIScenePanel.cpp` 自身错误从 4 条降到 **2 条**（`C2440 'type cast' : cannot convert from 'class UIWnd' to 'int'` @L609/L628，与 §4 的 `+0x2B6C/+0x2C2C` 子对象类型冲突同源），本卡未改该布局，故未消除。

## 6. 后续建议（不在本卡写域）

1）`+0x2B6C` / `+0x2C2C` 的 `CCBResultWindow` 子对象：现注解为 `UIWnd`（68B），实际被 `CCBResultWindow::Create` 当 180B 对象使用；要正名须先把这两个成员类型改成 `CCBResultWindow`（或加 inline struct 明确 180B 边界），并处理 `_tail` 偏移守恒，建议单开布局卡。
2）`m_gap_0x3799` 的 3B 空隙与 `+0x3798` 的单字节写入：疑为 R8-T2 布局重建时的对齐残差，建议随布局卡一起核。

## 7. 复跑命令

```bash
cd /home/peng/workspace/PAL3Decomp
python3 tools/run_apply_export_idalib.py
python3 pipeline/check_annotations.py
python3 pipeline/cli.py codegen all --skip-probe
python3 pipeline/cli.py probe all
python3 pipeline/cli.py match
python3 -c "import json;d=json.load(open('data/status/probe_census.json'));s=d['s2'];print(d['generated_at'],s['total'],s['ok'],s['fail_own'])"
```
