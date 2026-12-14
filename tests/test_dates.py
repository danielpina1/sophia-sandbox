import datetime
import doctest
import inspect
import typing
import unittest
from unittest import mock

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


class DaysUntilTests(unittest.TestCase):
    def test_same_day_is_zero(self):
        self.assertEqual(dates.days_until(D(2024, 3, 15), D(2024, 3, 15)), 0)

    def test_d_equal_to_today_is_zero(self):
        for today in (D(2024, 3, 15), D(2024, 2, 29), D(2024, 12, 31), datetime.date.min, datetime.date.max):
            with self.subTest(today=today):
                result = dates.days_until(today, today)
                self.assertEqual(result, 0)
                self.assertIs(type(result), int)

    def test_tomorrow_and_yesterday(self):
        self.assertEqual(dates.days_until(D(2024, 3, 16), D(2024, 3, 15)), 1)
        self.assertEqual(dates.days_until(D(2024, 3, 14), D(2024, 3, 15)), -1)

    def test_farther_future_and_past(self):
        self.assertEqual(dates.days_until(D(2024, 3, 25), D(2024, 3, 15)), 10)
        self.assertEqual(dates.days_until(D(2024, 3, 5), D(2024, 3, 15)), -10)

    def test_month_end_in_leap_year(self):
        self.assertEqual(dates.days_until(D(2024, 3, 1), D(2024, 2, 28)), 2)

    def test_year_end(self):
        self.assertEqual(dates.days_until(D(2025, 1, 1), D(2024, 12, 31)), 1)

    def test_whole_leap_year(self):
        self.assertEqual(dates.days_until(D(2025, 1, 1), D(2024, 1, 1)), 366)

    def test_datetime_d_uses_its_date(self):
        cases = [
            (datetime.datetime(2024, 3, 16, 23, 59), 1),
            (datetime.datetime(2024, 3, 15, 0, 1), 0),
            (datetime.datetime(2024, 3, 14, 12, 0), -1),
        ]
        for d, expected in cases:
            with self.subTest(d=d):
                result = dates.days_until(d, D(2024, 3, 15))
                self.assertEqual(result, expected)
                self.assertIs(type(result), int)

    def test_result_is_int(self):
        self.assertIs(type(dates.days_until(D(2024, 3, 16), D(2024, 3, 15))), int)

    def test_full_date_range(self):
        self.assertEqual(dates.days_until(datetime.date.max, datetime.date.min), 3652058)
        self.assertEqual(dates.days_until(datetime.date.min, datetime.date.max), -3652058)


class IsWeekendTests(unittest.TestCase):
    def test_every_day_of_one_week(self):
        # 2024-03-11 .. 2024-03-17 is Monday .. Sunday: each weekday maps to its flag.
        week = [
            (D(2024, 3, 11), "Monday", False),
            (D(2024, 3, 12), "Tuesday", False),
            (D(2024, 3, 13), "Wednesday", False),
            (D(2024, 3, 14), "Thursday", False),
            (D(2024, 3, 15), "Friday", False),
            (D(2024, 3, 16), "Saturday", True),
            (D(2024, 3, 17), "Sunday", True),
        ]
        for d, name, expected in week:
            with self.subTest(day=name):
                self.assertEqual(dates.weekday_name(d), name)
                self.assertIs(dates.is_weekend(d), expected)
        self.assertEqual(sorted(name for _, name, flag in week if flag), ["Saturday", "Sunday"])

    def test_every_day_of_a_week_across_year_end(self):
        # 2024-12-28 (Saturday) .. 2025-01-03 (Friday): seven consecutive days, each weekday once.
        start = D(2024, 12, 28)
        flags = {}
        for offset in range(7):
            d = start + datetime.timedelta(days=offset)
            with self.subTest(d=d):
                self.assertIs(dates.is_weekend(d), d.weekday() in (5, 6))
                flags[dates.weekday_name(d)] = dates.is_weekend(d)
        self.assertEqual(
            flags,
            {"Monday": False, "Tuesday": False, "Wednesday": False, "Thursday": False,
             "Friday": False, "Saturday": True, "Sunday": True},
        )

    def test_month_and_year_ends(self):
        self.assertIs(dates.is_weekend(D(2024, 8, 31)), True)
        self.assertIs(dates.is_weekend(D(2023, 12, 31)), True)
        self.assertIs(dates.is_weekend(D(2024, 12, 31)), False)

    def test_leap_days(self):
        self.assertIs(dates.is_weekend(D(2024, 2, 29)), False)
        self.assertIs(dates.is_weekend(D(2020, 2, 29)), True)

    def test_range_ends(self):
        self.assertIs(dates.is_weekend(datetime.date.min), False)
        self.assertIs(dates.is_weekend(datetime.date.max), False)

    def test_accepts_datetime_using_its_date(self):
        self.assertIs(dates.is_weekend(datetime.datetime(2024, 3, 16, 0, 0)), True)
        self.assertIs(dates.is_weekend(datetime.datetime(2024, 3, 17, 23, 59, 59)), True)
        self.assertIs(dates.is_weekend(datetime.datetime(2024, 3, 15, 23, 59, 59)), False)
        self.assertIs(dates.is_weekend(datetime.datetime(2024, 3, 18, 0, 0)), False)
        # An aware datetime counts by its own date, not converted to another zone.
        tz = datetime.timezone(datetime.timedelta(hours=-12))
        self.assertIs(dates.is_weekend(datetime.datetime(2024, 3, 17, 23, 0, tzinfo=tz)), True)

    def test_rejects_non_dates(self):
        for value in (None, "2024-03-16", 20240316, 1.5, True, (2024, 3, 16), datetime.time(12, 0)):
            with self.subTest(value=value):
                with self.assertRaises(TypeError) as ctx:
                    dates.is_weekend(value)
                self.assertIn(type(value).__name__, str(ctx.exception))

    def test_docstring_gives_saturday_example(self):
        doc = dates.is_weekend.__doc__
        example = "is_weekend(datetime.date(2024, 3, 16)) is True"
        self.assertIn(example, doc)
        self.assertNotIn(">>>", doc)
        self.assertEqual(D(2024, 3, 16).weekday(), 5)  # the example date is a Saturday
        self.assertIs(dates.is_weekend(D(2024, 3, 16)), True)

    def test_type_hints(self):
        self.assertEqual(dates.is_weekend.__annotations__, {"d": datetime.date, "return": bool})

    def test_function_is_under_six_lines(self):
        self.assertLess(len(inspect.getsource(dates.is_weekend).splitlines()), 6)


class BusinessDaysBetweenTests(unittest.TestCase):
    # March 2024: the 11th is a Monday, the 16th and 17th are the weekend.

    def f(self, a, b):
        return dates.business_days_between(a, b)

    def test_within_one_week(self):
        self.assertEqual(self.f(D(2024, 3, 11), D(2024, 3, 15)), 4)
        self.assertEqual(self.f(D(2024, 3, 11), D(2024, 3, 12)), 1)

    def test_spanning_a_weekend(self):
        self.assertEqual(self.f(D(2024, 3, 15), D(2024, 3, 18)), 1)
        self.assertEqual(self.f(D(2024, 3, 13), D(2024, 3, 20)), 5)

    def test_equal_dates_give_zero(self):
        for day in (13, 16):
            with self.subTest(day=day):
                self.assertEqual(self.f(D(2024, 3, day), D(2024, 3, day)), 0)

    def test_start_on_a_weekend(self):
        self.assertEqual(self.f(D(2024, 3, 16), D(2024, 3, 18)), 1)
        self.assertEqual(self.f(D(2024, 3, 16), D(2024, 3, 22)), 5)

    def test_end_on_a_weekend(self):
        self.assertEqual(self.f(D(2024, 3, 15), D(2024, 3, 17)), 0)
        self.assertEqual(self.f(D(2024, 3, 14), D(2024, 3, 16)), 1)

    def test_reversed_ranges_are_negative(self):
        self.assertEqual(self.f(D(2024, 3, 18), D(2024, 3, 15)), -1)
        self.assertEqual(self.f(D(2024, 3, 15), D(2024, 3, 11)), -4)

    def test_reversed_ranges_mirror_the_forward_count(self):
        # Mirroring: a reversed range includes a and excludes b.
        self.assertEqual(self.f(D(2024, 3, 16), D(2024, 3, 15)), 0)
        self.assertEqual(self.f(D(2024, 3, 18), D(2024, 3, 16)), -1)

    def test_antisymmetric_for_every_pair(self):
        days = [D(2024, 3, day) for day in range(9, 25)]
        for a in days:
            for b in days:
                with self.subTest(a=a, b=b):
                    self.assertEqual(self.f(a, b), -self.f(b, a))

    def test_whole_leap_year(self):
        self.assertEqual(self.f(D(2024, 1, 1), D(2025, 1, 1)), 262)

    def test_datetimes_count_by_their_date(self):
        self.assertEqual(
            self.f(datetime.datetime(2024, 3, 15, 23, 0), datetime.datetime(2024, 3, 18, 0, 30)), 1
        )
        self.assertEqual(self.f(D(2024, 3, 15), datetime.datetime(2024, 3, 18, 9, 0)), 1)

    def test_rejects_non_dates_in_either_position(self):
        for value in (None, "2024-03-16", 20240316, True, (2024, 3, 16), datetime.time(12, 0)):
            for args in ((value, D(2024, 3, 15)), (D(2024, 3, 15), value)):
                with self.subTest(args=args):
                    with self.assertRaises(TypeError) as ctx:
                        self.f(*args)
                    self.assertIn("business_days_between", str(ctx.exception))
                    self.assertIn(type(value).__name__, str(ctx.exception))

    def test_uses_is_weekend(self):
        with mock.patch.object(dates, "is_weekend", return_value=False):
            self.assertEqual(self.f(D(2024, 3, 11), D(2024, 3, 17)), 6)

    def test_result_is_int(self):
        self.assertIs(type(self.f(D(2024, 3, 11), D(2024, 3, 15))), int)
        self.assertIs(type(self.f(D(2024, 3, 15), D(2024, 3, 11))), int)
        self.assertIs(type(self.f(D(2024, 3, 15), D(2024, 3, 15))), int)

    def test_type_hints(self):
        self.assertEqual(
            dates.business_days_between.__annotations__,
            {"a": datetime.date, "b": datetime.date, "return": int},
        )

    def test_docstring_has_plain_text_example(self):
        doc = dates.business_days_between.__doc__
        self.assertIn("business_days_between(datetime.date(2024, 3, 15), datetime.date(2024, 3, 18)) is 1", doc)
        self.assertNotIn(">>>", doc)
        self.assertEqual(len(doc.splitlines()), 1)


if __name__ == "__main__":
    unittest.main()
