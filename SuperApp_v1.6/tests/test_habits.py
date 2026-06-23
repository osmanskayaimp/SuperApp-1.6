import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import unittest
from utils.habit_tracker import calculate_streaks

class TestHabitTracker(unittest.TestCase):
    def test_streaks_calculation(self):
        """Проверка алгоритма расчета серий привычек"""
        history = {"2026-06-15": "done", "2026-06-16": "done", "2026-06-17": "skipped"}
        _, max_streak = calculate_streaks(history)
        self.assertEqual(max_streak, 2)
