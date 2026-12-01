import pandas as pd

from data.candle_validator import CandleValidator


TIMEFRAMES = {
    "M1": 1,
    "M5": 5,
    "M15": 15,
    "M30": 30,
    "H1": 60,
    "H4": 240,
    "D1": 1440
}


def create_candles(timeframe_minutes, missing_candles):

    count = 250

    timestamps = pd.date_range(
        start="2026-11-01 00:00:00",
        periods=count,
        freq=pd.Timedelta(minutes=timeframe_minutes),
        tz="UTC"
    )

    candles = pd.DataFrame({
        "timestamp": timestamps,
        "open": [2650.0] * count,
        "high": [2652.0] * count,
        "low": [2648.0] * count,
        "close": [2651.0] * count
    })

    gap_minutes = (
        timeframe_minutes * missing_candles
    )

    candles.loc[150:, "timestamp"] += pd.Timedelta(
        minutes=gap_minutes
    )

    return candles


def run_test(timeframe, timeframe_minutes, missing_candles):

    candles = create_candles(
        timeframe_minutes,
        missing_candles
    )

    validator = CandleValidator()

    validated = validator.validate(
        candles,
        timeframe=timeframe
    )

    gaps = validated.attrs["gaps"]

    assert len(gaps) == 1, (
        f"{timeframe}: Expected 1 gap, found {len(gaps)}"
    )

    actual_missing = gaps[0]["estimated_missing_candles"]

    assert actual_missing == missing_candles, (
        f"{timeframe}: Expected {missing_candles}, "
        f"got {actual_missing}"
    )

    print(
        f"{timeframe} | "
        f"Missing candles: {actual_missing} | PASSED"
    )


if __name__ == "__main__":

    print("Multi-timeframe gap calculation tests")
    print("----------------------------------------")

    for timeframe, minutes in TIMEFRAMES.items():

        run_test(timeframe, minutes, 1)
        run_test(timeframe, minutes, 2)
        run_test(timeframe, minutes, 3)

    print("----------------------------------------")
    print("ALL MULTI-TIMEFRAME TESTS PASSED")