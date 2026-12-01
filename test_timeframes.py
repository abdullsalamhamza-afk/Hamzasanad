from config.timeframes import get_timeframe, TIMEFRAMES


# Test 1: Supported timeframes
for name in TIMEFRAMES:
    timeframe = get_timeframe(name)

    assert timeframe.name == name
    print(f"Test passed: {name} = {timeframe.minutes} minutes")


# Test 2: Case normalization
assert get_timeframe("m15").minutes == 15
print("Test passed: Lowercase timeframe")


# Test 3: Invalid timeframe
try:
    get_timeframe("M10")
    raise AssertionError("Unsupported timeframe was accepted.")

except ValueError:
    print("Test passed: Unsupported timeframe rejected")


print("--------------------------------")
print("ALL TIMEFRAME TESTS PASSED")