"""Запись результата в формат YAML."""
import yaml


class NoAliasDumper(yaml.SafeDumper):
    """Запись YAML без якорей и ссылок: каждый массив пишется полностью."""

    def ignore_aliases(self, data):
        """Не создавать ссылки на повторяющиеся объекты."""
        return True


def to_document(values):
    """Выбирает, что записать в YAML: одно значение или их список.

    Пример:
        [[1, 2]]  ->  [1, 2]     (одно значение записывается как есть)
        [1, [2]]  ->  [1, [2]]   (несколько значений образуют список)
        []        ->  []
    """
    if len(values) == 1:
        return values[0]
    return values


def to_yaml(values):
    """Превращает список значений верхнего уровня в текст YAML.

    Пример:
        [[80, 443]]  ->  "- 80\\n- 443\\n"
        [5]          ->  "5\\n"
    """
    document = to_document(values)
    if isinstance(document, int):
        return f"{document}\n"
    return yaml.dump(
        document,
        Dumper=NoAliasDumper,
        default_flow_style=False,
        allow_unicode=True,
    )
