import unittest
from datetime import date

from eligibility import rent_eligibility


class RentEligibilityTest(unittest.TestCase):
    def test_cases(self):
        today = date(2026, 11, 30)
        cases = [
            ("valid today", "active", today, True, ""),
            ("valid later", "active", date(2027, 11, 30), True, ""),
            ("expired yesterday", "active", date(2026, 11, 29), False, "Licence has expired."),
            ("blocked", "blocked", date(2027, 11, 30), False, "Customer is blocked."),
            (
                "blocked and expired",
                "blocked",
                date(2026, 11, 29),
                False,
                "Customer is blocked and the licence has expired.",
            ),
        ]
        for name, status, expires, ok, reason in cases:
            with self.subTest(name):
                self.assertEqual(rent_eligibility(status, expires, today), (ok, reason))


if __name__ == "__main__":
    unittest.main()
