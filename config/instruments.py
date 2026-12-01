from dataclasses import dataclass, field


@dataclass(frozen=True)
class Instrument:
    logical_symbol: str
    display_name: str
    broker_symbol: str
    verified: bool
    source: str


@dataclass
class AccountProfile:
    profile_id: str
    environment: str
    platform: str
    account_type: str
    instruments: dict[str, Instrument] = field(default_factory=dict)


# Instruments observed in the user's screenshots.
REAL_EXNESS_INSTRUMENTS = {
    "XAUUSD": Instrument(
        logical_symbol="XAUUSD",
        display_name="Gold",
        broker_symbol="XAU/USD",
        verified=True,
        source="USER_SCREENSHOT"
    ),

    "BTCUSD": Instrument(
        logical_symbol="BTCUSD",
        display_name="Bitcoin",
        broker_symbol="BTC",
        verified=True,
        source="USER_SCREENSHOT"
    )
}


DEMO_MT5_INSTRUMENTS = {
    "XAUUSD": Instrument(
        logical_symbol="XAUUSD",
        display_name="Gold",
        broker_symbol="XAUUSDm",
        verified=True,
        source="USER_SCREENSHOT"
    ),

    "BTCUSD": Instrument(
        logical_symbol="BTCUSD",
        display_name="Bitcoin",
        broker_symbol="BTCUSDm",
        verified=True,
        source="USER_SCREENSHOT"
    )
}


ACCOUNT_PROFILES = {

    "real_exness_standard": AccountProfile(
        profile_id="real_exness_standard",
        environment="REAL",
        platform="EXNESS",
        account_type="STANDARD",
        instruments=REAL_EXNESS_INSTRUMENTS
    ),

    "demo_mt5_standard": AccountProfile(
        profile_id="demo_mt5_standard",
        environment="DEMO",
        platform="MT5",
        account_type="STANDARD",
        instruments=DEMO_MT5_INSTRUMENTS
    ),

    # Real MT5 symbols have not been verified yet.
    "real_mt5_standard": AccountProfile(
        profile_id="real_mt5_standard",
        environment="REAL",
        platform="MT5",
        account_type="STANDARD",
        instruments={}
    )
}


def get_account_profile(profile_id: str) -> AccountProfile:

    normalized_id = profile_id.strip().lower()

    if normalized_id not in ACCOUNT_PROFILES:
        raise ValueError(
            f"Unknown account profile: {profile_id}"
        )

    return ACCOUNT_PROFILES[normalized_id]


def get_instrument_symbol(
    profile_id: str,
    logical_symbol: str
) -> str:

    profile = get_account_profile(profile_id)

    normalized_symbol = logical_symbol.strip().upper()

    if normalized_symbol not in profile.instruments:
        raise ValueError(
            f"Instrument {normalized_symbol} "
            f"is not configured for {profile_id}."
        )

    instrument = profile.instruments[normalized_symbol]

    if not instrument.verified:
        raise ValueError(
            f"Instrument {normalized_symbol} "
            f"has not been verified."
        )

    return instrument.broker_symbol


def register_instrument(
    profile_id: str,
    logical_symbol: str,
    broker_symbol: str,
    source: str = "MANUAL_VERIFICATION"
) -> None:

    profile = get_account_profile(profile_id)

    normalized_symbol = logical_symbol.strip().upper()
    normalized_broker_symbol = broker_symbol.strip()

    if not normalized_symbol:
        raise ValueError(
            "Logical symbol cannot be empty."
        )

    if not normalized_broker_symbol:
        raise ValueError(
            "Broker symbol cannot be empty."
        )

    if normalized_symbol not in ("XAUUSD", "BTCUSD"):
        raise ValueError(
            f"Unsupported logical symbol: {logical_symbol}"
        )

    profile.instruments[normalized_symbol] = Instrument(
        logical_symbol=normalized_symbol,
        display_name=(
            "Gold" if normalized_symbol == "XAUUSD"
            else "Bitcoin"
        ),
        broker_symbol=normalized_broker_symbol,
        verified=True,
        source=source
    )


def get_profile_summary(profile_id: str) -> dict:

    profile = get_account_profile(profile_id)

    return {
        "profile_id": profile.profile_id,
        "environment": profile.environment,
        "platform": profile.platform,
        "account_type": profile.account_type,
        "instruments": {
            symbol: {
                "broker_symbol": instrument.broker_symbol,
                "verified": instrument.verified,
                "source": instrument.source
            }
            for symbol, instrument in profile.instruments.items()
        }
    }