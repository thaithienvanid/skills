import unittest
from datetime import date
from subscription import is_active

class SubTest(unittest.TestCase):
    def test_mid_period(self):
        self.assertTrue(is_active(date(2026, 1, 1), date(2026, 1, 31), date(2026, 1, 15)))

if __name__ == '__main__':
    unittest.main()
