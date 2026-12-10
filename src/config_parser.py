"""Разбор учебного конфигурационного языка.

Язык состоит из чисел, массивов, комментариев и констант. Разбор текста
выполняет библиотека pyparsing. Результат это обычные значения Python:
число превращается в int, массив в list.

Константы вычисляются при трансляции: (define имя значение) запоминает
значение, а ![имя] подставляет его в то место, где записано.
"""
import copy
import re

import pyparsing as pp

NUMBER_PATTERN = r"[1-9][0-9]*"
NAME_PATTERN = r"[_a-z]+"
COMMENT_PATTERN = r"=begin.*?=cut"
COMMENT_START = "=begin"
DEFINE_WORD = "define"

NAME = pp.Regex(NAME_PATTERN)


class ConfigSyntaxError(ValueError):
    """Ошибка в тексте конфигурации (синтаксис или константы)."""


class Reference:
    """Вычисление константы ![имя]: имя и место записи в тексте."""

    def __init__(self, name, loc):
        self.name = name
        self.loc = loc


class Definition:
    """Объявление константы (define имя значение)."""

    def __init__(self, name, value, loc):
        self.name = name
        self.value = value
        self.loc = loc


def make_reference(text, loc, tokens):
    """Превращает разобранный ![имя] в объект Reference."""
    return Reference(tokens[0], loc)


def make_definition(text, loc, tokens):
    """Превращает разобранный (define имя значение) в Definition."""
    return Definition(tokens[0], tokens[1], loc)


def build_value():
    """Собирает правило для значения: число, массив или ![имя].

    Массив может быть вложенным и содержать вычисления констант.

    Пример:
        "42"            ->  42
        "{ 1, { 2 } }"   ->  [1, [2]]
    """
    value = pp.Forward()
    number = pp.Regex(NUMBER_PATTERN).set_parse_action(
        lambda tokens: int(tokens[0])
    )
    reference = pp.Suppress("![") - NAME - pp.Suppress("]")
    reference.set_parse_action(make_reference)
    rest = pp.ZeroOrMore(pp.Suppress(",") - value)
    items = pp.Optional(value + rest)
    array = pp.Group(pp.Suppress("{") - items - pp.Suppress("}"))
    array.set_parse_action(lambda tokens: [tokens[0].as_list()])
    value <<= number | reference | array
    return value


def build_definition(value):
    """Собирает правило объявления константы (define имя значение)."""
    head = pp.Suppress("(") + pp.Suppress(pp.Keyword(DEFINE_WORD))
    definition = head - NAME - value - pp.Suppress(")")
    return definition.set_parse_action(make_definition)


def build_program():
    """Собирает правило для всей программы.

    Программа это ноль или больше объявлений и значений. Многострочные
    комментарии =begin ... =cut пропускаются, как пробелы.
    """
    value = build_value()
    program = pp.ZeroOrMore(build_definition(value) | value)
    program.ignore(pp.Regex(COMMENT_PATTERN, flags=re.S))
    return program


PROGRAM = build_program()


def position(text, loc):
    """Возвращает место в тексте в виде 'строка 2, столбец 5'."""
    return f"строка {pp.lineno(loc, text)}, столбец {pp.col(loc, text)}"


def describe_error(text, err):
    """Описывает ошибку разбора по-русски с номером строки и столбца.

    Пример:
        text = "{ 1,", ошибка в конце  ->  "строка 1, столбец 5: ..."
    """
    if err.loc >= len(text):
        reason = "неожиданный конец текста"
    elif text.startswith(COMMENT_START, err.loc):
        reason = "комментарий не закрыт (нет строки =cut)"
    else:
        reason = f"неожиданный символ {text[err.loc]!r}"
    return f"{position(text, err.loc)}: {reason}"


def resolve(node, constants, text):
    """Заменяет все ![имя] внутри значения на их значения.

    Пример:
        constants = {"a": 5}, node = [1, Reference("a")]  ->  [1, 5]
    """
    if isinstance(node, Reference):
        if node.name not in constants:
            raise ConfigSyntaxError(
                f"{position(text, node.loc)}: "
                f"константа '{node.name}' не определена"
            )
        return copy.deepcopy(constants[node.name])
    if isinstance(node, list):
        return [resolve(item, constants, text) for item in node]
    return node


def define_constant(definition, constants, text):
    """Запоминает значение константы или сообщает о повторном объявлении."""
    if definition.name in constants:
        raise ConfigSyntaxError(
            f"{position(text, definition.loc)}: "
            f"константа '{definition.name}' уже объявлена"
        )
    constants[definition.name] = resolve(definition.value, constants, text)


def evaluate(items, text):
    """Выполняет объявления по порядку и возвращает значения верхнего
    уровня с подставленными константами.

    Пример:
        [Definition("a", 5), Reference("a")]  ->  [5]
    """
    constants = {}
    result = []
    for item in items:
        if isinstance(item, Definition):
            define_constant(item, constants, text)
        else:
            result.append(resolve(item, constants, text))
    return result


def parse_program(text):
    """Разбирает текст программы и возвращает список значений.

    Пример:
        "1 { 2, 3 }"                 ->  [1, [2, 3]]
        "(define a 5) { ![a], 6 }"   ->  [[5, 6]]
        "0"                          ->  ошибка ConfigSyntaxError
    """
    try:
        items = PROGRAM.parse_string(text, parse_all=True).as_list()
    except pp.ParseBaseException as err:
        raise ConfigSyntaxError(describe_error(text, err)) from None
    return evaluate(items, text)


def parse_name(text):
    """Проверяет имя (только буквы a-z и знак подчеркивания) и
    возвращает его.

    Пример:
        "max_size"  ->  "max_size"
        "Port1"     ->  ошибка ConfigSyntaxError
    """
    try:
        return NAME.parse_string(text, parse_all=True)[0]
    except pp.ParseBaseException as err:
        raise ConfigSyntaxError(describe_error(text, err)) from None