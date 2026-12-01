from datetime import datetime, timezone

from config.timeframes import get_timeframe


class DataFreshnessChecker:
    """
    Checks whether the latest candle data is recent enough.
    """

    def check(
        self,
        last_candle_timestamp: datetime,
        timeframe: str,
        now: datetime | None = None
    ) -> dict:

        if not isinstance(last_candle_timestamp, datetime):
            raise TypeError(
                "Last candle timestamp must be a datetime object."
            )

        if last_candle_timestamp.tzinfo is None:
            raise ValueError(
                "Last candle timestamp must include timezone information."
            )

        if now is None:
            now = datetime.now(timezone.utc)

        if now.tzinfo is None:
            raise ValueError(
                "Current time must include timezone information."
            )

        timeframe_config = get_timeframe(timeframe)

        last_timestamp = last_candle_timestamp.astimezone(timezone.utc)
        current_time = now.astimezone(timezone.utc)

        age_seconds = (
            current_time - last_timestamp
        ).total_seconds()

        if age_seconds < 0:
            raise ValueError(
                "Last candle timestamp cannot be in the future."
            )

        timeframe_seconds = timeframe_config.minutes * 60

        allowed_age_seconds = timeframe_seconds * 2

        is_fresh = age_seconds <= allowed_age_seconds

        return {
            "timeframe": timeframe_config.name,
            "last_candle_timestamp": last_timestamp.isoformat(),
            "checked_at": current_time.isoformat(),
            "age_seconds": age_seconds,
            "allowed_age_seconds": allowed_age_seconds,
            "is_fresh": is_fresh,
            "status": "FRESH" if is_fresh else "STALE"
        }