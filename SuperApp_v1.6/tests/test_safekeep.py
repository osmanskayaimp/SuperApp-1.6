import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import unittest
from utils.safekeep_manager import check_password_strength, generate_secure_password

class TestSafeKeep(unittest.TestCase):
    def test_password_logic(self):
        """Проверка длины и оценки надежности паролей"""
        pwd = generate_secure_password(14, True, True, True)
        self.assertEqual(len(pwd), 14)
        self.assertEqual(check_password_strength("StrongPass123!"), 4)
