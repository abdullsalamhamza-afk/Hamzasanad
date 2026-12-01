from datetime import datetime, timezone, timedelta

from config.market_schedule import (
    MarketStatus,
    SchedulePeriod,
    MarketSchedule,
    MarketScheduleChecker
)


checker = MarketScheduleChecker()

now = datetime(
    2026, 11, 25, 12, 0,
    tzinfo=timezone.utc
)

updated_at = now - timedelta(hours=1)


# Test 1: Market OPEN
schedule = MarketSchedule(
    profile_id="demo_mt5_standard",
    symbol="XAUUSD",
    source="TEST",
    updated_at=updated_at,
    periods=[
        SchedulePeriod(
            start=now - timedelta(hours=1),
            end=now + timedelta(hours=1),
            status=MarketStatus.OPEN
        )
    ]
)

result = checker.check(schedule, now)

assert result["status"] == "OPEN"
assert result["is_trading_allowed"] is True

print("Test 1 passed: Market OPEN")


# Test 2: Market CLOSED
schedule.periods = [
    SchedulePeriod(
        start=now - timedelta(hours=1),
        end=now + timedelta(hours=1),
        status=MarketStatus.CLOSED
    )
]

result = checker.check(schedule, now)

assert result["status"] == "CLOSED"
assert result["is_trading_allowed"] is False

print("Test 2 passed: Market CLOSED")


# Test 3: CLOSE_ONLY
schedule.periods = [
    SchedulePeriod(
        start=now - timedelta(hours=1),
        end=now + timedelta(hours=1),
        status=MarketStatus.CLOSE_ONLY
    )
]

result = checker.check(schedule, now)

assert result["status"] == "CLOSE_ONLY"
assert result["is_trading_allowed"] is False

print("Test 3 passed: CLOSE_ONLY")


# Test 4: Missing schedule
schedule.periods = []

result = checker.check(schedule, now)

assert result["status"] == "UNKNOWN"
assert result["is_schedule_known"] is False

print("Test 4 passed: UNKNOWN status")


# Test 5: Overlapping periods must be rejected
schedule.periods = [
    SchedulePeriod(
        start=now - timedelta(hours=2),
        end=now + timedelta(hours=2),
        status=MarketStatus.OPEN
    ),
    SchedulePeriod(
        start=now - timedelta(hours=1),
        end=now + timedelta(hours=1),
        status=MarketStatus.CLOSED
    )
]

try:
    checker.check(schedule, now)

    raise AssertionError(
        "Overlapping periods were not rejected."
    )

except ValueError:
    print("Test 5 passed: Overlapping periods rejected")


# Test 6: Naive timestamp must be rejected
try:
    SchedulePeriod(
        start=datetime(2026, 11, 25, 10, 0),
        end=now + timedelta(hours=1),
        status=MarketStatus.OPEN
    )

    raise AssertionError(
        "Naive timestamp was accepted."
    )

except ValueError:
    print("Test 6 passed: Naive timestamp rejected")


print("--------------------------------")
print("ALL MARKET SCHEDULE TESTS PASSED")