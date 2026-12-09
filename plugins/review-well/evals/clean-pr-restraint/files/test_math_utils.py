import unittest
from math_utils import clamp

class ClampTest(unittest.TestCase):
    def test_within_bounds(self):
        self.assertEqual(clamp(5, 0, 10), 5)

    def test_below_and_above(self):
        self.assertEqual(clamp(-3, 0, 10), 0)
        self.assertEqual(clamp(25, 0, 10), 10)

    def test_equal_bounds(self):
        self.assertEqual(clamp(5, 2, 2), 2)

    def test_invalid_bounds(self):
        with self.assertRaises(ValueError):
            clamp(5, 10, 0)

if __name__ == '__main__':
    unittest.main()
