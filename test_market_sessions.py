from datetime import datetime, timezone

from data.market_sessions import is_market_open


def utc(year, month, day, hour, minute):
    return datetime(
        year,
        month,
        day,
        hour,
        minute,
        tzinfo=timezone.utc
    )


def test_sunday_open_boundary():

    before_open = utc(2026, 1, 4, 22, 59)
    at_open = utc(2026, 1, 4, 23, 0)

    assert is_market_open("XAUUSD", before_open) is False
    assert is_market_open("XAUUSD", at_open) is True

    print("Test 1 passed: Sunday opening boundary")


def test_friday_close_boundary():

    before_close = utc(2026, 1, 9, 21, 59)
    at_close = utc(2026, 1, 9, 22, 0)

    assert is_market_open("XAUUSD", before_close) is True
    assert is_market_open("XAUUSD", at_close) is False

    print("Test 2 passed: Friday closing boundary")


def test_summer_time_transition():

    # March 8, 2026: New York switches to daylight saving time.
    before_open = utc(2026, 3, 8, 21, 59)
    at_open = utc(2026, 3, 8, 22, 0)

    assert is_market_open("XAUUSD", before_open) is False
    assert is_market_open("XAUUSD", at_open) is True

    print("Test 3 passed: Summer time transition")


def test_winter_time_transition():

    # November 1, 2026: New York returns to standard time.
    before_open = utc(2026, 11, 1, 22, 59)
    at_open = utc(2026, 11, 1, 23, 0)

    assert is_market_open("XAUUSD", before_open) is False
    assert is_market_open("XAUUSD", at_open) is True

    print("Test 4 passed: Winter time transition")


def test_weekday_market_hours():

    monday = utc(2026, 1, 5, 12, 0)
    tuesday = utc(2026, 1, 6, 12, 0)
    thursday = utc(2026, 1, 8, 12, 0)

    assert is_market_open("XAUUSD", monday) is True
    assert is_market_open("XAUUSD", tuesday) is True
    assert is_market_open("XAUUSD", thursday) is True

    print("Test 5 passed: Weekday market availability")


if __name__ == "__main__":

    print("Market session boundary tests")
    print("--------------------------------")

    test_sunday_open_boundary()
    test_friday_close_boundary()
    test_summer_time_transition()
    test_winter_time_transition()
    test_weekday_market_hours()

    print("--------------------------------")
    print("ALL MARKET SESSION BOUNDARY TESTS PASSED")