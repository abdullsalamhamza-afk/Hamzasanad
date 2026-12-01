import pandas as pd
import numpy as np

from config.timeframes import get_timeframe
from data.market_sessions import (
    classify_gap,
    normalize_market_symbol
)

class CandleValidator:

    REQUIRED_COLUMNS = [
        "timestamp",
        "open",
        "high",
        "low",
        "close"
    ]

    def validate(
        self,
        candles: pd.DataFrame,
        timeframe: str | None = None,
        symbol: str | None = None
    ) -> pd.DataFrame:

        if not isinstance(candles, pd.DataFrame):
            raise TypeError(
                "Candles must be a pandas DataFrame."
            )

        missing = set(self.REQUIRED_COLUMNS) - set(candles.columns)

        if missing:
            raise ValueError(
                f"Missing columns: {sorted(missing)}"
            )

        if len(candles) < 200:
            raise ValueError(
                "At least 200 candles are required."
            )

        df = candles.copy()

        timeframe_config = None

        if timeframe is not None:
            timeframe_config = get_timeframe(timeframe)

        normalized_symbol = None

        if symbol is not None:
            normalized_symbol = normalize_market_symbol(symbol)

        df["timestamp"] = pd.to_datetime(
            df["timestamp"],
            format="mixed",
            errors="coerce",
            utc=True
        )

        if df["timestamp"].isna().any():
            raise ValueError(
                "Invalid or missing timestamps."
            )

        if df["timestamp"].duplicated().any():
            raise ValueError(
                "Duplicate candle timestamps detected."
            )

        if not df["timestamp"].is_monotonic_increasing:
            raise ValueError(
                "Candles must be ordered from oldest to newest."
            )

        for column in ["open", "high", "low", "close"]:

            df[column] = pd.to_numeric(
                df[column],
                errors="coerce"
            )

        prices = df[["open", "high", "low", "close"]]

        if prices.isnull().any().any():
            raise ValueError(
                "Missing or invalid price values."
            )

        if not np.isfinite(prices.to_numpy()).all():
            raise ValueError(
                "Prices must be finite numbers."
            )

        if (prices <= 0).any().any():
            raise ValueError(
                "Prices must be positive."
            )

        if (
            df["high"] <
            df[["open", "close", "low"]].max(axis=1)
        ).any():
            raise ValueError(
                "Invalid candle high."
            )

        if (
            df["low"] >
            df[["open", "close", "high"]].min(axis=1)
        ).any():
            raise ValueError(
                "Invalid candle low."
            )

        if "volume" in df.columns:

            df["volume"] = pd.to_numeric(
                df["volume"],
                errors="coerce"
            )

            if (
                df["volume"].isna().any()
                or not np.isfinite(df["volume"].to_numpy()).all()
                or (df["volume"] < 0).any()
            ):
                raise ValueError(
                    "Volume must contain finite, non-negative values."
                )

        gaps = []

        if timeframe_config is not None:

            expected_minutes = timeframe_config.minutes

            time_differences = df["timestamp"].diff()

            for index in range(1, len(df)):

                actual_minutes = (
                    time_differences.iloc[index].total_seconds()
                    / 60
                )

                if actual_minutes > expected_minutes:

                    previous_timestamp = df["timestamp"].iloc[index - 1]
                    current_timestamp = df["timestamp"].iloc[index]

                    if normalized_symbol is not None:

                        classification = classify_gap(
                            symbol=normalized_symbol,
                            previous_timestamp=previous_timestamp.to_pydatetime(),
                            current_timestamp=current_timestamp.to_pydatetime(),
                            timeframe_minutes=expected_minutes
                        )

                        estimated_missing = (
                            classification["estimated_missing_candles"]
                        )

                        status = classification["status"]

                    else:

                        estimated_missing = max(
                            int(actual_minutes // expected_minutes) - 1,
                            0
                        )

                        status = "UNCLASSIFIED"

                    gaps.append({
                        "previous_timestamp": previous_timestamp.isoformat(),
                        "current_timestamp": current_timestamp.isoformat(),
                        "expected_minutes": expected_minutes,
                        "actual_minutes": actual_minutes,
                        "estimated_missing_candles": estimated_missing,
                        "status": status
                    })

        df.attrs["timeframe"] = (
            timeframe_config.name
            if timeframe_config is not None
            else None
        )

        df.attrs["timeframe_minutes"] = (
            timeframe_config.minutes
            if timeframe_config is not None
            else None
        )

        df.attrs["symbol"] = normalized_symbol

        df.attrs["gaps"] = gaps

        return df