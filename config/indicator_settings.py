from dataclasses import dataclass
from math import ceil, log, isfinite

from config.timeframes import TIMEFRAMES


@dataclass(frozen=True)
class IndicatorSettings:

    # Moving averages
    ema_fast: int = 20
    ema_medium: int = 50
    ema_slow: int = 200

    # RSI
    rsi_period: int = 14

    # MACD
    macd_fast: int = 12
    macd_slow: int = 26
    macd_signal: int = 9

    # ATR
    atr_period: int = 14

    # EMA initialization stability tolerance
    ema_stability_tolerance: float = 0.001

    def __post_init__(self):

        period_fields = {
            "ema_fast": self.ema_fast,
            "ema_medium": self.ema_medium,
            "ema_slow": self.ema_slow,
            "rsi_period": self.rsi_period,
            "macd_fast": self.macd_fast,
            "macd_slow": self.macd_slow,
            "macd_signal": self.macd_signal,
            "atr_period": self.atr_period,
        }

        for name, value in period_fields.items():

            if isinstance(value, bool) or not isinstance(value, int):
                raise TypeError(
                    f"{name} must be an integer."
                )

            if value <= 0:
                raise ValueError(
                    f"{name} must be greater than zero."
                )

        if not (
            self.ema_fast
            < self.ema_medium
            < self.ema_slow
        ):
            raise ValueError(
                "EMA periods must satisfy: "
                "ema_fast < ema_medium < ema_slow."
            )

        if self.macd_fast >= self.macd_slow:
            raise ValueError(
                "MACD fast period must be smaller "
                "than MACD slow period."
            )

        tolerance = self.ema_stability_tolerance

        if isinstance(tolerance, bool) or not isinstance(
            tolerance, (int, float)
        ):
            raise TypeError(
                "ema_stability_tolerance must be a number."
            )

        if not isfinite(tolerance) or not 0 < tolerance < 1:
            raise ValueError(
                "ema_stability_tolerance must be "
                "greater than zero and smaller than one."
            )

    @property
    def minimum_candles(self) -> int:

        return max(
            self.ema_slow,
            self.rsi_period,
            self.macd_slow + self.macd_signal,
            self.atr_period
        )

    @property
    def ema_stability_candles(self) -> int:

        alpha = 2 / (self.ema_slow + 1)

        return ceil(
            log(self.ema_stability_tolerance)
            / log(1 - alpha)
        )

    @property
    def warmup_candles(self) -> int:

        return max(
            0,
            self.ema_stability_candles
            - self.minimum_candles
        )

    @property
    def required_candles(self) -> int:

        return max(
            self.minimum_candles,
            self.ema_stability_candles
        )


# Default settings
DEFAULT_INDICATOR_SETTINGS = IndicatorSettings()


# Legacy configuration:
# Independent settings for every timeframe.
# Preserved for backward compatibility.
TIMEFRAME_INDICATOR_SETTINGS = {
    timeframe: IndicatorSettings()
    for timeframe in TIMEFRAMES
}


# Supported instrument aliases.
# These aliases identify the underlying instrument,
# regardless of the account-specific symbol suffix.
INSTRUMENT_ALIASES = {
    "XAUUSD": "XAUUSD",
    "XAU/USD": "XAUUSD",
    "XAUUSDM": "XAUUSD",
    "BTCUSD": "BTCUSD",
    "BTCUSDM": "BTCUSD",
    "BTC": "BTCUSD",
}


# Independent configuration for each instrument and timeframe.
# All values initially preserve the existing defaults.
INSTRUMENT_TIMEFRAME_INDICATOR_SETTINGS = {
    instrument: {
        timeframe: IndicatorSettings()
        for timeframe in TIMEFRAMES
    }
    for instrument in ("XAUUSD", "BTCUSD")
}


def normalize_instrument(symbol: str) -> str:

    if not isinstance(symbol, str):
        raise TypeError(
            "Instrument symbol must be a string."
        )

    normalized_symbol = symbol.strip().upper()

    if not normalized_symbol:
        raise ValueError(
            "Instrument symbol cannot be empty."
        )

    if normalized_symbol not in INSTRUMENT_ALIASES:
        raise ValueError(
            f"Unsupported instrument symbol: {symbol}"
        )

    return INSTRUMENT_ALIASES[normalized_symbol]


def get_indicator_settings(
    timeframe: str,
    symbol: str | None = None
) -> IndicatorSettings:

    if not isinstance(timeframe, str):
        raise TypeError(
            "Timeframe must be a string."
        )

    normalized_timeframe = timeframe.strip().upper()

    if not normalized_timeframe:
        raise ValueError(
            "Timeframe cannot be empty."
        )

    if normalized_timeframe not in TIMEFRAMES:
        raise ValueError(
            f"Unsupported timeframe: {timeframe}"
        )

    # Backward compatibility:
    # When no symbol is provided, use legacy timeframe settings.
    if symbol is None:
        return TIMEFRAME_INDICATOR_SETTINGS[
            normalized_timeframe
        ]

    normalized_instrument = normalize_instrument(symbol)

    return INSTRUMENT_TIMEFRAME_INDICATOR_SETTINGS[
        normalized_instrument
    ][normalized_timeframe]