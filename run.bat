@echo off
chcp 65001 >nul

echo Автоматические тесты
echo ^> python -m unittest discover -s tests -v
python -m unittest discover -s tests -v
