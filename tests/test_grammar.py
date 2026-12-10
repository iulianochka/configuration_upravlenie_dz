"""Тесты разбора чисел, массивов, имен и комментариев."""
import os
import sys
import unittest

SRC_DIR = os.path.join(os.path.dirname(__file__), os.pardir, "src")
sys.path.insert(0, os.path.abspath(SRC_DIR))

from config_parser import ConfigSyntaxError, parse_name, parse_program


class NumberTests(unittest.TestCase):
    """Числа: [1-9][0-9]*."""

    def test_single_digit(self):
        """Одна цифра."""
        self.assertEqual(parse_program("7"), [7])

    def test_many_digits(self):
        """Число из нескольких цифр, нули внутри разрешены."""
        self.assertEqual(parse_program("1050"), [1050])

    def test_zero_not_allowed(self):
        """Ноль не подходит под шаблон числа."""
        with self.assertRaises(ConfigSyntaxError):
            parse_program("0")

    def test_leading_zero_not_allowed(self):
        """Число не может начинаться с нуля."""
        with self.assertRaises(ConfigSyntaxError):
            parse_program("05")

    def test_negative_not_allowed(self):
        """Отрицательных чисел в языке нет."""
        with self.assertRaises(ConfigSyntaxError):
            parse_program("-5")

    def test_several_numbers(self):
        """Несколько чисел подряд дают список значений."""
        self.assertEqual(parse_program("1 2\n3"), [1, 2, 3])


class ArrayTests(unittest.TestCase):
    """Массивы: { значение, значение, ... }."""

    def test_flat_array(self):
        """Простой массив."""
        self.assertEqual(parse_program("{ 1, 2, 3 }"), [[1, 2, 3]])

    def test_without_spaces(self):
        """Пробелы не обязательны."""
        self.assertEqual(parse_program("{1,2,3}"), [[1, 2, 3]])

    def test_empty_array(self):
        """Пустой массив допустим."""
        self.assertEqual(parse_program("{}"), [[]])

    def test_nested_array(self):
        """Массив внутри массива."""
        result = parse_program("{ 1, { 2, { 3 } }, 4 }")
        self.assertEqual(result, [[1, [2, [3]], 4]])

    def test_multiline_array(self):
        """Массив можно записать на нескольких строках."""
        self.assertEqual(parse_program("{\n  1,\n  2\n}"), [[1, 2]])

    def test_trailing_comma_not_allowed(self):
        """После последнего значения запятой быть не должно."""
        with self.assertRaises(ConfigSyntaxError):
            parse_program("{ 1, }")

    def test_missing_comma(self):
        """Между значениями нужна запятая."""
        with self.assertRaises(ConfigSyntaxError):
            parse_program("{ 1 2 }")

    def test_unclosed_array(self):
        """Массив без закрывающей скобки."""
        with self.assertRaises(ConfigSyntaxError):
            parse_program("{ 1, 2")


class CommentTests(unittest.TestCase):
    """Многострочные комментарии: =begin ... =cut."""

    def test_comment_is_skipped(self):
        """Комментарий не попадает в результат."""
        text = "=begin\nЭто комментарий\n=cut\n5"
        self.assertEqual(parse_program(text), [5])

    def test_only_comment(self):
        """Текст из одного комментария это пустая программа."""
        self.assertEqual(parse_program("=begin\nтекст\n=cut\n"), [])

    def test_comment_inside_array(self):
        """Комментарий можно поставить между значениями."""
        text = "{ 1, =begin пояснение =cut 2 }"
        self.assertEqual(parse_program(text), [[1, 2]])

    def test_two_comments(self):
        """Комментариев может быть несколько."""
        text = "=begin a =cut 1 =begin b =cut 2"
        self.assertEqual(parse_program(text), [1, 2])

    def test_empty_text(self):
        """Пустой текст это пустая программа."""
        self.assertEqual(parse_program(""), [])

    def test_unclosed_comment(self):
        """Комментарий без =cut это ошибка."""
        with self.assertRaises(ConfigSyntaxError) as context:
            parse_program("=begin\nнет конца")
        self.assertIn("не закрыт", str(context.exception))


class NameTests(unittest.TestCase):
    """Имена: [_a-z]+."""

    def test_valid_names(self):
        """Подходящие имена."""
        for name in ["port", "_x", "max_size", "__"]:
            self.assertEqual(parse_name(name), name)

    def test_invalid_names(self):
        """Заглавные буквы, цифры и пустое имя не подходят."""
        for name in ["Port", "a1", "1a", "", "a-b"]:
            with self.assertRaises(ConfigSyntaxError):
                parse_name(name)


class ErrorMessageTests(unittest.TestCase):
    """Сообщения о синтаксических ошибках."""

    def check_message(self, text, fragment):
        """Проверяет, что в сообщении об ошибке есть нужный текст."""
        with self.assertRaises(ConfigSyntaxError) as context:
            parse_program(text)
        self.assertIn(fragment, str(context.exception))

    def test_line_and_column(self):
        """В сообщении указаны строка и столбец."""
        self.check_message("1\n2\n  x", "строка 3, столбец 3")

    def test_unexpected_symbol(self):
        """Сообщение называет лишний символ."""
        self.check_message("{ 1, }", "неожиданный символ '}'")

    def test_unexpected_end(self):
        """Сообщение об обрыве текста."""
        self.check_message("{ 1,", "неожиданный конец текста")

    def test_error_inside_nested_array(self):
        """Ошибка во вложенном массиве указывает на нужное место."""
        self.check_message("{ 1, { 2, 0 } }", "столбец 11")


if __name__ == "__main__":
    unittest.main()
