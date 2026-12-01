import pandas as pd

from data.candle_validator import CandleValidator


validator = CandleValidator()

count = 250

timestamps = pd.date_range(
    start="2026-11-23 00:00:00",
    periods=count,
    freq="15min",
    tz="UTC"
)

candles = pd.DataFrame({
    "timestamp": timestamps,
    "open": [100.0] * count,
    "high": [102.0] * count,
    "low": [98.0] * count,
    "close": [101.0] * count
})


# Test 1: Valid candles
validated = validator.validate(candles)
assert len(validated) == 250
print("Test 1 passed: Valid candles")


# Test 2: Duplicate timestamps
duplicate = candles.copy()
duplicate.loc[10, "timestamp"] = duplicate.loc[9, "timestamp"]

try:
    validator.validate(duplicate)
    raise AssertionError("Duplicate timestamps were not rejected.")
except ValueError as error:
    assert "Duplicate" in str(error)

print("Test 2 passed: Duplicate timestamps rejected")


# Test 3: Unordered timestamps
unordered = candles.copy()
unordered.loc[10, "timestamp"] = unordered.loc[11, "timestamp"]
unordered.loc[11, "timestamp"] = candles.loc[10, "timestamp"]

try:
    validator.validate(unordered)
    raise AssertionError("Unordered timestamps were not rejected.")
except ValueError as error:
    assert "ordered" in str(error)

print("Test 3 passed: Unordered timestamps rejected")


# Test 4: Invalid prices
invalid_prices = candles.copy()
invalid_prices.loc[0, "close"] = -10

try:
    validator.validate(invalid_prices)
    raise AssertionError("Negative prices were not rejected.")
except ValueError as error:
    assert "positive" in str(error)

print("Test 4 passed: Invalid prices rejected")


# Test 5: Invalid candle high
invalid_high = candles.copy()
invalid_high.loc[0, "high"] = 99

try:
    validator.validate(invalid_high)
    raise AssertionError("Invalid candle high was not rejected.")
except ValueError as error:
    assert "high" in str(error)

print("Test 5 passed: Invalid candle high rejected")


# Test 6: Negative volume
invalid_volume = candles.copy()
invalid_volume["volume"] = 100
invalid_volume.loc[0, "volume"] = -1

try:
    validator.validate(invalid_volume)
    raise AssertionError("Negative volume was not rejected.")
except ValueError as error:
    assert "Volume" in str(error)

print("Test 6 passed: Negative volume rejected")

# Test 7: Invalid timestamp
invalid_timestamp = candles.copy()
invalid_timestamp["timestamp"] = invalid_timestamp["timestamp"].astype(object)
invalid_timestamp.loc[0, "timestamp"] = "invalid-date"

try:
    validator.validate(invalid_timestamp)
    raise AssertionError("Invalid timestamp was not rejected.")
except ValueError as error:
    assert "timestamps" in str(error).lower()

print("Test 7 passed: Invalid timestamp rejected")


# Test 8: Missing timestamp
missing_timestamp = candles.copy()
missing_timestamp.loc[0, "timestamp"] = None

try:
    validator.validate(missing_timestamp)
    raise AssertionError("Missing timestamp was not rejected.")
except ValueError as error:
    assert "timestamps" in str(error).lower()

print("Test 8 passed: Missing timestamp rejected")


# Test 9: Insufficient candles
insufficient_candles = candles.iloc[:199].copy()

try:
    validator.validate(insufficient_candles)
    raise AssertionError("Insufficient candles were not rejected.")
except ValueError as error:
    assert "200" in str(error)

print("Test 9 passed: Insufficient candles rejected")


# Test 10: Invalid volume
invalid_volume_nan = candles.copy()
invalid_volume_nan["volume"] = 100
invalid_volume_nan.loc[0, "volume"] = float("nan")

try:
    validator.validate(invalid_volume_nan)
    raise AssertionError("Invalid volume was not rejected.")
except ValueError as error:
    assert "Volume" in str(error)

print("Test 10 passed: Invalid volume rejected")


# Test 11: Invalid candle low
invalid_low = candles.copy()
invalid_low.loc[0, "low"] = 100.5

try:
    validator.validate(invalid_low)
    raise AssertionError("Invalid candle low was not rejected.")
except ValueError as error:
    assert "low" in str(error).lower()

print("Test 11 passed: Invalid candle low rejected")

# Test 12: Infinite price values
infinite_prices = candles.copy()
infinite_prices.loc[0, "close"] = float("inf")

try:
    validator.validate(infinite_prices)
    raise AssertionError("Infinite prices were not rejected.")
except ValueError as error:
    assert "finite" in str(error).lower()

print("Test 12 passed: Infinite prices rejected")

# Test 13: Infinite volume
infinite_volume = candles.copy()
infinite_volume["volume"] = 100.0
infinite_volume.loc[0, "volume"] = float("inf")

try:
    validator.validate(infinite_volume)
    raise AssertionError("Infinite volume was not rejected.")
except ValueError as error:
    assert "Volume" in str(error)

print("Test 13 passed: Infinite volume rejected")



# Test 14: Detect missing candle
gap_candles = candles.copy()

# Create a 30-minute gap instead of 15 minutes
gap_candles.loc[100:, "timestamp"] += pd.Timedelta(
    minutes=15
)

validated_gap = validator.validate(
    gap_candles,
    timeframe="M15"
)

detected_gaps = validated_gap.attrs["gaps"]

assert len(detected_gaps) == 1

assert detected_gaps[0]["expected_minutes"] == 15
assert detected_gaps[0]["actual_minutes"] == 30
assert detected_gaps[0]["status"] == "UNCLASSIFIED"

print("Test 14 passed: Missing candle detected")


# Test 15: No gaps in regular candles
regular_candles = validator.validate(
    candles,
    timeframe="M15"
)

assert len(regular_candles.attrs["gaps"]) == 0

print("Test 15 passed: Regular candles have no gaps")


# Test 16: Gold MT5 suffix symbol integration

gold_gap_candles = candles.copy()

gold_gap_candles.loc[100:, "timestamp"] += pd.Timedelta(
    minutes=15
)

validated_gold = validator.validate(
    gold_gap_candles,
    timeframe="M15",
    symbol="XAUUSDm"
)

gold_gaps = validated_gold.attrs["gaps"]

assert len(gold_gaps) == 1
assert gold_gaps[0]["status"] == "DATA_GAP"
assert gold_gaps[0]["estimated_missing_candles"] == 1
assert validated_gold.attrs["symbol"] == "XAUUSD"

print("Test 16 passed: Gold MT5 suffix integration")


# Test 17: Bitcoin MT5 suffix symbol integration

bitcoin_gap_candles = candles.copy()

bitcoin_gap_candles.loc[100:, "timestamp"] += pd.Timedelta(
    minutes=15
)

validated_bitcoin = validator.validate(
    bitcoin_gap_candles,
    timeframe="M15",
    symbol="BTCUSDm"
)

bitcoin_gaps = validated_bitcoin.attrs["gaps"]

assert len(bitcoin_gaps) == 1
assert bitcoin_gaps[0]["status"] == "DATA_GAP"
assert bitcoin_gaps[0]["estimated_missing_candles"] == 1
assert validated_bitcoin.attrs["symbol"] == "BTCUSD"

print("Test 17 passed: Bitcoin MT5 suffix integration")


# Test 18: Invalid timeframe
try:
    validator.validate(
        candles,
        timeframe="M10"
    )

    raise AssertionError("Invalid timeframe was accepted.")

except ValueError:
    print("Test 18 passed: Invalid timeframe rejected")
    

print("--------------------------------")
print("ALL CANDLE VALIDATION TESTS PASSED")