"""Запуск всех тестов с удобным для чтения выводом.

Каждая группа тестов получает заголовок, а между тестами стоит пустая
строка. В конце печатается краткий итог.
"""
import os
import sys
import unittest

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
EXIT_FAILED = 1
EXIT_OK = 0


class ReadableResult(unittest.TestResult):
    """Результат тестов: заголовок группы, описание и пустая строка."""

    def __init__(self, stream):
        super().__init__()
        self.stream = stream
        self.group = None

    def say(self, text=""):
        """Печатает одну строку."""
        self.stream.write(text + "\n")

    def startTest(self, test):
        """Печатает заголовок, когда начинается новая группа тестов."""
        super().startTest(test)
        if type(test) is not self.group:
            self.group = type(test)
            title = (self.group.__doc__ or self.group.__name__).strip()
            self.say(f"\n{title}\n")

    def report(self, status, test):
        """Печатает результат теста: статус, описание, имя, пустая строка."""
        self.say(f"  [{status}]  {describe(test)}")
        self.say(f"        {test.id().split('.')[-1]}")
        self.say()

    def addSuccess(self, test):
        """Тест прошел."""
        super().addSuccess(test)
        self.report("ok", test)

    def addFailure(self, test, err):
        """Проверка внутри теста не сошлась."""
        super().addFailure(test, err)
        self.report("FAIL", test)

    def addError(self, test, err):
        """В тесте произошла непредвиденная ошибка."""
        super().addError(test, err)
        self.report("ERROR", test)


def describe(test):
    """Возвращает описание теста: первую строку его docstring или имя."""
    return test.shortDescription() or test.id()


def print_problems(result):
    """Печатает подробности для каждого упавшего теста."""
    problems = result.failures + result.errors
    if problems:
        result.say("\nПодробности о тестах, которые не прошли:")
    for test, details in problems:
        result.say(f"\n{describe(test)}")
        result.say(details)


def print_summary(result):
    """Печатает краткий итог."""
    failed = len(result.failures) + len(result.errors)
    verdict = "OK" if result.wasSuccessful() else "FAILED"
    result.say("\nИтог")
    result.say(f"Всего тестов: {result.testsRun}")
    result.say(f"Не прошло: {failed}")
    result.say(f"Результат: {verdict}")


def main():
    """Находит и запускает все тесты, возвращает код завершения.

    Пример:
        все тесты прошли   ->  0
        есть упавший тест  ->  1
    """
    suite = unittest.TestLoader().discover(TESTS_DIR)
    result = ReadableResult(sys.stdout)
    suite.run(result)
    print_problems(result)
    print_summary(result)
    return EXIT_OK if result.wasSuccessful() else EXIT_FAILED


if __name__ == "__main__":
    sys.exit(main())