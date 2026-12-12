"""Инструмент командной строки: учебный конфигурационный язык -> YAML.

Запуск:
    python src/main.py --input config.cfg --output config.yaml
"""
import argparse
import sys

from config_parser import ConfigSyntaxError, parse_program
from yaml_output import to_yaml

EXIT_OK = 0
EXIT_ERROR = 1
ENCODING = "utf-8"


def parse_args(argv):
    """Разбирает ключи командной строки.

    Пример:
        ["-i", "a.cfg", "-o", "a.yaml"]  ->  input="a.cfg", output="a.yaml"
    """
    parser = argparse.ArgumentParser(
        description="Перевод учебного конфигурационного языка в YAML"
    )
    parser.add_argument("-i", "--input", required=True,
                        help="файл с текстом на учебном языке")
    parser.add_argument("-o", "--output", required=True,
                        help="файл, в который будет записан YAML")
    return parser.parse_args(argv)


def convert(source_path, target_path):
    """Читает файл на учебном языке и записывает результат в YAML.

    Выходной файл создается только после успешного разбора: если в тексте
    есть ошибка, он не появляется и не перезаписывается.
    """
    with open(source_path, encoding=ENCODING) as source:
        text = source.read()
    document = to_yaml(parse_program(text))
    with open(target_path, "w", encoding=ENCODING, newline="\n") as target:
        target.write(document)


def fail(message):
    """Печатает сообщение об ошибке и возвращает код ошибки."""
    print(f"Ошибка: {message}", file=sys.stderr)
    return EXIT_ERROR


def main(argv=None):
    """Запускает инструмент и возвращает код завершения.

    Примеры:
        main(["-i", "a.cfg", "-o", "a.yaml"])  ->  0, файл a.yaml создан
        main(["-i", "нет.cfg", "-o", "a.yaml"])  ->  1, печатает ошибку
    """
    args = parse_args(argv)
    try:
        convert(args.input, args.output)
    except FileNotFoundError as err:
        return fail(f"не найден файл или папка: {err.filename}")
    except OSError as err:
        return fail(f"{err.strerror}: {err.filename}")
    except UnicodeDecodeError:
        return fail(f"файл {args.input} должен быть в кодировке UTF-8")
    except ConfigSyntaxError as err:
        return fail(f"{args.input}: {err}")
    print(f"Готово: результат записан в {args.output}")
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())