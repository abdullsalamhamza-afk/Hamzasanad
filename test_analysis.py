import numpy as np
import pandas as pd

from datetime import datetime, timezone, timedelta

from analysis.technical_analysis import TechnicalAnalyzer
from data.candle_validator import CandleValidator
from data.market_sessions import is_market_open

from config.market_schedule import (
    MarketStatus,
    SchedulePeriod,
    MarketSchedule
)


# Synthetic test data only — not real market prices
count = 700

now = datetime.now(timezone.utc)

close = (
    2600
    + np.arange(count) * 0.2
    + np.sin(np.arange(count) / 5)
)

open_prices = np.concatenate(([close[0]], close[:-1]))

high = np.maximum(open_prices, close) + 1
low = np.minimum(open_prices, close) - 1

timestamps = pd.date_range(
    end=now - timedelta(minutes=30),
    periods=count,
    freq="15min",
    tz="UTC"
)

candles = pd.DataFrame({
    "timestamp": timestamps,
    "open": open_prices,
    "high": high,
    "low": low,
    "close": close
})

analyzer = TechnicalAnalyzer()


# Create a test dataset with one missing candle
# The missing candle must occur during an open gold session.

gap_candles = candles.copy()

gap_index = None

for index in range(count - 1, 1, -1):

    missing_timestamp = (
        candles["timestamp"].iloc[index - 1]
        + pd.Timedelta(minutes=15)
    )

    if is_market_open(
        "XAUUSD",
        missing_timestamp.to_pydatetime()
    ):
        gap_index = index
        break

if gap_index is None:
    raise RuntimeError(
        "Could not find an open gold session for gap testing."
    )

gap_candles.loc[gap_index:, "timestamp"] += pd.Timedelta(
    minutes=15
)



# Create a valid test market schedule
schedule = MarketSchedule(
    profile_id="demo_mt5_standard",
    symbol="XAUUSD",
    source="TEST",
    updated_at=now - timedelta(hours=1),
    periods=[
        SchedulePeriod(
            start=now - timedelta(hours=2),
            end=now + timedelta(hours=2),
            status=MarketStatus.OPEN
        )
    ]
)


print("Candles columns:", candles.columns.tolist())
print("Gap candles columns:", gap_candles.columns.tolist())


# Technical analysis with market quality validation
gap_result = analyzer.analyze(
    gap_candles,
    timeframe="M15",
    symbol="XAUUSD",
    profile_id="demo_mt5_standard",
    schedule=schedule
)


print("\nGap detection integration test")
print("--------------------------------")

print("Symbol:", gap_result["symbol"])
print("Timeframe:", gap_result["timeframe"])
print("Gap count:", gap_result["gap_count"])
print("Detected gaps:", gap_result["gaps"])

assert gap_result["gap_count"] == 1
assert gap_result["gaps"][0]["actual_minutes"] == 30
assert gap_result["gaps"][0]["status"] == "DATA_GAP"
assert gap_result["gaps"][0]["estimated_missing_candles"] == 1

print("Gap detection integration test passed.")


# Market data quality tests
print("\nMarket data quality test")
print("--------------------------------")

print(
    "Market quality status:",
    gap_result["market_quality_status"]
)

print(
    "Is data usable:",
    gap_result["is_data_usable"]
)

print(
    "Conditions allow new signal:",
    gap_result["conditions_allow_new_signal"]
)

assert gap_result["market_quality_status"] == "VALID"
assert gap_result["is_data_usable"] is True

# A detected DATA_GAP must prevent new signal eligibility.
assert gap_result["conditions_allow_new_signal"] is False

print("Market data quality integration test passed.")


print("\nTechnical analysis results")
print("-----------------------------------------------")

for key, value in gap_result.items():
    print(f"{key}: {value}")


# Market closed integration test

closed_schedule = MarketSchedule(
    profile_id="demo_mt5_standard",
    symbol="XAUUSD",
    source="TEST",
    updated_at=now - timedelta(hours=1),
    periods=[
        SchedulePeriod(
            start=now - timedelta(hours=2),
            end=now + timedelta(hours=2),
            status=MarketStatus.CLOSED
        )
    ]
)

closed_result = analyzer.analyze(
    candles,
    timeframe="M15",
    symbol="XAUUSD",
    profile_id="demo_mt5_standard",
    schedule=closed_schedule
)

print("\nMarket closed integration test")
print("--------------------------------")

print(
    "Market quality status:",
    closed_result["market_quality_status"]
)

print(
    "Market status:",
    closed_result["market_quality"]["market_status"]
)

print(
    "Is data usable:",
    closed_result["is_data_usable"]
)

print(
    "Conditions allow new signal:",
    closed_result["conditions_allow_new_signal"]
)

assert closed_result["market_quality_status"] == "MARKET_CLOSED"
assert closed_result["is_data_usable"] is False
assert closed_result["conditions_allow_new_signal"] is False

# Historical analysis must remain available when market is closed.
assert closed_result["trend"] in (
    "BULLISH",
    "BEARISH",
    "SIDEWAYS_OR_MIXED"
)

assert closed_result["ema_20"] is not None
assert closed_result["ema_50"] is not None
assert closed_result["ema_200"] is not None
assert closed_result["rsi"] is not None
assert closed_result["macd"] is not None
assert closed_result["atr"] is not None

assert closed_result["signal"] == "NO_SIGNAL"
assert closed_result["data_quality"] == "NO_DETECTED_GAPS"

print("Historical indicators remain available: True")

print("Market closed integration test passed.")

# Stale market schedule integration test

stale_schedule = MarketSchedule(
    profile_id="demo_mt5_standard",
    symbol="XAUUSD",
    source="TEST",
    updated_at=now - timedelta(hours=25),
    periods=[
        SchedulePeriod(
            start=candles["timestamp"].iloc[0] - timedelta(minutes=15),
            end=now + timedelta(hours=2),
            status=MarketStatus.OPEN
        )
    ]
)

stale_result = analyzer.analyze(
    candles,
    timeframe="M15",
    symbol="XAUUSD",
    profile_id="demo_mt5_standard",
    schedule=stale_schedule
)

print("\nStale market schedule integration test")
print("--------------------------------")

print(
    "Market quality status:",
    stale_result["market_quality_status"]
)

print(
    "Market status:",
    stale_result["market_quality"]["market_status"]
)

print(
    "Is data usable:",
    stale_result["is_data_usable"]
)

print(
    "Conditions allow new signal:",
    stale_result["conditions_allow_new_signal"]
)

assert stale_result["market_quality_status"] == "UNKNOWN"
assert stale_result["market_quality"]["market_status"] == "UNKNOWN"
assert stale_result["is_data_usable"] is False
assert stale_result["conditions_allow_new_signal"] is False

print("Stale market schedule integration test passed.")

# Close-only market integration test

close_only_schedule = MarketSchedule(
    profile_id="demo_mt5_standard",
    symbol="XAUUSD",
    source="TEST",
    updated_at=now - timedelta(hours=1),
    periods=[
        SchedulePeriod(
            start=now - timedelta(hours=2),
            end=now + timedelta(hours=2),
            status=MarketStatus.CLOSE_ONLY
        )
    ]
)

close_only_result = analyzer.analyze(
    candles,
    timeframe="M15",
    symbol="XAUUSD",
    profile_id="demo_mt5_standard",
    schedule=close_only_schedule
)

print("\nClose-only market integration test")
print("--------------------------------")

print(
    "Market quality status:",
    close_only_result["market_quality_status"]
)

print(
    "Market status:",
    close_only_result["market_quality"]["market_status"]
)

print(
    "Is data usable:",
    close_only_result["is_data_usable"]
)

print(
    "Conditions allow new signal:",
    close_only_result["conditions_allow_new_signal"]
)

assert close_only_result["market_quality_status"] == "CLOSE_ONLY"
assert close_only_result["market_quality"]["market_status"] == "CLOSE_ONLY"
assert close_only_result["is_data_usable"] is False
assert close_only_result["conditions_allow_new_signal"] is False

print("Close-only market integration test passed.")


# Independent candle validation
validator = CandleValidator()

validated_candles = validator.validate(
    candles,
    timeframe="M15",
    symbol="XAUUSD"
)

print("\nCandle validation test completed successfully.")
print("Number of validated candles:", len(validated_candles))
print("Symbol:", validated_candles.attrs["symbol"])


# Indicator warm-up configuration test

from config.indicator_settings import (
    DEFAULT_INDICATOR_SETTINGS,
    TIMEFRAME_INDICATOR_SETTINGS,
    get_indicator_settings,
    IndicatorSettings
)

print("\nIndicator warm-up configuration test")
print("--------------------------------")

settings = DEFAULT_INDICATOR_SETTINGS

assert settings.minimum_candles == 200
assert settings.warmup_candles == 491
assert settings.required_candles == 691

print("Minimum calculation candles:", settings.minimum_candles)
print("Warm-up candles:", settings.warmup_candles)
print("Total required candles:", settings.required_candles)

print("Indicator warm-up configuration test passed.")


# Adaptive indicator warm-up enforcement test

print("\nAdaptive indicator warm-up enforcement test")
print("--------------------------------")

# Test 1: 690 candles must be rejected
candles_690 = candles.iloc[:690].copy()

try:
    analyzer.analyze(
        candles_690,
        timeframe="M15",
        symbol="XAUUSD",
        profile_id="demo_mt5_standard",
        schedule=schedule
    )

except ValueError as error:

    assert (
        "Insufficient candles for indicator warm-up." in str(error)
    )

    assert "Required: 691" in str(error)
    assert "received: 690" in str(error)

    print("690 candles rejected correctly.")

else:
    raise AssertionError(
        "Analyzer accepted 690 candles. Warm-up enforcement failed."
    )


# Test 2: 691 candles must be accepted
candles_691 = candles.iloc[:691].copy()

result_691 = analyzer.analyze(
    candles_691,
    timeframe="M15",
    symbol="XAUUSD",
    profile_id="demo_mt5_standard",
    schedule=schedule
)

assert result_691["symbol"] == "XAUUSD"
assert result_691["trend"] in (
    "BULLISH",
    "BEARISH",
    "SIDEWAYS_OR_MIXED"
)

print("691 candles accepted correctly.")
print("Adaptive indicator warm-up enforcement test passed.")



# Minimum candle count test

print("\nMinimum candle count test")
print("--------------------------------")

insufficient_candles = candles.iloc[:199].copy()

try:
    validator.validate(
        insufficient_candles,
        timeframe="M15",
        symbol="XAUUSD"
    )

except ValueError as error:

    assert "At least 200 candles are required." in str(error)

    print("Insufficient candles rejected correctly.")

else:
    raise AssertionError(
        "Dataset with fewer than 200 candles was accepted."
    )

print("Minimum candle count test passed.")


# Invalid candle timestamp tests

print("\nInvalid candle timestamp tests")
print("--------------------------------")


# Test 1: Missing timestamp
missing_timestamp_candles = candles.copy()

missing_timestamp_candles.loc[10, "timestamp"] = None

try:
    validator.validate(
        missing_timestamp_candles,
        timeframe="M15",
        symbol="XAUUSD"
    )

except ValueError as error:

    assert "Invalid or missing timestamps." in str(error)

    print("Missing timestamp rejected correctly.")

else:
    raise AssertionError(
        "Missing timestamp was accepted."
    )


# Test 2: Invalid timestamp format
invalid_timestamp_candles = candles.copy()

invalid_timestamp_candles["timestamp"] = (
    invalid_timestamp_candles["timestamp"].astype(object)
)

invalid_timestamp_candles.loc[10, "timestamp"] = "invalid-date"

try:
    validator.validate(
        invalid_timestamp_candles,
        timeframe="M15",
        symbol="XAUUSD"
    )

except ValueError as error:

    assert "Invalid or missing timestamps." in str(error)

    print("Invalid timestamp rejected correctly.")

else:
    raise AssertionError(
        "Invalid timestamp was accepted."
    )

print("Invalid candle timestamp tests passed.")


# Candle chronological order test

print("\nCandle chronological order test")
print("--------------------------------")

unordered_candles = candles.copy()

# Swap two timestamps to break chronological order.
unordered_candles.loc[10, "timestamp"], unordered_candles.loc[11, "timestamp"] = (
    unordered_candles.loc[11, "timestamp"],
    unordered_candles.loc[10, "timestamp"]
)

try:
    validator.validate(
        unordered_candles,
        timeframe="M15",
        symbol="XAUUSD"
    )

except ValueError as error:

    assert "Candles must be ordered from oldest to newest." in str(error)

    print("Unordered candles rejected correctly.")

else:
    raise AssertionError(
        "Unordered candles were accepted."
    )

print("Candle chronological order test passed.")


# Duplicate candle timestamp test

print("\nDuplicate candle timestamp test")
print("--------------------------------")

duplicate_candles = candles.copy()

# Make the timestamp of candle 11 identical to candle 10.
duplicate_candles.loc[11, "timestamp"] = (
    duplicate_candles.loc[10, "timestamp"]
)

try:
    validator.validate(
        duplicate_candles,
        timeframe="M15",
        symbol="XAUUSD"
    )

except ValueError as error:

    assert "Duplicate candle timestamps detected." in str(error)

    print("Duplicate candles rejected correctly.")

else:
    raise AssertionError(
        "Duplicate candle timestamps were accepted."
    )

print("Duplicate candle timestamp test passed.")


# Invalid candle data tests

print("\nInvalid candle data tests")
print("--------------------------------")


def test_invalid_candle(test_candles, expected_error):

    try:
        validator.validate(
            test_candles,
            timeframe="M15",
            symbol="XAUUSD"
        )

    except ValueError as error:

        assert expected_error in str(error)

        print("Rejected correctly:", expected_error)

    else:
        raise AssertionError(
            f"Invalid candle was accepted: {expected_error}"
        )


# Test 1: Zero closing price
zero_price_candles = candles.copy()
zero_price_candles.loc[10, "close"] = 0

test_invalid_candle(
    zero_price_candles,
    "Prices must be positive."
)


# Test 2: Non-numeric closing price
invalid_price_candles = candles.copy()

invalid_price_candles["close"] = (
    invalid_price_candles["close"].astype(object)
)

invalid_price_candles.loc[10, "close"] = "invalid"

test_invalid_candle(
    invalid_price_candles,
    "Missing or invalid price values."
)


# Test 3: High price lower than open and close
invalid_high_candles = candles.copy()

invalid_high_candles.loc[10, "high"] = (
    min(
        invalid_high_candles.loc[10, "open"],
        invalid_high_candles.loc[10, "close"]
    ) - 0.5
)

test_invalid_candle(
    invalid_high_candles,
    "Invalid candle high."
)

print("All invalid candle tests passed.")


# Independent timeframe indicator settings test

print("\nIndependent timeframe indicator settings test")
print("--------------------------------")

# All supported timeframes must have independent settings objects.
assert len(TIMEFRAME_INDICATOR_SETTINGS) == 7

settings_objects = list(
    TIMEFRAME_INDICATOR_SETTINGS.values()
)

assert len({
    id(settings)
    for settings in settings_objects
}) == 7

# Each timeframe getter must return its own configured object.
for timeframe, settings in TIMEFRAME_INDICATOR_SETTINGS.items():

    assert get_indicator_settings(timeframe) is settings

    assert settings.required_candles == 691

    print(
        f"{timeframe}: independent settings verified "
        f"(required candles: {settings.required_candles})"
    )

print("Independent timeframe indicator settings test passed.")

# Custom indicator settings override test

print("\nCustom indicator settings override test")
print("--------------------------------")

# Create custom settings with a slower EMA.
custom_settings = IndicatorSettings(
    ema_slow=250
)

custom_analyzer = TechnicalAnalyzer(
    indicator_settings=custom_settings
)

try:
    custom_analyzer.analyze(
        candles,
        timeframe="M15",
        symbol="XAUUSD",
        profile_id="demo_mt5_standard",
        schedule=schedule
    )

except ValueError as error:

    assert "Insufficient candles for indicator warm-up." in str(error)

    assert (
        f"Required: {custom_settings.required_candles}"
        in str(error)
    )

    assert "received: 700" in str(error)

    print(
        "Custom settings override verified."
    )

    print(
        "Custom required candles:",
        custom_settings.required_candles
    )

    print("700 candles rejected correctly.")

else:
    raise AssertionError(
        "Custom indicator settings were not applied."
    )

print("Custom indicator settings override test passed.")

# Automatic instrument and timeframe settings selection test

print("\nAutomatic instrument and timeframe settings selection test")
print("------------------------------------------------")

from config.indicator_settings import (
    INSTRUMENT_TIMEFRAME_INDICATOR_SETTINGS
)

original_settings = (
    INSTRUMENT_TIMEFRAME_INDICATOR_SETTINGS["XAUUSD"]["M15"]
)

try:

    INSTRUMENT_TIMEFRAME_INDICATOR_SETTINGS["XAUUSD"]["M15"] = (
        IndicatorSettings(ema_slow=250)
    )

    automatic_analyzer = TechnicalAnalyzer()

    try:

        automatic_analyzer.analyze(
            candles,
            timeframe="M15",
            symbol="XAUUSD",
            profile_id="demo_mt5_standard",
            schedule=schedule
        )

    except ValueError as error:

        assert "Insufficient candles for indicator warm-up." in str(error)
        assert "Required: 864" in str(error)
        assert "received: 700" in str(error)

        print("XAUUSD M15 automatically selected its settings.")
        print("Custom M15 required candles: 864")
        print("Automatic instrument and timeframe selection verified.")

    else:

        raise AssertionError(
            "XAUUSD M15 settings were not applied automatically."
        )

finally:

    INSTRUMENT_TIMEFRAME_INDICATOR_SETTINGS["XAUUSD"]["M15"] = (
        original_settings
    )

print("Automatic instrument and timeframe settings test passed.")


# Instrument and timeframe settings isolation test

print("\nInstrument and timeframe settings isolation test")
print("-----------------------------------------------")

gold_m15 = INSTRUMENT_TIMEFRAME_INDICATOR_SETTINGS["XAUUSD"]["M15"]
gold_h1 = INSTRUMENT_TIMEFRAME_INDICATOR_SETTINGS["XAUUSD"]["H1"]
bitcoin_m15 = INSTRUMENT_TIMEFRAME_INDICATOR_SETTINGS["BTCUSD"]["M15"]

assert gold_m15 is not gold_h1
assert gold_m15 is not bitcoin_m15

assert gold_m15.ema_slow == 200
assert gold_h1.ema_slow == 200
assert bitcoin_m15.ema_slow == 200

assert gold_m15.required_candles == 691
assert gold_h1.required_candles == 691
assert bitcoin_m15.required_candles == 691

print("Gold M15 and H1 settings are independent.")
print("Gold M15 and Bitcoin M15 settings are independent.")

print("Gold M15 required candles:", gold_m15.required_candles)
print("Gold H1 required candles:", gold_h1.required_candles)
print("Bitcoin M15 required candles:", bitcoin_m15.required_candles)

print("Instrument and timeframe settings isolation test passed.")



from config.indicator_settings import IndicatorSettings

def test_indicator_settings_validation():

    print("\nIndicator settings validation test")
    print("--------------------------------")

    invalid_cases = [
        (
            "Zero EMA period",
            {"ema_fast": 0},
            ValueError
        ),
        (
            "Negative RSI period",
            {"rsi_period": -14},
            ValueError
        ),
        (
            "Invalid EMA order",
            {"ema_fast": 50, "ema_medium": 20},
            ValueError
        ),
        (
            "Invalid MACD order",
            {"macd_fast": 30, "macd_slow": 20},
            ValueError
        ),
        (
            "Zero stability tolerance",
            {"ema_stability_tolerance": 0},
            ValueError
        ),
        (
            "Tolerance greater than one",
            {"ema_stability_tolerance": 1.5},
            ValueError
        ),
        (
            "Non-integer EMA period",
            {"ema_fast": 10.5},
            TypeError
        ),
    ]

    for name, settings, expected_error in invalid_cases:

        try:
            IndicatorSettings(**settings)

        except expected_error:
            print(f"Rejected correctly: {name}")

        else:
            raise AssertionError(
                f"Validation failed: {name}"
            )

    # Verify valid settings
    valid_settings = IndicatorSettings()

    assert valid_settings.ema_fast == 20
    assert valid_settings.ema_medium == 50
    assert valid_settings.ema_slow == 200

    print("Valid settings accepted correctly.")
    print("Indicator settings validation test passed.")


test_indicator_settings_validation()




from config.indicator_settings import get_indicator_settings


def test_timeframe_input_validation():

    print("\nTimeframe input validation test")
    print("--------------------------------")

    # Valid timeframe
    settings = get_indicator_settings("M15")

    assert settings.ema_fast == 20

    print("Valid timeframe accepted correctly.")

    # Non-string input
    try:
        get_indicator_settings(15)

    except TypeError:
        print("Non-string timeframe rejected correctly.")

    else:
        raise AssertionError(
            "Non-string timeframe was not rejected."
        )

    # Empty timeframe
    try:
        get_indicator_settings("")

    except ValueError:
        print("Empty timeframe rejected correctly.")

    else:
        raise AssertionError(
            "Empty timeframe was not rejected."
        )

    # Whitespace-only timeframe
    try:
        get_indicator_settings("   ")

    except ValueError:
        print("Whitespace timeframe rejected correctly.")

    else:
        raise AssertionError(
            "Whitespace timeframe was not rejected."
        )

    # Unsupported timeframe
    try:
        get_indicator_settings("M2")

    except ValueError:
        print("Unsupported timeframe rejected correctly.")

    else:
        raise AssertionError(
            "Unsupported timeframe was not rejected."
        )

    print("Timeframe input validation test passed.")


test_timeframe_input_validation()



from config.indicator_settings import (
    INSTRUMENT_TIMEFRAME_INDICATOR_SETTINGS,
    get_indicator_settings,
    normalize_instrument
)


def test_instrument_timeframe_settings():

    print("\nInstrument and timeframe settings test")
    print("--------------------------------")

    # Verify supported instruments
    assert set(INSTRUMENT_TIMEFRAME_INDICATOR_SETTINGS) == {
        "XAUUSD",
        "BTCUSD"
    }

    # Verify all seven timeframes exist for both instruments
    for instrument in ("XAUUSD", "BTCUSD"):

        settings_map = INSTRUMENT_TIMEFRAME_INDICATOR_SETTINGS[
            instrument
        ]

        assert len(settings_map) == 7

        for timeframe in (
            "M1", "M5", "M15", "M30",
            "H1", "H4", "D1"
        ):
            assert timeframe in settings_map

        print(
            f"{instrument}: seven timeframe settings verified."
        )

    # Verify independent settings objects
    gold_settings = (
        INSTRUMENT_TIMEFRAME_INDICATOR_SETTINGS
        ["XAUUSD"]["M15"]
    )

    bitcoin_settings = (
        INSTRUMENT_TIMEFRAME_INDICATOR_SETTINGS
        ["BTCUSD"]["M15"]
    )

    assert gold_settings is not bitcoin_settings

    print("Gold and Bitcoin settings are independent.")

    # Verify instrument aliases
    assert normalize_instrument("XAUUSDm") == "XAUUSD"
    assert normalize_instrument("BTCUSDm") == "BTCUSD"

    print("Instrument aliases verified.")

    # Verify automatic settings selection
    assert get_indicator_settings(
        "M15", "XAUUSD"
    ) is gold_settings

    assert get_indicator_settings(
        "M15", "BTCUSD"
    ) is bitcoin_settings

    assert get_indicator_settings(
        "M15", "XAUUSDm"
    ) is gold_settings

    assert get_indicator_settings(
        "M15", "BTCUSDm"
    ) is bitcoin_settings

    print("Automatic instrument and timeframe selection verified.")

    # Verify invalid instrument rejection
    try:
        get_indicator_settings("M15", "ETHUSD")

    except ValueError:
        print("Unsupported instrument rejected correctly.")

    else:
        raise AssertionError(
            "Unsupported instrument was not rejected."
        )

    print("Instrument and timeframe settings test passed.")


test_instrument_timeframe_settings()


print("-----------------------------------------------")
print("ALL TECHNICAL ANALYSIS TESTS PASSED")