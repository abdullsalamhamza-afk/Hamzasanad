from config.instruments import (
    get_account_profile,
    get_instrument_symbol,
    get_profile_summary,
    register_instrument
)


print("Account instruments tests")
print("--------------------------------")


# Test 1: Real Exness account
real_exness = get_account_profile(
    "real_exness_standard"
)

assert real_exness.environment == "REAL"
assert real_exness.platform == "EXNESS"
assert real_exness.account_type == "STANDARD"

assert get_instrument_symbol(
    "real_exness_standard",
    "XAUUSD"
) == "XAU/USD"

assert get_instrument_symbol(
    "real_exness_standard",
    "BTCUSD"
) == "BTC"

print("Test 1 passed: Real Exness instruments")


# Test 2: Demo MT5 account
demo_mt5 = get_account_profile(
    "demo_mt5_standard"
)

assert demo_mt5.environment == "DEMO"
assert demo_mt5.platform == "MT5"

assert get_instrument_symbol(
    "demo_mt5_standard",
    "XAUUSD"
) == "XAUUSDm"

assert get_instrument_symbol(
    "demo_mt5_standard",
    "BTCUSD"
) == "BTCUSDm"

print("Test 2 passed: Demo MT5 instruments")


# Test 3: Unverified real MT5 symbols
try:
    get_instrument_symbol(
        "real_mt5_standard",
        "XAUUSD"
    )

    raise AssertionError(
        "Unverified instrument was accepted."
    )

except ValueError:
    print("Test 3 passed: Unverified symbols rejected")


# Test 4: Register verified real MT5 symbols
register_instrument(
    profile_id="real_mt5_standard",
    logical_symbol="XAUUSD",
    broker_symbol="XAUUSDm"
)

assert get_instrument_symbol(
    "real_mt5_standard",
    "XAUUSD"
) == "XAUUSDm"

print("Test 4 passed: Instrument registration")


# Test 5: Unknown account profile
try:
    get_account_profile("unknown_account")

    raise AssertionError(
        "Unknown account profile was accepted."
    )

except ValueError:
    print("Test 5 passed: Unknown account rejected")


# Test 6: Account summary
summary = get_profile_summary(
    "demo_mt5_standard"
)

assert summary["environment"] == "DEMO"
assert "XAUUSD" in summary["instruments"]
assert "BTCUSD" in summary["instruments"]

print("Test 6 passed: Account summary")


print("--------------------------------")
print("ALL INSTRUMENT TESTS PASSED")