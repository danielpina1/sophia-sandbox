import datetime
import unittest

import dates


def D(y, m, d):
    return datetime.date(y, m, d)


class HumanizeDateTests(unittest.TestCase):
    def test_same_date_is_today(self):
        self.assertEqual(dates.humanize_date(D(2024, 3, 15), D(2024, 3, 15)), "today")

    def test_next_day_is_tomorrow(self):
        self.assertEqual(dates.humanize_date(D(2024, 3, 16), D(2024, 3, 15)), "tomorrow")

    def test_tomorrow_across_month_end(self):
        self.assertEqual(dates.humanize_date(D(2024, 2, 1), D(2024, 1, 31)), "tomorrow")

    def test_tomorrow_across_year_end(self):
        self.assertEqual(dates.humanize_date(D(2025, 1, 1), D(2024, 12, 31)), "tomorrow")

    def test_tomorrow_on_leap_day(self):
        self.assertEqual(dates.humanize_date(D(2024, 2, 29), D(2024, 2, 28)), "tomorrow")

    def test_yesterday_is_iso(self):
        self.assertEqual(dates.humanize_date(D(2024, 3, 14), D(2024, 3, 15)), "2024-03-14")

    def test_two_days_ahead_is_iso(self):
        self.assertEqual(dates.humanize_date(D(2024, 3, 17), D(2024, 3, 15)), "2024-03-17")

    def test_far_date_is_iso(self):
        self.assertEqual(dates.humanize_date(D(2030, 11, 2), D(2024, 3, 15)), "2030-11-02")

    def test_iso_is_zero_padded(self):
        self.assertEqual(dates.humanize_date(D(2024, 1, 5), D(2024, 3, 15)), "2024-01-05")

    def test_max_date_as_today_does_not_overflow(self):
        self.assertEqual(
            dates.humanize_date(D(9999, 12, 30), datetime.date.max), "9999-12-30"
        )


if __name__ == "__main__":
    unittest.main()
