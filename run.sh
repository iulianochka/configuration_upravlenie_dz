#!/bin/bash

echo "Пример 1: настройки веб-сервера"
echo "Файл examples/server.cfg:"
cat examples/server.cfg
echo '$ python src/main.py --input examples/server.cfg --output out.yaml'
python src/main.py --input examples/server.cfg --output out.yaml
echo "Результат в out.yaml:"
cat out.yaml

echo ""
echo "Пример 2: расписание учебной группы"
echo "Файл examples/timetable.cfg:"
cat examples/timetable.cfg
echo '$ python src/main.py --input examples/timetable.cfg --output out.yaml'
python src/main.py --input examples/timetable.cfg --output out.yaml
echo "Результат в out.yaml:"
cat out.yaml

echo ""
echo "Ошибка 1: комментарий не закрыт"
echo "Файл tests/data/unclosed_comment.cfg:"
cat tests/data/unclosed_comment.cfg
echo '$ python src/main.py --input tests/data/unclosed_comment.cfg --output out.yaml'
python src/main.py --input tests/data/unclosed_comment.cfg --output out.yaml

echo ""
echo "Ошибка 2: число не может быть нулём"
echo "Файл tests/data/bad_number.cfg:"
cat tests/data/bad_number.cfg
echo '$ python src/main.py --input tests/data/bad_number.cfg --output out.yaml'
python src/main.py --input tests/data/bad_number.cfg --output out.yaml

echo ""
echo "Ошибка 3: запятая после последнего значения"
echo "Файл tests/data/bad_array.cfg:"
cat tests/data/bad_array.cfg
echo '$ python src/main.py --input tests/data/bad_array.cfg --output out.yaml'
python src/main.py --input tests/data/bad_array.cfg --output out.yaml

echo ""
echo "Ошибка 4: константа не определена"
echo "Файл tests/data/undefined_constant.cfg:"
cat tests/data/undefined_constant.cfg
echo '$ python src/main.py --input tests/data/undefined_constant.cfg --output out.yaml'
python src/main.py --input tests/data/undefined_constant.cfg --output out.yaml

echo ""
echo "Ошибка 5: константа объявлена дважды"
echo "Файл tests/data/redefined_constant.cfg:"
cat tests/data/redefined_constant.cfg
echo '$ python src/main.py --input tests/data/redefined_constant.cfg --output out.yaml'
python src/main.py --input tests/data/redefined_constant.cfg --output out.yaml

echo ""
echo "Ошибка 6: входной файл не найден"
echo '$ python src/main.py --input no_such_file.cfg --output out.yaml'
python src/main.py --input no_such_file.cfg --output out.yaml

echo ""
echo "Автоматические тесты"
echo '$ python tests/run_tests.py'
python tests/run_tests.py