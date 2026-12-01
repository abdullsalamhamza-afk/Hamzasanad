from dataclasses import dataclass
from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo


@dataclass(frozen=True)
class MarketSession:
    symbol: str
    timezone: str
    trading_days: tuple
    open_time: time
    close_time: time
    description: str


MARKET_SESSIONS = {
    "XAUUSD": MarketSession(
        symbol="XAUUSD",
        timezone="America/New_York",
        trading_days=(0, 1, 2, 3, 4),
        open_time=time(18, 0),
        close_time=time(17, 0),
        description="Gold trading session"
    ),

    "BTCUSD": MarketSession(
        symbol="BTCUSD",
        timezone="UTC",
        trading_days=(0, 1, 2, 3, 4, 5, 6),
        open_time=time(0, 0),
        close_time=time(23, 59, 59),
        description="Bitcoin trading session"
    )
}


def normalize_market_symbol(symbol: str) -> str:
    if not isinstance(symbol, str) or not symbol.strip():
        raise ValueError("Market symbol must be a non-empty string.")

    normalized = symbol.strip().upper().replace("/", "").replace(" ", "")

    aliases = {
        "XAUUSD": "XAUUSD",
        "XAUUSDM": "XAUUSD",
        "BTC": "BTCUSD",
        "BTCUSD": "BTCUSD",
        "BTCUSDM": "BTCUSD",
    }

    if normalized not in aliases:
        raise ValueError(f"Unsupported market symbol: {symbol}")

    return aliases[normalized]


def get_market_session(symbol: str) -> MarketSession:
    normalized_symbol = normalize_market_symbol(symbol)
    return MARKET_SESSIONS[normalized_symbol]


def is_market_open(
    symbol: str,
    timestamp: datetime
) -> bool:

    session = get_market_session(symbol)

    if timestamp.tzinfo is None:
        raise ValueError(
            "Timestamp must include timezone information."
        )

    market_timezone = ZoneInfo(session.timezone)
    local_time = timestamp.astimezone(market_timezone)

    weekday = local_time.weekday()
    current_time = local_time.time().replace(tzinfo=None)

    # Bitcoin: continuous trading assumption.
    if session.symbol == "BTCUSD":
        return True

    # Sunday: opens at 18:00 New York time.
    if weekday == 6:
        return current_time >= time(18, 0)

    # Monday through Thursday:
    # Daily break from 17:00 to 18:00.
    if weekday in (0, 1, 2, 3):
        return (
            current_time < time(17, 0)
            or current_time >= time(18, 0)
        )

    # Friday: closes at 17:00.
    if weekday == 4:
        return current_time < time(17, 0)

    # Saturday: closed.
    return False


def classify_gap(
    symbol: str,
    previous_timestamp: datetime,
    current_timestamp: datetime,
    timeframe_minutes: int
) -> dict:

    if previous_timestamp.tzinfo is None:
        raise ValueError(
            "Previous timestamp must include timezone information."
        )

    if current_timestamp.tzinfo is None:
        raise ValueError(
            "Current timestamp must include timezone information."
        )

    if current_timestamp <= previous_timestamp:
        raise ValueError(
            "Current timestamp must be later than previous timestamp."
        )

    if timeframe_minutes <= 0:
        raise ValueError(
            "Timeframe minutes must be positive."
        )

    normalized_symbol = normalize_market_symbol(symbol)

    missing_timestamps = []

    check_timestamp = (
        previous_timestamp
        + timedelta(minutes=timeframe_minutes)
    )

    while check_timestamp < current_timestamp:

        if is_market_open(normalized_symbol, check_timestamp):
            missing_timestamps.append(check_timestamp)

        check_timestamp += timedelta(
            minutes=timeframe_minutes
        )

    estimated_missing = len(missing_timestamps)

    if estimated_missing > 0:
        status = "DATA_GAP"
    else:
        status = "MARKET_CLOSED"

    return {
        "symbol": normalized_symbol,
        "status": status,
        "estimated_missing_candles": estimated_missing,
        "missing_timestamps": [
            timestamp.isoformat()
            for timestamp in missing_timestamps
        ]
    }