# 偏移筛子：`_gap_/_tail_` 声明的「有人按这个偏移访问」初筛

日期：2026-12-03　工具：`tools/screen_hole_writes.py`

## 为什么需要它

#350 判「类内 0 访问=真填充」的方法依赖 `asm/pal3/decomp/*.json` 的
`[address, +size] -> 类` 区间；**ctor/dtor 不导出成 decomp 条目**，构造期写入
（如 `412eb3: mov [esi+0x5b8],0`）整批漏算，于是「0 访问」可能只是「没在导出函数里访问」。

本工具故意**不做归属**：只看全量反汇编里有没有 `[reg+0xOFF]` 落在声明的字节区间内。
命中 ≠ 该成员属于本类（不同类同偏移很常见），所以它是**筛子**：
零命中可作填充强候选；有命中就必须按类归属复核，不能直接写「真填充」。

## 现树读数（2026-12-03，`python3 tools/screen_hole_writes.py`）

```
declarations: 1362  bytes: 931487
with >=1 offset hit: 1115  bytes: 925651
zero hit: 247  bytes: 5836
boundary written (off == start): 1007  bytes: 813320
```

## 判读与边界

- **零命中只有 247 条 / 5,836B**：所谓「成片真填充」在这个口径下不成立。
- `off == start` 命中 1,007 条 / 813,320B，说明绝大多数洞的**起点**在代码里被写过/读过；
  与 #350 第一批「24 处真填充」矛盾，需按 ctor 归属复核后重判。
- 已知弱化点：`start == 0` 的声明（嵌套结构体首成员）会被任意 `[reg+0x0]` 命中，属假阳性高发区；
  工具输出里保留 `start`，复核时先剔除 `0x0` 起点。
- 反汇编只覆盖 `_disasm_cache.txt`（导出函数体），不含未导出函数；本筛子**不能证明**「无人访问」，
  只能证明「有访问」。

## 用法

```
python3 tools/screen_hole_writes.py                # 全量摘要
python3 tools/screen_hole_writes.py --only-hot 1   # 只列有命中的
python3 tools/screen_hole_writes.py --json /tmp/hole_screen.json
```

## 01 反例更正（2026-12-03，被 #350 rev6 证伪）

本工具被用来质疑 `PalScript 0x5B8 92B` 时，我在 #350 把 `_disasm_cache.txt:24957` 的
`412eb3: mov [esi+0x5b8],0` 判为「PalScript ctor 写入」。**这是错的**：

```
asm/pal3/function_identity.json: 0x00412e60 size 422 ann_class=RoleSystem
data/annotations/structs/RoleSystem.json: 0x5b4 m_nMoveRole / 0x5b8 m_nRetryCount
asm/pal3/function_identity.json: 0x0043a160 size 106 ann_class=PalScript (ctor)
```

`0x412e60` 是 **RoleSystem** 的构造器，写的是 RoleSystem 自己的成员；PalScript 的 ctor 只写 `+0x48/+0x90/+0x94/+0x9C`，不碰 `0x5B8`。
所以该洞确是「本类无访问」，**工具报告的 168 是「区间内任意位移命中、不做类归属」的宽口径，不能当归属证据。**

结论：本工具只能当**筛子**（零命中→强候选；有命中→必须做类归属），**不能跨类反证填充**。
