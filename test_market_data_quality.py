from datetime import datetime, timezone, timedelta

from data.market_data_quality import MarketDataQualityChecker

from config.market_schedule import (
    MarketStatus,
    SchedulePeriod,
    MarketSchedule
)


checker = MarketDataQualityChecker()

now = datetime(
    2026, 11, 25, 12, 0,
    tzinfo=timezone.utc
)

last_candle = now - timedelta(minutes=15)


def create_schedule(status):

    return MarketSchedule(
        profile_id="demo_mt5_standard",
        symbol="XAUUSD",
        source="TEST",
        updated_at=now - timedelta(hours=1),
        periods=[
            SchedulePeriod(
                start=now - timedelta(hours=2),
                end=now + timedelta(hours=2),
                status=status
            )
        ]
    )


print("Market data quality integration tests")
print("--------------------------------")


# Test 1: Market open + fresh data
result = checker.evaluate(
    profile_id="demo_mt5_standard",
    symbol="XAUUSD",
    timeframe="M15",
    last_candle_timestamp=last_candle,
    schedule=create_schedule(MarketStatus.OPEN),
    now=now
)

assert result["quality_status"] == "VALID"
assert result["is_data_usable"] is True
assert result["is_new_trade_allowed"] is True

print("Test 1 passed: Open market with fresh data")


# Test 2: Market open + stale data
result = checker.evaluate(
    profile_id="demo_mt5_standard",
    symbol="XAUUSD",
    timeframe="M15",
    last_candle_timestamp=now - timedelta(minutes=60),
    schedule=create_schedule(MarketStatus.OPEN),
    now=now
)

assert result["quality_status"] == "STALE"
assert result["is_data_usable"] is False
assert result["is_new_trade_allowed"] is False

print("Test 2 passed: Open market with stale data")


# Test 3: Market closed
result = checker.evaluate(
    profile_id="demo_mt5_standard",
    symbol="XAUUSD",
    timeframe="M15",
    last_candle_timestamp=last_candle,
    schedule=create_schedule(MarketStatus.CLOSED),
    now=now
)

assert result["quality_status"] == "MARKET_CLOSED"
assert result["freshness"] is None
assert result["is_new_trade_allowed"] is False

print("Test 3 passed: Market closed")


# Test 4: Close only
result = checker.evaluate(
    profile_id="demo_mt5_standard",
    symbol="XAUUSD",
    timeframe="M15",
    last_candle_timestamp=last_candle,
    schedule=create_schedule(MarketStatus.CLOSE_ONLY),
    now=now
)

assert result["quality_status"] == "CLOSE_ONLY"
assert result["is_new_trade_allowed"] is False

print("Test 4 passed: Close only")


# Test 5: Unknown market status
unknown_schedule = MarketSchedule(
    profile_id="demo_mt5_standard",
    symbol="XAUUSD",
    source="TEST",
    updated_at=now - timedelta(hours=1),
    periods=[]
)

result = checker.evaluate(
    profile_id="demo_mt5_standard",
    symbol="XAUUSD",
    timeframe="M15",
    last_candle_timestamp=last_candle,
    schedule=unknown_schedule,
    now=now
)

assert result["quality_status"] == "UNKNOWN"
assert result["is_data_usable"] is False
assert result["is_new_trade_allowed"] is False

print("Test 5 passed: Unknown market status")


# Test 6: Account mismatch must be rejected
try:
    checker.evaluate(
        profile_id="real_exness_standard",
        symbol="XAUUSD",
        timeframe="M15",
        last_candle_timestamp=last_candle,
        schedule=create_schedule(MarketStatus.OPEN),
        now=now
    )

    raise AssertionError(
        "Account mismatch was not rejected."
    )

except ValueError:
    print("Test 6 passed: Account mismatch rejected")


print("--------------------------------")
print("ALL MARKET DATA QUALITY TESTS PASSED")