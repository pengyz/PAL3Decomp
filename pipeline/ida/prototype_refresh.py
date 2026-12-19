"""Hex-Rays 函数原型刷新预扫描（raw IDB / pending 签名修复，2026-12-19）。

背景（病灶层）：
- fresh raw IDB 经 `cli.py init`（apply_annotations）后，带 `pending: true`
  的 struct-method `sig_model` 不会被写入 IDB（apply 有意跳过 pending）。
- Hex-Rays 会在**反编译某个函数本身**时，依据函数体推断并更新该函数的原型
  （`idc.get_type(ea)` 随之变化），但这个推断不会反向刷新其它函数的缓存。
- `export_full.py` 按地址升序反编译目标函数：调用者（低地址）先于被调用者
  （高地址）被反编译，读取到被调用者的旧/未定型原型，从而丢失参数 cast 与
  lvar 类型（如 `DlgProcCameraEdit(pfVal, ...)`、`ReadFromVFile(v11, ...)`
  中 v11 为 `_BYTE[4]`），下游 codegen 报 C2664。
- 主库 work IDB 是历年 apply/export 累积状态，被调用者的推断原型已固化，
  因此不会出现该问题。

修复：在正式反编译目标之前，先对 export targets 做一次「标记 dirty + decompile」
预扫描，让 Hex-Rays 先推断并写回每个目标函数自身的原型，再进入主循环。
预扫描必须排除 plan-excluded 函数（实测全量扫描会改坏 `fn`/operator new 的原型，
导致 WinMain/SaleUI/StateUI 编译错误）。

本模块不依赖 IDA，所有 IDA 动作通过可注入的回调完成，便于单测。
"""


def refresh_function_types(func_eas, *, get_type, mark_dirty, decompile,
                           max_rounds=1):
    """顺序反编译给 `func_eas`，让 Hex-Rays 刷新每个函数自身的原型。

    Args:
        func_eas: 函数起始地址的可迭代对象（按给定顺序处理；生产侧传升序）。
        get_type: `(ea) -> str | None`，读取当前函数原型（`idc.get_type`）。
        mark_dirty: `(ea) -> None`，清理该函数的 cfunc 缓存
            （`ida_hexrays.mark_cfunc_dirty`）；在 decompile 之前调用。
        decompile: `(ea) -> Any`，反编译以触发原型推断
            （`ida_hexrays.decompile`）。
        max_rounds: 最多扫描轮数；默认 1（实测一轮已修复全部 C2664 站点）。
            若 >1，某轮无变化则提前停止（收敛）。

    Returns:
        dict: {
            'rounds': 实际执行轮数,
            'changed': 发生原型变化的函数总数（跨轮去重后计数）,
            'changed_last_round': 最后一轮发生变化的地址列表（保持顺序）,
        }

    异常策略：单个函数上的 get_type/mark_dirty/decompile 异常不中断扫描
    （IDA 对个别损坏函数可能抛异常），该函数按「无变化」处理。
    """
    eas = list(func_eas)
    changed_all = set()
    changed_last_round = []
    rounds = 0
    for _ in range(max(1, int(max_rounds))):
        rounds += 1
        changed_last_round = []
        for ea in eas:
            try:
                before = get_type(ea) or ''
            except Exception:
                before = ''
            try:
                mark_dirty(ea)
            except Exception:
                pass
            try:
                decompile(ea)
            except Exception:
                pass
            try:
                after = get_type(ea) or ''
            except Exception:
                after = ''
            if before != after:
                changed_last_round.append(ea)
                changed_all.add(ea)
        if not changed_last_round:
            break
    return {
        'rounds': rounds,
        'changed': len(changed_all),
        'changed_last_round': changed_last_round,
    }
