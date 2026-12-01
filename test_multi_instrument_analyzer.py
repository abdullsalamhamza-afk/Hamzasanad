from datetime import datetime, timedelta, timezone

import numpy as np
import pandas as pd

from analysis.multi_instrument_analyzer import MultiInstrumentAnalyzer

from config.market_schedule import (
    MarketStatus,
    MarketSchedule,
    SchedulePeriod,
)


def create_test_candles(base_price, trend):
    now = datetime.now(timezone.utc)
    last_timestamp = now - timedelta(minutes=5)

    timestamps = pd.date_range(
        end=last_timestamp,
        periods=700,
        freq="15min",
    )

    index = np.arange(700)

    close = (
        base_price
        + trend * index
        + np.sin(index / 5)
    )

    open_prices = close - 0.1

    return pd.DataFrame({
        "timestamp": timestamps,
        "open": open_prices,
        "high": close + 1.0,
        "low": close - 1.0,
        "close": close,
    })


def create_test_schedule(profile_id, symbol):
    now = datetime.now(timezone.utc)

    return MarketSchedule(
        profile_id=profile_id,
        symbol=symbol,
        source="SYNTHETIC_TEST",
        updated_at=now,
        periods=[
            SchedulePeriod(
                start=now - timedelta(hours=1),
                end=now + timedelta(hours=1),
                status=MarketStatus.OPEN,
            )
        ],
    )


def main():

    profile_id = "demo_mt5_standard"

    # Create independent candle data
    candles_by_instrument = {
        "XAUUSD": create_test_candles(2000, 0.1),
        "BTCUSD": create_test_candles(50000, 2.0),
    }

    # Create independent market schedules
    schedules_by_instrument = {
        "XAUUSD": create_test_schedule(
            profile_id,
            "XAUUSDm",
        ),

        "BTCUSD": create_test_schedule(
            profile_id,
            "BTCUSDm",
        ),
    }

    analyzer = MultiInstrumentAnalyzer()

    result = analyzer.analyze(
        profile_id=profile_id,
        candles_by_instrument=candles_by_instrument,
        schedules_by_instrument=schedules_by_instrument,
        timeframe="M15",
    )

    print("\nMULTI-INSTRUMENT ANALYSIS TEST")
    print("--------------------------------")

    print("Overall status:", result["status"])
    print(
        "Successful instruments:",
        result["successful_instruments"],
    )
    print(
        "Failed instruments:",
        result["failed_instruments"],
    )

    for symbol, instrument_result in result["results"].items():

        print(f"\nInstrument: {symbol}")
        print("Status:", instrument_result["status"])

        if instrument_result["status"] == "SUCCESS":

            analysis = instrument_result["analysis"]

            print("Broker symbol:", analysis["symbol"])
            print("Timeframe:", analysis["timeframe"])
            print("Trend:", analysis["trend"])
            print("Data quality:", analysis["data_quality"])
            print("Signal:", analysis["signal"])
            print("Data source:", analysis["data_source"])

        else:
            print("Error:", instrument_result["error"])

    # Assertions
    assert result["status"] == "SUCCESS"
    assert result["successful_instruments"] == 2
    assert result["failed_instruments"] == 0

    assert (
        result["results"]["XAUUSD"]["analysis"]["symbol"]
        == "XAUUSDM"
    )

    assert (
        result["results"]["BTCUSD"]["analysis"]["symbol"]
        == "BTCUSDM"
    )

    assert (
        result["results"]["XAUUSD"]["analysis"]["timeframe"]
        == "M15"
    )

    assert (
        result["results"]["BTCUSD"]["analysis"]["timeframe"]
        == "M15"
    )

    print("\nMULTI-INSTRUMENT ANALYSIS TEST PASSED")


if __name__ == "__main__":
    main()