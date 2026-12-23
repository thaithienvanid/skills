import unittest
from permissions import effective_scopes


class PermissionsTest(unittest.TestCase):
    def test_admin_override_for_guest(self):
        scopes = effective_scopes('guest', extra=['delete'])
        self.assertIn('delete', scopes)

    def test_guest_cannot_delete(self):
        scopes = effective_scopes('guest')
        self.assertEqual(scopes, ['read'])


if __name__ == '__main__':
    unittest.main()
