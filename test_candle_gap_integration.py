import pandas as pd

from data.candle_validator import CandleValidator


def create_candles(start, count=250, timeframe="15min"):
    timestamps = pd.date_range(
        start=start,
        periods=count,
        freq=timeframe,
        tz="UTC"
    )

    return pd.DataFrame({
        "timestamp": timestamps,
        "open": [2650.0] * count,
        "high": [2652.0] * count,
        "low": [2648.0] * count,
        "close": [2651.0] * count
    })


def test_gold_weekday_data_gap():

    candles = create_candles("2026-01-05 00:00")

    candles.loc[150:, "timestamp"] += pd.Timedelta(minutes=60)

    result = CandleValidator().validate(
        candles,
        timeframe="M15",
        symbol="XAUUSD"
    )

    gaps = result.attrs["gaps"]

    assert len(gaps) == 1
    assert gaps[0]["status"] == "DATA_GAP"
    assert gaps[0]["estimated_missing_candles"] == 4

    print("Test 1 passed: Gold weekday data gap")


def test_gold_weekend_gap():

    before_weekend = create_candles("2026-01-08 08:30")

    after_weekend = create_candles("2026-01-10 09:30")

    timestamps = pd.concat([
        before_weekend["timestamp"].iloc[:150],
        after_weekend["timestamp"].iloc[150:]
    ], ignore_index=True)

    candles = pd.DataFrame({
        "timestamp": timestamps,
        "open": [2650.0] * 250,
        "high": [2652.0] * 250,
        "low": [2648.0] * 250,
        "close": [2651.0] * 250
    })

    result = CandleValidator().validate(
        candles,
        timeframe="M15",
        symbol="XAUUSD"
    )

    gaps = result.attrs["gaps"]

    assert len(gaps) == 1
    assert gaps[0]["status"] == "MARKET_CLOSED"
    assert gaps[0]["estimated_missing_candles"] == 0

    print("Test 2 passed: Gold weekend closure")


def test_bitcoin_data_gap():

    candles = create_candles("2026-01-05 00:00")

    candles.loc[150:, "timestamp"] += pd.Timedelta(minutes=30)

    result = CandleValidator().validate(
        candles,
        timeframe="M15",
        symbol="BTCUSD"
    )

    gaps = result.attrs["gaps"]

    assert len(gaps) == 1
    assert gaps[0]["status"] == "DATA_GAP"
    assert gaps[0]["estimated_missing_candles"] == 2

    print("Test 3 passed: Bitcoin data gap")


if __name__ == "__main__":

    print("Candle and market session integration tests")
    print("--------------------------------------------")

    test_gold_weekday_data_gap()
    test_gold_weekend_gap()
    test_bitcoin_data_gap()

    print("--------------------------------------------")
    print("ALL INTEGRATION TESTS PASSED")