"""Тесты записи результата в YAML."""
import os
import sys
import unittest

SRC_DIR = os.path.join(os.path.dirname(__file__), os.pardir, "src")
sys.path.insert(0, os.path.abspath(SRC_DIR))

from yaml_output import to_document, to_yaml


class DocumentTests(unittest.TestCase):
    """Выбор того, что записывается в YAML."""

    def test_single_value_as_is(self):
        """Одно значение записывается как есть, без списка вокруг."""
        self.assertEqual(to_document([[1, 2]]), [1, 2])

    def test_several_values_make_list(self):
        """Несколько значений образуют список."""
        self.assertEqual(to_document([1, [2]]), [1, [2]])

    def test_no_values(self):
        """Если значений нет, получается пустой список."""
        self.assertEqual(to_document([]), [])


class YamlTextTests(unittest.TestCase):
    """Текст YAML."""

    def test_flat_array(self):
        """Простой массив."""
        self.assertEqual(to_yaml([[80, 443]]), "- 80\n- 443\n")

    def test_single_number(self):
        """Одно число без маркера конца документа."""
        self.assertEqual(to_yaml([5]), "5\n")

    def test_nested_array(self):
        """Вложенный массив записывается с отступами."""
        self.assertEqual(to_yaml([[1, [2, 3]]]), "- 1\n- - 2\n  - 3\n")

    def test_several_values(self):
        """Несколько значений верхнего уровня идут списком."""
        self.assertEqual(to_yaml([1, [2]]), "- 1\n- - 2\n")

    def test_empty_program(self):
        """Пустая программа даёт пустой список."""
        self.assertEqual(to_yaml([]), "[]\n")

    def test_empty_array(self):
        """Пустой массив внутри списка."""
        self.assertEqual(to_yaml([[1, []]]), "- 1\n- []\n")

    def test_no_aliases_for_repeated_arrays(self):
        """Один и тот же массив пишется полностью, без якорей."""
        shared = [1, 2]
        text = to_yaml([[shared, shared]])
        self.assertEqual(text, "- - 1\n  - 2\n- - 1\n  - 2\n")
        self.assertNotIn("&", text)
        self.assertNotIn("*", text)


if __name__ == "__main__":
    unittest.main()
