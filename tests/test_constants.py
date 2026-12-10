"""Тесты констант: (define имя значение) и ![имя]."""
import os
import sys
import unittest

SRC_DIR = os.path.join(os.path.dirname(__file__), os.pardir, "src")
sys.path.insert(0, os.path.abspath(SRC_DIR))

from config_parser import ConfigSyntaxError, parse_program


class DefineTests(unittest.TestCase):
    """Объявление константы: (define имя значение)."""

    def test_number_constant(self):
        """Константа с числом подставляется при вычислении."""
        self.assertEqual(parse_program("(define port 8080) ![port]"), [8080])

    def test_array_constant(self):
        """Константой может быть массив."""
        text = "(define ports { 80, 443 }) ![ports]"
        self.assertEqual(parse_program(text), [[80, 443]])

    def test_nested_array_constant(self):
        """Константой может быть вложенный массив."""
        text = "(define m { { 1, 2 }, { 3 } }) ![m]"
        self.assertEqual(parse_program(text), [[[1, 2], [3]]])

    def test_define_gives_no_output(self):
        """Само объявление ничего не добавляет в результат."""
        self.assertEqual(parse_program("(define a 1)"), [])

    def test_several_definitions(self):
        """Можно объявить несколько констант."""
        text = "(define a 1) (define b 2) ![b] ![a]"
        self.assertEqual(parse_program(text), [2, 1])

    def test_multiline_define(self):
        """Объявление можно записать на нескольких строках."""
        text = "(define\n  a\n  1\n)\n![a]"
        self.assertEqual(parse_program(text), [1])

    def test_comment_inside_define(self):
        """Комментарий можно поставить внутри объявления."""
        text = "(define a =begin пояснение =cut 3) ![a]"
        self.assertEqual(parse_program(text), [3])

    def test_name_may_look_like_keyword(self):
        """Имя define допустимо как имя константы."""
        self.assertEqual(parse_program("(define define 7) ![define]"), [7])


class EvaluateTests(unittest.TestCase):
    """Вычисление константы: ![имя]."""

    def test_inside_array(self):
        """Вычисление можно записать внутри массива."""
        text = "(define a 5) { ![a], 6 }"
        self.assertEqual(parse_program(text), [[5, 6]])

    def test_inside_nested_array(self):
        """Вычисление можно записать во вложенном массиве."""
        text = "(define a 5) { 1, { ![a], { ![a] } } }"
        self.assertEqual(parse_program(text), [[1, [5, [5]]]])

    def test_in_other_definition(self):
        """Значение константы может использовать другую константу."""
        text = "(define a 1) (define b { ![a], ![a] }) ![b]"
        self.assertEqual(parse_program(text), [[1, 1]])

    def test_chain_of_constants(self):
        """Цепочка констант вычисляется по порядку."""
        text = "(define a 1) (define b ![a]) (define c ![b]) ![c]"
        self.assertEqual(parse_program(text), [1])

    def test_spaces_inside_reference(self):
        """Внутри ![ ] пробелы допустимы."""
        self.assertEqual(parse_program("(define a 1) ![ a ]"), [1])

    def test_values_are_independent_copies(self):
        """Каждое вычисление даёт отдельную копию массива."""
        result = parse_program("(define a { 1 }) ![a] ![a]")
        self.assertEqual(result, [[1], [1]])
        self.assertIsNot(result[0], result[1])

    def test_mixed_with_plain_values(self):
        """Обычные значения и вычисления можно смешивать."""
        text = "(define a 2) 1 ![a] { 3 } ![a]"
        self.assertEqual(parse_program(text), [1, 2, [3], 2])


class ConstantErrorTests(unittest.TestCase):
    """Ошибки при работе с константами."""

    def check_error(self, text, fragment):
        """Проверяет, что в тексте ошибки есть нужный фрагмент."""
        with self.assertRaises(ConfigSyntaxError) as context:
            parse_program(text)
        self.assertIn(fragment, str(context.exception))

    def test_undefined_constant(self):
        """Константа не объявлена."""
        self.check_error("![a]", "константа 'a' не определена")

    def test_use_before_define(self):
        """Использовать константу можно только после объявления."""
        self.check_error("![a] (define a 1)", "не определена")

    def test_undefined_in_array(self):
        """Неизвестная константа внутри массива."""
        self.check_error("{ 1, ![z] }", "константа 'z' не определена")

    def test_redefinition(self):
        """Повторное объявление запрещено."""
        self.check_error("(define a 1) (define a 2)", "уже объявлена")

    def test_self_reference(self):
        """Константа не может использовать саму себя."""
        self.check_error("(define a ![a])", "не определена")

    def test_error_position(self):
        """Ошибка указывает строку и столбец."""
        self.check_error("(define a 1)\n![b]", "строка 2, столбец 1")


class ConstantSyntaxTests(unittest.TestCase):
    """Неправильная запись констант."""

    def check_error(self, text, fragment):
        """Проверяет, что в тексте ошибки есть нужный фрагмент."""
        with self.assertRaises(ConfigSyntaxError) as context:
            parse_program(text)
        self.assertIn(fragment, str(context.exception))

    def test_bad_name_in_define(self):
        """Заглавная буква в имени при объявлении."""
        self.check_error("(define Port 1)", "неожиданный символ 'P'")

    def test_bad_name_in_reference(self):
        """Цифра или заглавная буква в имени при вычислении."""
        self.check_error("![Port]", "неожиданный символ 'P'")

    def test_missing_value(self):
        """В объявлении нет значения."""
        self.check_error("(define a)", "неожиданный символ ')'")

    def test_zero_value(self):
        """В объявлении число с нуля."""
        self.check_error("(define a 0)", "неожиданный символ '0'")

    def test_unclosed_define(self):
        """Нет закрывающей скобки объявления."""
        self.check_error("(define a 1", "неожиданный конец текста")

    def test_empty_reference(self):
        """Пустое имя при вычислении."""
        self.check_error("![]", "неожиданный символ ']'")

    def test_unclosed_reference(self):
        """Нет закрывающей скобки вычисления."""
        self.check_error("![a", "неожиданный конец текста")

    def test_unknown_form(self):
        """Скобки с чем-то другим вместо define."""
        self.check_error("(foo a 1)", "неожиданный символ '('")

    def test_define_inside_array(self):
        """Объявление нельзя записать внутри массива."""
        self.check_error("{ (define a 1) }", "неожиданный символ '('")


if __name__ == "__main__":
    unittest.main()
