"""[#501 2026-12-06] 类成员方法签名的唯一推导点。

背景：同一份方法声明此前由两条路径各自拼文本——
  ① 主路径 `emit_headers._collect_class_methods()` 直读 decomp JSON 的 `signature`
     （tombstone：signature 字段已在注解层退役，但 decomp 记录里仍是 IDA 文本）；
  ② 补充路径（`ida_structs` / `known_methods`）直读 `annotation_view.sm_text(sig_model)`。
两处一旦规则漂移，头声明就会分叉（C2371/C2556 族），且无法从代码看出「谁为准」。

本模块把「来源优先级」收成一份：
  - 来源 `decomp`（类成员方法主路径）：decomp 记录属于本类且签名为空串时才回落注解；
  - 来源 `annotation`（补充路径：语料里没有本类 decomp 记录）：只采信 sig_model；
  - 两者都缺 ⇒ 返回 ''（调用方保持原有「空签名」行为，不编造）。
不在本模块做的事：varargs 补 `...`（调用方最后统一步）、static/flags 覆盖（发射端决策）、
`__hidden`/`__userpurge` 等文本净化（下游 parse_signature 既有职责）。
"""
from annotation_view import sm_text


def method_signature(cls, method, addr, source='decomp', decomp_entry=None, ann_entry=None):
    """返回方法声明用的签名文本（唯一推导点）。

    cls/method/addr 只用于文档与调试；实际决策只看 source 与两份原始记录。
    """
    if source == 'decomp':
        if isinstance(decomp_entry, dict):
            _sig = decomp_entry.get('signature', '') or ''
            if _sig.strip():
                return _sig
        # decomp 没有本类记录/空签名 ⇒ 注解补位（与旧主路径「空 sig 采信 sig_model」一致）
        return sm_text(ann_entry) if isinstance(ann_entry, dict) else ''
    if source == 'annotation':
        # 补充路径：decomp 无本类记录是定义前提，不读 decomp（避免跨类借用——UIWnd::OnMessage 先例）
        return sm_text(ann_entry) if isinstance(ann_entry, dict) else ''
    raise ValueError('unknown signature source: %r' % (source,))
