"""Тесты командной строки: файл на учебном языке -> файл YAML."""
import contextlib
import io
import os
import subprocess
import sys
import tempfile
import unittest

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.join(TESTS_DIR, os.pardir)
SRC_DIR = os.path.abspath(os.path.join(ROOT_DIR, "src"))
MAIN_FILE = os.path.join(SRC_DIR, "main.py")
EXAMPLES_DIR = os.path.join(ROOT_DIR, "examples")
DATA_DIR = os.path.join(TESTS_DIR, "data")
sys.path.insert(0, SRC_DIR)

from main import EXIT_ERROR, EXIT_OK, main


def read_file(path):
    """Читает текстовый файл в кодировке UTF-8."""
    with open(path, encoding="utf-8") as file:
        return file.read()


class CliTestCase(unittest.TestCase):
    """Общие помощники для проверки командной строки."""

    def setUp(self):
        """Создает временную папку для выходных файлов."""
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.output = os.path.join(self.folder.name, "out.yaml")

    def run_cli(self, source, *extra):
        """Запускает main и возвращает код завершения и текст ошибок."""
        errors = io.StringIO()
        args = ["--input", source, "--output", self.output, *extra]
        with contextlib.redirect_stderr(errors):
            with contextlib.redirect_stdout(io.StringIO()):
                code = main(args)
        return code, errors.getvalue()

    def write_source(self, text):
        """Создает входной файл с указанным текстом и возвращает путь."""
        path = os.path.join(self.folder.name, "in.cfg")
        with open(path, "w", encoding="utf-8") as file:
            file.write(text)
        return path


class SuccessTests(CliTestCase):
    """Успешный перевод."""

    def test_output_file_is_written(self):
        """Результат записывается в файл, указанный ключом --output."""
        source = self.write_source("(define a 5) { ![a], 6 }")
        code, _ = self.run_cli(source)
        self.assertEqual(code, EXIT_OK)
        self.assertEqual(read_file(self.output), "- 5\n- 6\n")

    def test_short_keys(self):
        """Работают короткие ключи -i и -o."""
        source = self.write_source("{ 1 }")
        with contextlib.redirect_stdout(io.StringIO()):
            code = main(["-i", source, "-o", self.output])
        self.assertEqual(code, EXIT_OK)
        self.assertEqual(read_file(self.output), "- 1\n")

    def test_message_names_output(self):
        """На экран выводится сообщение с именем выходного файла."""
        source = self.write_source("1")
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            main(["-i", source, "-o", self.output])
        self.assertIn(self.output, stdout.getvalue())

    def test_russian_comment(self):
        """Русский текст в комментариях читается без ошибок."""
        source = self.write_source("=begin Привет, мир =cut 7")
        code, _ = self.run_cli(source)
        self.assertEqual(code, EXIT_OK)
        self.assertEqual(read_file(self.output), "7\n")

    def test_empty_input(self):
        """Пустой входной файл даёт пустой список."""
        source = self.write_source("")
        self.run_cli(source)
        self.assertEqual(read_file(self.output), "[]\n")


class ExampleTests(CliTestCase):
    """Примеры конфигураций из папки examples."""

    def check_example(self, name):
        """Переводит examples/<name>.cfg и сравнивает с examples/<name>.yaml."""
        source = os.path.join(EXAMPLES_DIR, f"{name}.cfg")
        code, _ = self.run_cli(source)
        self.assertEqual(code, EXIT_OK)
        expected = read_file(os.path.join(EXAMPLES_DIR, f"{name}.yaml"))
        self.assertEqual(read_file(self.output), expected)

    def test_server_example(self):
        """Пример: настройки веб-сервера."""
        self.check_example("server")

    def test_timetable_example(self):
        """Пример: расписание учебной группы."""
        self.check_example("timetable")


class ErrorTests(CliTestCase):
    """Ошибки: сообщение, код 1 и отсутствие выходного файла."""

    def check_error(self, name, fragment):
        """Проверяет ошибку для файла из tests/data."""
        source = os.path.join(DATA_DIR, name)
        code, errors = self.run_cli(source)
        self.assertEqual(code, EXIT_ERROR)
        self.assertIn(fragment, errors)
        self.assertFalse(os.path.exists(self.output))

    def test_unclosed_comment(self):
        """Комментарий без =cut."""
        self.check_error("unclosed_comment.cfg", "комментарий не закрыт")

    def test_zero_number(self):
        """Число 0 не подходит под шаблон."""
        self.check_error("bad_number.cfg", "строка 2, столбец 14")

    def test_trailing_comma(self):
        """Запятая после последнего значения."""
        self.check_error("bad_array.cfg", "неожиданный символ '}'")

    def test_undefined_constant(self):
        """Константа не определена."""
        self.check_error("undefined_constant.cfg", "'host' не определена")

    def test_redefined_constant(self):
        """Константа объявлена дважды."""
        self.check_error("redefined_constant.cfg", "уже объявлена")

    def test_message_has_file_name(self):
        """В сообщении об ошибке указан входной файл."""
        self.check_error("bad_array.cfg", "bad_array.cfg")

    def test_missing_input_file(self):
        """Входного файла нет."""
        code, errors = self.run_cli(os.path.join(DATA_DIR, "нет.cfg"))
        self.assertEqual(code, EXIT_ERROR)
        self.assertIn("не найден файл", errors)

    def test_error_keeps_old_output(self):
        """Старый выходной файл не затирается при ошибке."""
        with open(self.output, "w", encoding="utf-8") as file:
            file.write("старое\n")
        self.run_cli(os.path.join(DATA_DIR, "bad_array.cfg"))
        self.assertEqual(read_file(self.output), "старое\n")

    def test_not_utf8_input(self):
        """Файл не в кодировке UTF-8."""
        path = os.path.join(self.folder.name, "cp1251.cfg")
        with open(path, "wb") as file:
            file.write("=begin Привет =cut".encode("cp1251"))
        code, errors = self.run_cli(path)
        self.assertEqual(code, EXIT_ERROR)
        self.assertIn("UTF-8", errors)


class ProcessTests(CliTestCase):
    """Запуск src/main.py как отдельной программы."""

    def run_process(self, *args):
        """Запускает программу и возвращает результат процесса."""
        env = dict(os.environ, PYTHONIOENCODING="utf-8")
        command = [sys.executable, MAIN_FILE, *args]
        return subprocess.run(command, capture_output=True, env=env)

    def test_exit_code_and_file(self):
        """Программа создаёт файл и завершается с кодом 0."""
        source = os.path.join(EXAMPLES_DIR, "server.cfg")
        result = self.run_process("-i", source, "-o", self.output)
        self.assertEqual(result.returncode, 0)
        self.assertTrue(os.path.exists(self.output))

    def test_error_exit_code(self):
        """При ошибке программа завершается с кодом 1."""
        source = os.path.join(DATA_DIR, "bad_array.cfg")
        result = self.run_process("-i", source, "-o", self.output)
        self.assertEqual(result.returncode, 1)
        self.assertIn("Ошибка:", result.stderr.decode("utf-8"))

    def test_missing_keys(self):
        """Без обязательных ключей программа не запускается."""
        result = self.run_process()
        self.assertNotEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
