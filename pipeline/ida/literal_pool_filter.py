"""Pure filter helpers for literal_pool safe-text apply (no IDA imports)."""


def is_pointer_like_short_string(raw, image_is_loaded=None):
    """Return True when a char[4] surrogate actually encodes a live pointer.

    IDA's astring scanner logs printable bytes inside pointer tables as short
    strings (e.g. pointer 0x005c5844 -> bytes ``DX\\0``).  Applying a char[4]
    type there makes Hex-Rays render the pointer value as a bogus string
    literal.  A four-byte entry whose little-endian value is a loaded image
    address is such a pointer, not a string.
    """
    if len(raw) != 4 or raw[-1] != 0:
        return False
    if image_is_loaded is None:
        return False
    value = int.from_bytes(raw, 'little')
    return bool(value) and bool(image_is_loaded(value))


def is_safe_text_entry(raw, size, image_is_loaded=None):
    """True iff raw is a printable NUL-terminated char[size] true string."""
    if len(raw) != size or not raw or raw[-1] != 0:
        return False
    if size == 4 and is_pointer_like_short_string(raw, image_is_loaded):
        return False
    return all((0x20 <= b < 0x7f) or b in (9, 10, 13) for b in raw[:-1])


def literal_name(info):
    """Return the literal_pool entry's original IDA name (if any).

    create_strlit() renames a string item to IDA's default short form (e.g.
    ``aUiGamemainuiPr`` / ``aUiGamemainuiSw_0``).  The generator lookup cache
    (``ida_astring_names.json``) and decompiler output use the pool's original
    ``ida_name`` (``aUiGamemainuiPr_9`` / ``aUiGamemainuiSw_44``); restoring it
    keeps them aligned and avoids losing the string <-> symbol mapping.
    """
    if not isinstance(info, dict):
        return None
    name = info.get('ida_name')
    if isinstance(name, str) and name:
        return name
    return None
