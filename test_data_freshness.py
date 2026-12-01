from datetime import datetime, timezone, timedelta

from data.data_freshness import DataFreshnessChecker


checker = DataFreshnessChecker()

now = datetime(
    2026, 11, 24, 12, 0,
    tzinfo=timezone.utc
)


# Test 1: Fresh M15 data
result = checker.check(
    last_candle_timestamp=now - timedelta(minutes=20),
    timeframe="M15",
    now=now
)

assert result["status"] == "FRESH"
assert result["is_fresh"] is True

print("Test 1 passed: Fresh M15 data")


# Test 2: Stale M15 data
result = checker.check(
    last_candle_timestamp=now - timedelta(minutes=35),
    timeframe="M15",
    now=now
)

assert result["status"] == "STALE"
assert result["is_fresh"] is False

print("Test 2 passed: Stale M15 data")


# Test 3: Fresh H1 data
result = checker.check(
    last_candle_timestamp=now - timedelta(minutes=90),
    timeframe="H1",
    now=now
)

assert result["status"] == "FRESH"

print("Test 3 passed: Fresh H1 data")


# Test 4: Stale H1 data
result = checker.check(
    last_candle_timestamp=now - timedelta(minutes=130),
    timeframe="H1",
    now=now
)

assert result["status"] == "STALE"

print("Test 4 passed: Stale H1 data")


# Test 5: Future timestamp must be rejected
try:
    checker.check(
        last_candle_timestamp=now + timedelta(minutes=5),
        timeframe="M15",
        now=now
    )

    raise AssertionError(
        "Future timestamp was not rejected."
    )

except ValueError:
    print("Test 5 passed: Future timestamp rejected")


print("--------------------------------")
print("ALL DATA FRESHNESS TESTS PASSED")