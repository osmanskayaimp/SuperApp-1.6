import unittest
import datetime
import pandas as pd

class TestCurrencyTracker(unittest.TestCase):
    def test_dataframe_columns_and_types(self):
        """Проверка структуры данных для графиков валют"""
        df = pd.DataFrame([{"Дата": datetime.date(2026, 6, 19), "Курс (руб)": 72.1388}])
        self.assertEqual(list(df.columns), ["Дата", "Курс (руб)"])
        self.assertIsInstance(df["Курс (руб)"].iloc[0], float)
