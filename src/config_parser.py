"""Разбор учебного конфигурационного языка: числа, массивы, имена.

Разбор текста выполняет библиотека pyparsing. Результат разбора это
обычные значения Python: число превращается в int, массив в list.
"""
import re

import pyparsing as pp

NUMBER_PATTERN = r"[1-9][0-9]*"
NAME_PATTERN = r"[_a-z]+"
COMMENT_PATTERN = r"=begin.*?=cut"
COMMENT_START = "=begin"


class ConfigSyntaxError(ValueError):
    """Синтаксическая ошибка в тексте конфигурации."""


def build_value():
    """Собирает правило для значения: число или массив (в том числе
    вложенный).

    Пример:
        "42"           ->  42
        "{ 1, { 2 } }"  ->  [1, [2]]
    """
    value = pp.Forward()
    number = pp.Regex(NUMBER_PATTERN).set_parse_action(
        lambda tokens: int(tokens[0])
    )
    rest = pp.ZeroOrMore(pp.Suppress(",") - value)
    items = pp.Optional(value + rest)
    array = pp.Group(pp.Suppress("{") - items - pp.Suppress("}"))
    array.set_parse_action(lambda tokens: [tokens[0].as_list()])
    value <<= number | array
    return value


def build_program():
    """Собирает правило для всей программы: ноль или больше значений.

    Многострочные комментарии =begin ... =cut пропускаются, как пробелы.
    """
    program = pp.ZeroOrMore(build_value())
    program.ignore(pp.Regex(COMMENT_PATTERN, flags=re.S))
    return program


PROGRAM = build_program()
NAME = pp.Regex(NAME_PATTERN)


def describe_error(text, err):
    """Описывает ошибку разбора по-русски с номером строки и столбца.

    Пример:
        text = "{ 1,", ошибка в конце  ->  "строка 1, столбец 5: ..."
    """
    line = pp.lineno(err.loc, text)
    column = pp.col(err.loc, text)
    if err.loc >= len(text):
        reason = "неожиданный конец текста"
    elif text.startswith(COMMENT_START, err.loc):
        reason = "комментарий не закрыт (нет строки =cut)"
    else:
        reason = f"неожиданный символ {text[err.loc]!r}"
    return f"строка {line}, столбец {column}: {reason}"


def parse_program(text):
    """Разбирает текст программы и возвращает список значений.

    Пример:
        "1 { 2, 3 }"  ->  [1, [2, 3]]
        "0"           ->  ошибка ConfigSyntaxError
    """
    try:
        result = PROGRAM.parse_string(text, parse_all=True)
    except pp.ParseBaseException as err:
        raise ConfigSyntaxError(describe_error(text, err)) from None
    return result.as_list()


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
