from dataclasses import dataclass


@dataclass(frozen=True)
class Timeframe:
    name: str
    minutes: int


TIMEFRAMES = {
    "M1": Timeframe("M1", 1),
    "M5": Timeframe("M5", 5),
    "M15": Timeframe("M15", 15),
    "M30": Timeframe("M30", 30),
    "H1": Timeframe("H1", 60),
    "H4": Timeframe("H4", 240),
    "D1": Timeframe("D1", 1440),
}


def get_timeframe(name: str) -> Timeframe:
    """
    Return timeframe configuration by name.
    """

    normalized_name = name.strip().upper()

    if normalized_name not in TIMEFRAMES:
        raise ValueError(
            f"Unsupported timeframe: {name}"
        )

    return TIMEFRAMES[normalized_name]