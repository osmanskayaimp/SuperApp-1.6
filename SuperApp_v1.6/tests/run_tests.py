import unittest
import sys
import os

if __name__ == "__main__":
    print("==================================================")
    print("🔍 Запуск диагностического сканирования юнит-тестов...")
    print("==================================================")
    
    # Проверяем физическое наличие папки tests
    if not os.path.exists("tests"):
        print("❌ Ошибка: Папка 'tests' не найдена в корневом каталоге проекта!")
        sys.exit(1)
        
    # Принудительно создаем __init__.py, если его забыли создать
    init_file = os.path.join("tests", "__init__.py")
    if not os.path.exists(init_file):
        with open(init_file, "w") as f:
            pass
        print("📝 Создан недостающий файл tests/__init__.py")

    # Добавляем корень проекта в пути импорта, чтобы убрать ModuleNotFoundError
    sys.path.append(os.path.abspath(os.path.dirname(__file__)))

    # Находим все тесты в папке tests
    loader = unittest.TestLoader()
    suite = loader.discover(start_dir="tests", pattern="test_*.py")
    
    total_tests = suite.countTestCases()
    print(f"📦 Обнаружено тестов для запуска: {total_tests}")
    print("--------------------------------------------------")
    
    if total_tests == 0:
        print("⚠️ Предупреждение: Тесты не найдены. Убедитесь, что:")
        print("  1. Файлы в папке 'tests' названы как 'test_schedule.py', 'test_budget.py' и т.д.")
        print("  2. Внутри файлов функции начинаются со слова 'test_'")
        sys.exit(0)
        
    # Запускаем тестирование с подробным текстовым выводом (verbosity=2)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    print("==================================================")
    if result.wasSuccessful():
        print("✅ Итог: ВСЕ ТЕСТЫ ПРОЙДЕНЫ УСПЕШНО!")
    else:
        print(f"❌ Итог: ОБНАРУЖЕНЫ ОШИБКИ! Ошибок: {len(result.errors)}, Падений: {len(result.failures)}")
    print("==================================================")
    
    sys.exit(not result.wasSuccessful())
