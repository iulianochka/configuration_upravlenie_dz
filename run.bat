@echo off
chcp 65001 >nul

echo Автоматические тесты
echo ^> python tests\run_tests.py
python tests\run_tests.py