import unittest
from sync import sync_contacts

SAMPLE_CRM_PAYLOAD = {
    'contacts': [
        {'id': 'c1', 'emailAddress': 'Alice@Example.com'},
        {'id': 'c2', 'emailAddress': 'Bob@Example.com'},
    ]
}

class SyncTest(unittest.TestCase):
    def test_imports_crm_payload(self):
        store = {}
        n = sync_contacts(SAMPLE_CRM_PAYLOAD, store)
        self.assertEqual(n, 2)
        self.assertEqual(store['c1'], 'alice@example.com')

if __name__ == '__main__':
    unittest.main()
