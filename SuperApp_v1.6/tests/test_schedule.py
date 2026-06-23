import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.schedule_manager import ScheduleEngine
import unittest

class TestScheduleManager(unittest.TestCase):
    def test_lessons_validation(self):
        """Проверка защиты от некорректного времени пар"""
        engine = ScheduleEngine()
        engine.lessons = [] # Изолируем тест
        success, _ = engine.add_lesson("Программирование", "Понедельник", "12:00", "11:00", "Лекция", "302")
        self.assertFalse(success) # Ожидаем False, так как время начала позже времени конца
