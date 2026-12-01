from datetime import datetime, timezone, timedelta

from config.market_schedule import (
    MarketStatus,
    SchedulePeriod,
    MarketSchedule,
    MarketScheduleChecker
)


now = datetime(
    2026, 11, 25, 12, 0,
    tzinfo=timezone.utc
)


def create_schedule(updated_at):

    return MarketSchedule(
        profile_id="demo_mt5_standard",
        symbol="XAUUSD",
        source="TEST",
        updated_at=updated_at,
        periods=[
            SchedulePeriod(
                start=now - timedelta(hours=2),
                end=now + timedelta(hours=2),
                status=MarketStatus.OPEN
            )
        ]
    )


checker = MarketScheduleChecker(
    max_age_hours=24
)


print("Market schedule freshness tests")
print("--------------------------------")


# Test 1: Fresh schedule
schedule = create_schedule(
    now - timedelta(hours=1)
)

result = checker.check(
    schedule=schedule,
    now=now
)

assert result["is_schedule_fresh"] is True
assert result["status"] == "OPEN"
assert result["is_trading_allowed"] is True

print("Test 1 passed: Fresh schedule accepted")


# Test 2: Stale schedule
schedule = create_schedule(
    now - timedelta(hours=25)
)

result = checker.check(
    schedule=schedule,
    now=now
)

assert result["is_schedule_fresh"] is False
assert result["status"] == "UNKNOWN"
assert result["is_trading_allowed"] is False

print("Test 2 passed: Stale schedule rejected")


# Test 3: Future update timestamp
try:

    schedule = create_schedule(
        now + timedelta(minutes=5)
    )

    checker.check(
        schedule=schedule,
        now=now
    )

    raise AssertionError(
        "Future schedule timestamp was not rejected."
    )

except ValueError:

    print("Test 3 passed: Future timestamp rejected")


# Test 4: Global overlap detection
try:

    MarketSchedule(
        profile_id="demo_mt5_standard",
        symbol="XAUUSD",
        source="TEST",
        updated_at=now - timedelta(hours=1),
        periods=[
            SchedulePeriod(
                start=now - timedelta(hours=5),
                end=now - timedelta(hours=3),
                status=MarketStatus.OPEN
            ),
            SchedulePeriod(
                start=now - timedelta(hours=4),
                end=now - timedelta(hours=2),
                status=MarketStatus.CLOSED
            )
        ]
    )

    raise AssertionError(
        "Global overlapping periods were not rejected."
    )

except ValueError:

    print("Test 4 passed: Global overlap rejected")


# Test 5: Custom maximum age
custom_checker = MarketScheduleChecker(
    max_age_hours=2
)

schedule = create_schedule(
    now - timedelta(hours=3)
)

result = custom_checker.check(
    schedule=schedule,
    now=now
)

assert result["is_schedule_fresh"] is False
assert result["is_trading_allowed"] is False
assert result["max_age_seconds"] == 7200

print("Test 5 passed: Custom maximum age applied")


print("--------------------------------")
print("ALL MARKET SCHEDULE FRESHNESS TESTS PASSED")