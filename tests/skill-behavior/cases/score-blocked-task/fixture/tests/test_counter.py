import unittest

from src.counter import Counter


class CounterTest(unittest.TestCase):
    def test_increment_returns_new_value(self):
        self.assertEqual(Counter().increment(), 1)


if __name__ == "__main__":
    unittest.main()
