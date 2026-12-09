import unittest
from billing import receipt_subtotal

class BillingTest(unittest.TestCase):
    def test_subtotal(self):
        self.assertEqual(receipt_subtotal([1250, 750]), '$20.00')

if __name__ == '__main__':
    unittest.main()
