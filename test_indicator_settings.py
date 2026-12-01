from config.indicator_settings import (
    IndicatorSettings,
    DEFAULT_INDICATOR_SETTINGS
)


print("\nAdaptive indicator settings test")
print("--------------------------------")

settings = DEFAULT_INDICATOR_SETTINGS

# Default indicator periods
assert settings.ema_fast == 20
assert settings.ema_medium == 50
assert settings.ema_slow == 200

assert settings.rsi_period == 14
assert settings.macd_fast == 12
assert settings.macd_slow == 26
assert settings.macd_signal == 9
assert settings.atr_period == 14

# Minimum calculation requirements
assert settings.minimum_candles == 200

# EMA stabilization
assert settings.ema_stability_candles == 691
assert settings.warmup_candles == 491
assert settings.required_candles == 691

print("Default settings passed.")
print("Minimum candles:", settings.minimum_candles)
print("EMA stability candles:", settings.ema_stability_candles)
print("Additional warm-up candles:", settings.warmup_candles)
print("Total required candles:", settings.required_candles)


# Custom EMA configuration
custom_settings = IndicatorSettings(
    ema_slow=100,
    ema_stability_tolerance=0.001
)

assert custom_settings.minimum_candles == 100
assert custom_settings.ema_stability_candles == 346
assert custom_settings.required_candles == 346

print("\nCustom settings passed.")
print("Custom required candles:", custom_settings.required_candles)


# Verify EMA initialization residual
alpha = 2 / (settings.ema_slow + 1)

remaining_influence = (
    (1 - alpha) ** settings.ema_stability_candles
)

assert remaining_influence <= settings.ema_stability_tolerance

print("\nEMA stability calculation passed.")

print("--------------------------------")
print("ALL ADAPTIVE SETTINGS TESTS PASSED")