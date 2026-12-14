# Design

## Context

`dates.py` holds small, pure date helpers: `humanize_date`, `weekday_name`, `days_until` and `is_weekend`. They share a few conventions:
- `weekday_name` and `is_weekend` reject a non-date with `TypeError("<name>() needs a datetime.date, not <type>")`.
- `days_until` and `is_weekend` count a `datetime.datetime` by its own date.
- Signed differences go "from the first argument to the second", as in `days_until`.

`tests/test_dates.py` has one `unittest.TestCase` class per helper and a `D(y, m, d)` shortcut. The repo uses only the standard library and targets Python 3.8.

This item adds `business_days_between(a, b)` on top of `is_weekend`. It is the only item in its group, so no other plan touches these files.

## Goals / Non-Goals

Goals:
- Count the weekdays (Monday to Friday) in `(a, b]` with `is_weekend`.
- Return `0` when `a == b`. Return a negative count for a reversed range, with `f(a, b) == -f(b, a)` for every pair.
- Follow the module's existing type and `datetime` conventions.
- Add unit tests for every case the item lists, plus the decisions.

Non-Goals:
- Holidays, custom weekends or calendars.
- Speed for very long ranges (the full `date.min`..`date.max` range).
- Changing any existing helper, `todo.py`, the README or the release doc.

## Decisions

### Reversed ranges mirror the forward count (D1)
When `b < a`, return `-business_days_between(b, a)`. So `b` is excluded and `a` is included, and the function is antisymmetric, as `days_until` is.
- Rejected: keep `a` excluded and `b` included and only negate the count. That breaks `f(a, b) == -f(b, a)` whenever an endpoint is a weekend day. For example, from Saturday 2024-03-16 back to Friday 2024-03-15, it would count Friday and give `-1`, while the forward count from Friday to Saturday is `0`. Callers could not swap the arguments safely.
- The tests pin this down with pairs where the two rules give different answers: `f(Sat 16, Fri 15) == 0` and `f(Mon 18, Sat 16) == -1`.

### datetimes count by their date (D2)
After the type check, an argument that is a `datetime.datetime` is replaced by `value.date()`, as in `days_until`. An aware datetime uses its own date and is not converted to another time zone, as in `is_weekend`.
- Rejected: raise `TypeError` for datetimes. That would be inconsistent with the other helpers. Converting also avoids the `TypeError` Python raises on `datetime - date`, so a date and a datetime can be mixed.

### Non-dates raise TypeError naming the function (D3)
Both arguments are checked with `isinstance(value, datetime.date)` before anything else. The message is `"business_days_between() needs a datetime.date, not %s" % type(value).__name__`, like `is_weekend`. `bool`, `int`, `str`, `None`, tuples and `datetime.time` are all rejected; `datetime.datetime` passes because it is a subclass of `date`.
- Rejected: no explicit check. The errors would then come from deep inside the arithmetic and be inconsistent ("unsupported operand", "'<' not supported"), and some inputs might not fail at all.

### Walk the days and call is_weekend (D4)
For `a <= b`: `sum(1 for n in range(1, (b - a).days + 1) if not is_weekend(a + datetime.timedelta(days=n)))`, or the same thing as an explicit loop. The last day visited is `b` itself, so the loop never goes past `b` and cannot overflow at `datetime.date.max`. The result is a plain `int`.
- Rejected: closed-form week arithmetic. It is faster, but it would not use `is_weekend` as the item requires, and its edge cases are harder to check. Real ranges are days to years long, so a loop is fast enough.
- A test patches `dates.is_weekend` so that it always returns `False`, and checks that the count then equals the number of days. This proves the function really goes through `is_weekend`.

### Placement and signature
The function goes after `is_weekend` in `dates.py`, with type hints `a: datetime.date, b: datetime.date` and `-> int`, and a one-line docstring with a plain-text example (no `>>>`). The tests go in a new `BusinessDaysBetweenTests` class after `IsWeekendTests`. They reuse `D` and leave the existing classes and the `__main__` block alone.

## Risks / Trade-offs

- Linear time: a range of N days makes N `is_weekend` calls. Decades take milliseconds, but `date.min`..`date.max` (about 3.65 million days) would take seconds. That is accepted (D4), and the tests do not cover such ranges.
- Mirroring means a reversed range includes `a` and excludes `b`. Someone reading only "a excluded, b included" may be surprised. The docstring and the spec state the reversed rule explicitly.
- Because the call recurses once for a reversed range, the type check runs twice in that case. That is harmless.
- Mixing an aware and a naive datetime is fine, because both are reduced to dates before any comparison.
