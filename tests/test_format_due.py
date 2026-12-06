import datetime
import unittest

import todo


class FormatDueTest(unittest.TestCase):
    today = datetime.date(2026, 12, 6)

    def test_same_day_is_today(self):
        self.assertEqual(todo.format_due(self.today, today=self.today), "today")

    def test_next_day_is_tomorrow(self):
        date = datetime.date(2026, 12, 7)
        self.assertEqual(todo.format_due(date, today=self.today), "tomorrow")

    def test_previous_day_is_iso(self):
        date = datetime.date(2026, 12, 5)
        self.assertEqual(todo.format_due(date, today=self.today), "2026-12-05")

    def test_earlier_past_date_is_iso(self):
        date = datetime.date(2026, 12, 4)
        self.assertEqual(todo.format_due(date, today=self.today), "2026-12-04")

    def test_later_date_is_iso(self):
        date = datetime.date(2026, 12, 24)
        self.assertEqual(todo.format_due(date, today=self.today), "2026-12-24")

    def test_year_boundary(self):
        self.assertEqual(
            todo.format_due(datetime.date(2027, 1, 1), today=datetime.date(2026, 12, 31)),
            "tomorrow",
        )

    def test_year_boundary_previous_day_is_iso(self):
        self.assertEqual(
            todo.format_due(datetime.date(2026, 12, 31), today=datetime.date(2027, 1, 1)),
            "2026-12-31",
        )

    def test_month_boundary(self):
        self.assertEqual(
            todo.format_due(datetime.date(2026, 12, 1), today=datetime.date(2026, 11, 30)),
            "tomorrow",
        )

    def test_default_today_is_real_today(self):
        self.assertEqual(todo.format_due(datetime.date.today()), "today")


if __name__ == "__main__":
    unittest.main()
