import unittest
import pandas as pd

class TestBudgetManager(unittest.TestCase):
    def test_balance_math(self):
        """Проверка математики расчета баланса кошелька"""
        df = pd.DataFrame([
            {"Тип": "Доход", "Сумма": 10000.0},
            {"Тип": "Расход", "Сумма": 2500.0}
        ])
        income = df[df["Тип"] == "Доход"]["Сумма"].sum()
        expense = df[df["Тип"] == "Расход"]["Сумма"].sum()
        self.assertEqual(income - expense, 7500.0)
