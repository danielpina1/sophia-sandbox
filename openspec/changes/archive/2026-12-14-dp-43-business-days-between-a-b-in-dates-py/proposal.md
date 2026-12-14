# Proposal

## Why

Release 0.1.0 (dates helpers, feature F1) needs a way to count business days between two dates, for example the number of working days until a due date. `dates.py` already has `is_weekend(d)`. Without a shared helper, each caller would write its own day loop and get the edges wrong: which end is counted, what happens when the dates are equal or reversed, and how `datetime` values are handled. `business_days_between(a, b)` puts that rule in one tested place, built on `is_weekend`.

## Decisions

- **D1** When b is before a, which end is excluded in the negative count?
  Options: Mirror: return -business_days_between(b, a), so b is excluded and a included | Keep a excluded and b included, then negate
  Choice: Mirror: return -business_days_between(b, a), so b is excluded and a included
  Why: It makes the function antisymmetric, so f(a, b) == -f(b, a), the same way days_until behaves. Callers can then swap the arguments safely.
- **D2** How should datetime.datetime arguments be handled?
  Options: Count them by their date, as is_weekend and days_until do | Reject them with TypeError
  Choice: Count them by their date, as is_weekend and days_until do
  Why: This matches the existing helpers. It also avoids the TypeError Python raises when you subtract a date from a datetime.
- **D3** What happens with a non-date argument?
  Options: Raise TypeError naming the function | No explicit check
  Choice: Raise TypeError naming the function
  Why: is_weekend and weekday_name already do this, so the module stays consistent.
- **D4** How should the count be computed?
  Options: Walk each day in (a, b] and call is_weekend | Closed-form arithmetic on whole weeks
  Choice: Walk each day in (a, b] and call is_weekend
  Why: The item requires using is_weekend, and a loop is easy to check against the tests. Speed doesn't matter for date ranges of this size.

## What Changes

- Add `business_days_between(a: datetime.date, b: datetime.date) -> int` to `dates.py`, after `is_weekend`.
- When `a <= b` it returns the number of days `d` with `a < d <= b` for which `is_weekend(d)` is `False`, so `a` is excluded and `b` is included. When `a == b` it returns `0`.
- When `b < a` it returns `-business_days_between(b, a)` (D1), so the function is antisymmetric: `b` is excluded and `a` is included.
- A `datetime.datetime` argument counts by its own date (D2). A date and a datetime can be mixed.
- An argument that is not a `datetime.date` (or `datetime.datetime`) raises `TypeError` with a message that names `business_days_between()` and the type it got (D3).
- The count walks each day of the range and calls `is_weekend` (D4); there is no closed-form week arithmetic.
- Add a `BusinessDaysBetweenTests` class to `tests/test_dates.py`.
- `humanize_date`, `weekday_name`, `days_until`, `is_weekend` and their tests do not change.

## Capabilities

### New Capabilities

- `dates-business-days`: `business_days_between(a, b)` in `dates.py` counts the weekdays in `(a, b]`, negated and mirrored for a reversed range.

### Modified Capabilities

- None.

## Impact

- Changed files: `dates.py`, `tests/test_dates.py`.
- No change to `todo.py`, `README.md`, `docs/`, the other tests or any existing spec.
- Standard library only, compatible with Python 3.8 like the rest of the repo. `python3 -m unittest discover tests`, run from the repo root, runs the new tests along with the existing ones.
