"""Вычисление констант и постфиксных выражений."""

from cfgparse import ConfigError


def statements_of(tree):
    """Раскрыть обёртки statement в объявления и выражения."""
    return [wrapper.children[0] for wrapper in tree.children]


def collect_defs(tree):
    """Собрать сырые правые части всех объявлений по порядку."""
    defs = {}
    order = []
    for stmt in statements_of(tree):
        if stmt.data == "const_def":
            name = stmt.children[0].value
            if name in defs:
                raise ConfigError("повторное объявление: %s" % name)
            defs[name] = stmt.children[1]
            order.append(name)
    return defs, order


def eval_number(node, defs, cache, busy):
    """Вычислить числовой узел в целое число."""
    del defs, cache, busy
    return int(node.children[0].value)


def eval_string(node, defs, cache, busy):
    """Вычислить строковый узел без обёртки."""
    del defs, cache, busy
    return node.children[0].value[2:-1]


def eval_dict(node, defs, cache, busy):
    """Вычислить словарь попарно."""
    result = {}
    for pair in node.children:
        key = pair.children[0].value
        result[key] = eval_node(pair.children[1], defs, cache, busy)
    return result


def eval_wrapped(node, defs, cache, busy):
    """Вычислить узел-обёртку значения."""
    return eval_node(node.children[0], defs, cache, busy)


HANDLERS = {
    "number": eval_number,
    "string": eval_string,
    "dict": eval_dict,
    "value": eval_wrapped,
}


def eval_node(node, defs, cache, busy):
    """Вычислить узел значения в число, строку или словарь."""
    try:
        handler = HANDLERS[node.data]
    except KeyError:
        raise ConfigError("неизвестный узел") from None
    return handler(node, defs, cache, busy)


def eval_name(name, defs, cache, busy):
    """Вычислить константу с запоминанием и проверкой циклов."""
    if name in cache:
        return cache[name]
    if name in busy:
        raise ConfigError("кольцевая ссылка: %s" % name)
    if name not in defs:
        raise ConfigError("неизвестное имя: %s" % name)
    busy.add(name)
    value = eval_node(defs[name], defs, cache, busy)
    busy.remove(name)
    cache[name] = value
    return value


def apply_op(sign, left, right):
    """Применить постфиксную операцию к двум числам."""
    if sign == "+":
        return left + right
    if sign == "-":
        return left - right
    if sign == "*":
        return left * right
    if not right:
        raise ConfigError("деление на ноль")
    whole = left / right
    if whole.is_integer():
        return int(whole)
    return whole


def apply_func(name, stack):
    """Применить постфиксную функцию к верху стека."""
    if not stack:
        raise ConfigError("пустой стек для функции")
    top = stack.pop()
    clean = name.replace("(", "").replace(")", "")
    if clean == "ord":
        if not isinstance(top, str) or not top:
            raise ConfigError("ord ждёт непустую строку")
        return ord(top[0])
    if clean == "max":
        if not stack:
            raise ConfigError("пустой стек для max")
        other = stack.pop()
        return top if top > other else other
    raise ConfigError("неизвестная функция: %s" % name)


def push_value(kind, text, stack, defs, cache):
    """Положить значение токена на стек вычислений."""
    if kind == "NAME":
        stack.append(eval_name(text, defs, cache, set()))
    elif kind == "NUMBER":
        stack.append(int(text))
    else:
        stack.append(text[2:-1])


def take_args(stack):
    """Снять два числа со стека для операции."""
    try:
        right = stack.pop()
        left = stack.pop()
    except IndexError:
        raise ConfigError("мало значений для операции") from None
    return left, right


def eval_postfix(node, defs, cache):
    """Вычислить постфиксное выражение стековым автоматом."""
    stack = []
    for kid in node.children:
        kind = kid.type
        if kind in ("NAME", "NUMBER", "STRING"):
            push_value(kind, kid.value, stack, defs, cache)
        elif kind == "OP":
            left, right = take_args(stack)
            stack.append(apply_op(kid.value, left, right))
        elif kind == "FUNC":
            stack.append(apply_func(kid.value, stack))
        else:
            raise ConfigError("неизвестный токен")
    if stack[1:]:
        raise ConfigError("лишние значения в выражении")
    if not stack:
        raise ConfigError("пустое выражение")
    return stack[0]


def name_result(auto):
    """Придумать имя безымянному итогу."""
    return "result_%d" % auto


def evaluate(tree):
    """Вычислить именованные итоги верхнего уровня."""
    defs, order = collect_defs(tree)
    cache = {}
    for name in order:
        eval_name(name, defs, cache, set())
    results = []
    auto = 0
    for stmt in statements_of(tree):
        if stmt.data == "expr_stmt":
            node = stmt.children[0]
            if node.data == "postfix":
                value = eval_postfix(node, defs, cache)
            else:
                value = eval_node(node, defs, cache, set())
            auto += 1
            out_name = name_result(auto)
            if any(out_name == old for old, _ in results):
                raise ConfigError("повторное значение: %s" % out_name)
            results.append((out_name, value))
    return results
