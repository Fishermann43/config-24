"""Вывод значений в формате YAML без сторонних библиотек."""


def needs_quotes(text):
    """Проверить, нужны ли строке кавычки в YAML."""
    if not text:
        return True
    for char in ":{}[]#&*!|>\"'@`%?,- \t":
        if char in text:
            return True
    if text[0].isdigit():
        return True
    if text.lower() in ("true", "false", "null", "yes", "no"):
        return True
    return False


def emit_scalar(value):
    """Вывести число или строку одной строкой."""
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float):
        return repr(value)
    if value is None:
        return "null"
    if needs_quotes(value):
        return '"%s"' % value.replace('"', '\\"')
    return value


def emit_block(value, indent):
    """Вывести словарь блоком с отступом."""
    lines = []
    pad = "  " * indent
    if not value:
        return ["{}"]
    for key in value:
        item = value[key]
        if isinstance(item, dict) and item:
            lines.append("%s%s:" % (pad, key))
            lines.extend(emit_block(item, indent + 1))
        else:
            lines.append("%s%s: %s" % (pad, key, emit_scalar(item)))
    return lines


def dump(results):
    """Превратить именованные итоги в текст YAML."""
    if not results:
        return ""
    out = []
    for key, item in results:
        if isinstance(item, dict) and item:
            out.append("%s:" % key)
            out.extend(emit_block(item, 1))
        else:
            out.append("%s: %s" % (key, emit_scalar(item)))
    return "\n".join(out) + "\n"
