import datetime
import doctest
import typing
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

    def test_previous_day_is_yesterday(self):
        self.assertEqual(dates.humanize_date(D(2024, 3, 14), D(2024, 3, 15)), "yesterday")

    def test_yesterday_across_month_start(self):
        self.assertEqual(dates.humanize_date(D(2024, 1, 31), D(2024, 2, 1)), "yesterday")

    def test_yesterday_across_year_start(self):
        self.assertEqual(dates.humanize_date(D(2024, 12, 31), D(2025, 1, 1)), "yesterday")

    def test_yesterday_on_leap_day(self):
        self.assertEqual(dates.humanize_date(D(2024, 2, 29), D(2024, 3, 1)), "yesterday")

    def test_two_days_ago_is_iso(self):
        self.assertEqual(dates.humanize_date(D(2024, 3, 13), D(2024, 3, 15)), "2024-03-13")

    def test_two_days_ahead_is_iso(self):
        self.assertEqual(dates.humanize_date(D(2024, 3, 17), D(2024, 3, 15)), "2024-03-17")

    def test_far_date_is_iso(self):
        self.assertEqual(dates.humanize_date(D(2030, 11, 2), D(2024, 3, 15)), "2030-11-02")

    def test_iso_is_zero_padded(self):
        self.assertEqual(dates.humanize_date(D(2024, 1, 5), D(2024, 3, 15)), "2024-01-05")

    def test_max_date_as_today_does_not_overflow(self):
        self.assertEqual(
            dates.humanize_date(D(9999, 12, 29), datetime.date.max), "9999-12-29"
        )

    def test_min_date_as_today_does_not_overflow(self):
        self.assertEqual(dates.humanize_date(D(1, 1, 3), datetime.date.min), "0001-01-03")


class WeekdayNameTests(unittest.TestCase):
    def test_every_day_of_one_week(self):
        names = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        for day, name in enumerate(names, start=11):
            with self.subTest(day=day):
                self.assertEqual(dates.weekday_name(D(2024, 3, day)), name)

    def test_leap_day(self):
        self.assertEqual(dates.weekday_name(D(2024, 2, 29)), "Thursday")

    def test_year_end(self):
        self.assertEqual(dates.weekday_name(D(2024, 12, 31)), "Tuesday")

    def test_min_date(self):
        self.assertEqual(dates.weekday_name(datetime.date.min), "Monday")

    def test_max_date(self):
        self.assertEqual(dates.weekday_name(datetime.date.max), "Friday")

    def test_short_names_of_one_week(self):
        names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        for day, name in enumerate(names, start=11):
            with self.subTest(day=day):
                self.assertEqual(dates.weekday_name(D(2024, 3, day), short=True), name)

    def test_every_name_round_trips_through_short(self):
        # 2024-03-11 .. 2024-03-17 is Monday .. Sunday: one date per weekday.
        seen = set()
        for day in range(11, 18):
            d = D(2024, 3, day)
            full = dates.weekday_name(d)
            seen.add(full)
            with self.subTest(name=full):
                self.assertEqual(dates.weekday_name(d, short=True), full[:3])
        self.assertEqual(len(seen), 7)

    def test_short_false_gives_full_name(self):
        self.assertEqual(dates.weekday_name(D(2024, 2, 29), short=False), "Thursday")

    def test_non_date_raises_type_error(self):
        for value in ["2024-03-11", 20240311, None, (2024, 3, 11)]:
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    dates.weekday_name(value)

    def test_non_date_raises_type_error_when_short(self):
        with self.assertRaises(TypeError):
            dates.weekday_name("2024-03-11", short=True)

    def test_docstring_example_runs(self):
        finder = doctest.DocTestFinder()
        runner = doctest.DocTestRunner()
        for test in finder.find(dates.weekday_name, "weekday_name", globs=vars(dates)):
            runner.run(test)
        result = runner.summarize(verbose=False)
        self.assertGreaterEqual(result.attempted, 1)
        self.assertEqual(result.failed, 0)

    def test_type_hints(self):
        self.assertEqual(
            typing.get_type_hints(dates.weekday_name),
            {"d": datetime.date, "short": bool, "return": str},
        )


if __name__ == "__main__":
    unittest.main()
