import unittest
from datetime import date

from overlap import find_overlap, periods_overlap


class OverlapTest(unittest.TestCase):
    def test_periods(self):
        start = date(2026, 12, 1)
        end = date(2026, 12, 5)
        self.assertTrue(periods_overlap(start, end, date(2026, 12, 4), date(2026, 12, 8)))
        self.assertFalse(periods_overlap(start, end, date(2026, 12, 5), date(2026, 12, 8)))

    def test_ignores_itself_and_finds_another(self):
        bookings = [
            {"id": 1, "pickup_on": date(2026, 12, 1), "return_on": date(2026, 12, 5)},
        ]
        self.assertIsNone(find_overlap(bookings, date(2026, 12, 2), date(2026, 12, 3), ignore_id=1))
        self.assertEqual(find_overlap(bookings, date(2026, 12, 4), date(2026, 12, 6)), 1)


if __name__ == "__main__":
    unittest.main()
