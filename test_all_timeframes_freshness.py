from datetime import datetime, timezone, timedelta

from data.data_freshness import DataFreshnessChecker
from config.timeframes import TIMEFRAMES


checker = DataFreshnessChecker()

now = datetime(
    2026, 11, 24, 12, 0,
    tzinfo=timezone.utc
)

print("Testing all supported timeframes")
print("--------------------------------")

for name, config in TIMEFRAMES.items():

    timeframe_minutes = config.minutes

    # Test fresh data: age = 1.5 timeframe
    fresh_age = timedelta(
        minutes=timeframe_minutes * 1.5
    )

    fresh_result = checker.check(
        last_candle_timestamp=now - fresh_age,
        timeframe=name,
        now=now
    )

    assert fresh_result["is_fresh"] is True, (
        f"{name} incorrectly classified as stale."
    )

    # Test stale data: age = 2.5 timeframes
    stale_age = timedelta(
        minutes=timeframe_minutes * 2.5
    )

    stale_result = checker.check(
        last_candle_timestamp=now - stale_age,
        timeframe=name,
        now=now
    )

    assert stale_result["is_fresh"] is False, (
        f"{name} incorrectly classified as fresh."
    )

    print(
        f"{name}: Fresh test passed | "
        f"Stale test passed | "
        f"Allowed age: {fresh_result['allowed_age_seconds'] / 60:.0f} minutes"
    )


print("--------------------------------")
print("ALL 7 TIMEFRAMES TESTS PASSED")