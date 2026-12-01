import pandas as pd

from ta.trend import EMAIndicator, MACD
from ta.momentum import RSIIndicator
from ta.volatility import AverageTrueRange

from data.candle_validator import CandleValidator
from data.market_data_quality import MarketDataQualityChecker

from config.market_schedule import MarketSchedule
from config.indicator_settings import get_indicator_settings


class TechnicalAnalyzer:
    """
    Technical analysis engine for XAUUSD and BTCUSD.
    Supports instrument-specific and timeframe-specific settings.
    Requires valid OHLC market candles.
    """

    def __init__(self, indicator_settings=None):
        self.custom_settings = indicator_settings

    def analyze(
        self,
        candles: pd.DataFrame,
        timeframe: str = "M15",
        symbol: str | None = None,
        profile_id: str | None = None,
        schedule=None
    ) -> dict:

        # Validate timeframe
        if not isinstance(timeframe, str):
            raise TypeError(
                "Timeframe must be a string."
            )

        normalized_timeframe = timeframe.strip().upper()

        if not normalized_timeframe:
            raise ValueError(
                "Timeframe cannot be empty."
            )

        # Validate instrument symbol
        if not isinstance(symbol, str):
            raise TypeError(
                "Instrument symbol must be a string."
            )

        normalized_symbol = symbol.strip().upper()

        if not normalized_symbol:
            raise ValueError(
                "Instrument symbol cannot be empty."
            )

        # Validate account profile ID
        if not isinstance(profile_id, str):
            raise TypeError(
                "Account profile ID must be a string."
            )

        normalized_profile_id = profile_id.strip()

        if not normalized_profile_id:
            raise ValueError(
                "Account profile ID is required."
            )

        # Validate market schedule
        if not isinstance(schedule, MarketSchedule):
            raise TypeError(
                "A valid MarketSchedule object is required."
            )

        # Select indicator settings
        # Custom settings take priority over automatic selection.
        if self.custom_settings is not None:
            settings = self.custom_settings
        else:
            settings = get_indicator_settings(
                normalized_timeframe,
                normalized_symbol
            )

        # Validate market candles
        candles = CandleValidator().validate(
            candles,
            timeframe=normalized_timeframe,
            symbol=normalized_symbol
        )

        if len(candles) < settings.required_candles:
            raise ValueError(
                f"Insufficient candles for indicator warm-up. "
                f"Required: {settings.required_candles}, "
                f"received: {len(candles)}."
            )

        last_candle_timestamp = (
            candles["timestamp"].iloc[-1].to_pydatetime()
        )

        # Evaluate market data quality
        quality_checker = MarketDataQualityChecker()

        market_quality = quality_checker.evaluate(
            profile_id=normalized_profile_id,
            symbol=normalized_symbol,
            timeframe=normalized_timeframe,
            last_candle_timestamp=last_candle_timestamp,
            schedule=schedule
        )

        detected_gaps = candles.attrs.get("gaps", [])

        # Data quality classification
        data_gap_count = sum(
            gap["status"] == "DATA_GAP"
            for gap in detected_gaps
        )

        market_closed_gap_count = sum(
            gap["status"] == "MARKET_CLOSED"
            for gap in detected_gaps
        )

        unclassified_gap_count = sum(
            gap["status"] == "UNCLASSIFIED"
            for gap in detected_gaps
        )

        estimated_missing_candles = sum(
            gap["estimated_missing_candles"]
            for gap in detected_gaps
            if gap["status"] == "DATA_GAP"
        )

        if data_gap_count > 0:
            data_quality = "DEGRADED"

        elif unclassified_gap_count > 0:
            data_quality = "UNVERIFIED"

        else:
            data_quality = "NO_DETECTED_GAPS"

        df = candles.copy()

        # Moving averages
        df["ema_fast"] = EMAIndicator(
            close=df["close"],
            window=settings.ema_fast
        ).ema_indicator()

        df["ema_medium"] = EMAIndicator(
            close=df["close"],
            window=settings.ema_medium
        ).ema_indicator()

        df["ema_slow"] = EMAIndicator(
            close=df["close"],
            window=settings.ema_slow
        ).ema_indicator()

        # Legacy aliases for backward compatibility
        df["ema_20"] = df["ema_fast"]
        df["ema_50"] = df["ema_medium"]
        df["ema_200"] = df["ema_slow"]

        # RSI
        df["rsi"] = RSIIndicator(
            close=df["close"],
            window=settings.rsi_period
        ).rsi()

        # MACD
        macd = MACD(
            close=df["close"],
            window_fast=settings.macd_fast,
            window_slow=settings.macd_slow,
            window_sign=settings.macd_signal
        )

        df["macd"] = macd.macd()
        df["macd_signal"] = macd.macd_signal()
        df["macd_histogram"] = macd.macd_diff()

        # ATR
        df["atr"] = AverageTrueRange(
            high=df["high"],
            low=df["low"],
            close=df["close"],
            window=settings.atr_period
        ).average_true_range()

        latest = df.iloc[-1]

        indicator_columns = [
            "ema_fast",
            "ema_medium",
            "ema_slow",
            "rsi",
            "macd",
            "macd_signal",
            "macd_histogram",
            "atr"
        ]

        if latest[indicator_columns].isna().any():
            raise ValueError(
                "Indicators are not ready."
            )

        # Trend classification
        if (
            latest["close"] > latest["ema_slow"]
            and latest["ema_fast"] > latest["ema_medium"]
        ):
            trend = "BULLISH"

        elif (
            latest["close"] < latest["ema_slow"]
            and latest["ema_fast"] < latest["ema_medium"]
        ):
            trend = "BEARISH"

        else:
            trend = "SIDEWAYS_OR_MIXED"

        return {
            "symbol": normalized_symbol,
            "timeframe": normalized_timeframe,

            "market_quality": market_quality,
            "market_quality_status": market_quality["quality_status"],
            "is_data_usable": market_quality["is_data_usable"],

            "conditions_allow_new_signal": (
                market_quality["is_new_trade_allowed"]
                and data_quality == "NO_DETECTED_GAPS"
            ),

            "gap_count": len(detected_gaps),
            "gaps": detected_gaps,

            "data_quality": data_quality,
            "data_gap_count": data_gap_count,
            "market_closed_gap_count": market_closed_gap_count,
            "unclassified_gap_count": unclassified_gap_count,
            "estimated_missing_candles": estimated_missing_candles,

            "trend": trend,

            "close": float(latest["close"]),

            # Dynamic EMA names
            "ema_fast": float(latest["ema_fast"]),
            "ema_medium": float(latest["ema_medium"]),
            "ema_slow": float(latest["ema_slow"]),

            # Legacy names retained for backward compatibility
            "ema_20": float(latest["ema_fast"]),
            "ema_50": float(latest["ema_medium"]),
            "ema_200": float(latest["ema_slow"]),

            # Actual EMA periods used
            "ema_periods": {
                "fast": settings.ema_fast,
                "medium": settings.ema_medium,
                "slow": settings.ema_slow
            },

            "rsi": float(latest["rsi"]),
            "macd": float(latest["macd"]),
            "macd_signal": float(latest["macd_signal"]),
            "macd_histogram": float(latest["macd_histogram"]),
            "atr": float(latest["atr"]),

            "signal": "NO_SIGNAL",
            "data_source": "NOT_CONNECTED"
        }