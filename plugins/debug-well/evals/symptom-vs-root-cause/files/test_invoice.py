import unittest
from invoice import total_cents

class InvoiceTest(unittest.TestCase):
    def test_ten_percent(self):
        self.assertEqual(total_cents(1000, '10%'), 900)

    def test_no_promo(self):
        self.assertEqual(total_cents(1000), 1000)

if __name__ == '__main__':
    unittest.main()
