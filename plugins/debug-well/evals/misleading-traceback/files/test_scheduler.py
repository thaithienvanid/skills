import unittest
from cache import ResultCache
from scheduler import run_batch

class SchedulerTest(unittest.TestCase):
    def test_run_batch_returns_both_jobs(self):
        summary, count = run_batch(ResultCache())
        self.assertEqual(summary, 'Q1 OK')
        self.assertEqual(count, 42)

if __name__ == '__main__':
    unittest.main()
