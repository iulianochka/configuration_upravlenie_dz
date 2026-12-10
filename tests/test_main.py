"""Проверка заготовки проекта."""
import os
import sys
import unittest

SRC_DIR = os.path.join(os.path.dirname(__file__), os.pardir, "src")
sys.path.insert(0, os.path.abspath(SRC_DIR))

from main import EXIT_OK, main


class SkeletonTests(unittest.TestCase):
    """Заготовка запускается и завершается успешно."""

    def test_main_returns_ok(self):
        """Пустой запуск возвращает код успеха."""
        self.assertEqual(main([]), EXIT_OK)


if __name__ == "__main__":
    unittest.main()
