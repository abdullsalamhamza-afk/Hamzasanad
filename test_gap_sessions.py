from datetime import datetime, timezone

from data.market_sessions import classify_gap


def utc(year, month, day, hour, minute):
    return datetime(
        year, month, day, hour, minute,
        tzinfo=timezone.utc
    )


def test_gold_weekend_gap():

    result = classify_gap(
        "XAUUSD",
        utc(2026, 1, 9, 21, 45),
        utc(2026, 1, 11, 23, 0),
        15
    )

    assert result["status"] == "MARKET_CLOSED"
    assert result["estimated_missing_candles"] == 0

    print("Test 1 passed: Gold weekend gap")


def test_gold_data_gap():

    result = classify_gap(
        "XAUUSD",
        utc(2026, 1, 5, 10, 0),
        utc(2026, 1, 5, 11, 0),
        15
    )

    assert result["status"] == "DATA_GAP"
    assert result["estimated_missing_candles"] == 3

    print("Test 2 passed: Gold missing candles")


def test_bitcoin_data_gap():

    result = classify_gap(
        "BTCUSD",
        utc(2026, 1, 5, 10, 0),
        utc(2026, 1, 5, 10, 30),
        15
    )

    assert result["status"] == "DATA_GAP"
    assert result["estimated_missing_candles"] == 1

    print("Test 3 passed: Bitcoin missing candles")

def test_gold_suffix_symbol():

    result = classify_gap(
        "XAUUSDm",
        utc(2026, 1, 5, 10, 0),
        utc(2026, 1, 5, 11, 0),
        15
    )

    assert result["status"] == "DATA_GAP"
    assert result["estimated_missing_candles"] == 3
    assert result["symbol"] == "XAUUSD"

    print("Test 4 passed: Gold MT5 suffix symbol")


def test_bitcoin_suffix_symbol():

    result = classify_gap(
        "BTCUSDm",
        utc(2026, 1, 5, 10, 0),
        utc(2026, 1, 5, 10, 30),
        15
    )

    assert result["status"] == "DATA_GAP"
    assert result["estimated_missing_candles"] == 1
    assert result["symbol"] == "BTCUSD"

    print("Test 5 passed: Bitcoin MT5 suffix symbol")
    
    
if __name__ == "__main__":

    print("Market gap classification tests")
    print("--------------------------------")

    test_gold_weekend_gap()
    test_gold_data_gap()
    test_bitcoin_data_gap()
    
    # New suffix symbol tests
    test_gold_suffix_symbol()
    test_bitcoin_suffix_symbol()

    print("--------------------------------")
    print("ALL GAP CLASSIFICATION TESTS PASSED")