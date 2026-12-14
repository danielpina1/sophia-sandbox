# dates-business-days Specification

## Purpose

`dates.business_days_between(a, b)` counts business days (Monday to Friday) between two dates, using the module's `is_weekend` helper. It excludes the start date and includes the end date. It returns `0` for equal dates and the exact negative of the forward count for a reversed range. It follows the conventions of the other helpers in `dates.py` for `datetime` values and for arguments that are not dates.

## Requirements

### Requirement: Weekdays after a and up to b are counted
`dates.business_days_between(a, b)` SHALL return, when `a <= b`, the number of dates `d` with `a < d <= b` for which `dates.is_weekend(d)` is `False`, as an `int`. It MUST decide whether each day is a weekend by calling `dates.is_weekend`.

#### Scenario: A range within one week
- **WHEN** `business_days_between(date(2024, 3, 11), date(2024, 3, 15))` is called (Monday to Friday)
- **THEN** it returns `4`, counting Tuesday to Friday

#### Scenario: A range spanning a weekend
- **WHEN** `business_days_between(date(2024, 3, 15), date(2024, 3, 18))` is called (Friday to Monday)
- **THEN** it returns `1`, counting only Monday

#### Scenario: Start date on a weekend
- **WHEN** `business_days_between(date(2024, 3, 16), date(2024, 3, 22))` is called (Saturday to Friday)
- **THEN** it returns `5`

#### Scenario: End date on a weekend
- **WHEN** `business_days_between(date(2024, 3, 15), date(2024, 3, 17))` is called (Friday to Sunday)
- **THEN** it returns `0`

#### Scenario: The count goes through is_weekend
- **WHEN** `dates.is_weekend` is replaced by a function that always returns `False` and `business_days_between(date(2024, 3, 11), date(2024, 3, 17))` is called
- **THEN** it returns `6`, the number of days in the range

### Requirement: Equal dates give zero
`dates.business_days_between(a, b)` SHALL return `0` when `a` and `b` are the same date, whether that date is a weekday or a weekend day.

#### Scenario: Same weekday
- **WHEN** `business_days_between(date(2024, 3, 13), date(2024, 3, 13))` is called
- **THEN** it returns `0`

#### Scenario: Same weekend day
- **WHEN** `business_days_between(date(2024, 3, 16), date(2024, 3, 16))` is called
- **THEN** it returns `0`

### Requirement: Reversed ranges give the negative of the forward count
When `b` is before `a`, `dates.business_days_between(a, b)` SHALL return `-business_days_between(b, a)`, so `b` is excluded and `a` is included, and `business_days_between(a, b) == -business_days_between(b, a)` MUST hold for every pair of dates.

#### Scenario: Reversed range spanning a weekend
- **WHEN** `business_days_between(date(2024, 3, 18), date(2024, 3, 15))` is called (Monday back to Friday)
- **THEN** it returns `-1`

#### Scenario: Reversed range starting on a weekend day
- **WHEN** `business_days_between(date(2024, 3, 16), date(2024, 3, 15))` is called (Saturday back to Friday)
- **THEN** it returns `0`, the negative of the forward count from Friday to Saturday

#### Scenario: Reversed range ending on a weekend day
- **WHEN** `business_days_between(date(2024, 3, 18), date(2024, 3, 16))` is called (Monday back to Saturday)
- **THEN** it returns `-1`

### Requirement: Datetimes count by their date
`dates.business_days_between(a, b)` SHALL accept `datetime.datetime` values for either argument and count each by its own date (`value.date()`, with no time-zone conversion), and it MUST accept a mix of `datetime.date` and `datetime.datetime` arguments without raising.

#### Scenario: Two datetimes
- **WHEN** `business_days_between(datetime(2024, 3, 15, 23, 0), datetime(2024, 3, 18, 0, 30))` is called
- **THEN** it returns `1`

#### Scenario: A date and a datetime
- **WHEN** `business_days_between(date(2024, 3, 15), datetime(2024, 3, 18, 9, 0))` is called
- **THEN** it returns `1` and raises no error

### Requirement: Non-date arguments raise TypeError
`dates.business_days_between(a, b)` SHALL raise `TypeError` when either argument is not a `datetime.date`. The message MUST name `business_days_between()` and the type of the rejected value.

#### Scenario: A string as the first argument
- **WHEN** `business_days_between("2024-03-11", date(2024, 3, 15))` is called
- **THEN** it raises `TypeError`, and the message contains `business_days_between` and `str`

#### Scenario: None as the second argument
- **WHEN** `business_days_between(date(2024, 3, 11), None)` is called
- **THEN** it raises `TypeError`, and the message contains `business_days_between` and `NoneType`
