
from dataclasses import dataclass


@dataclass
class TradingConfig:
    # أدوات التداول التي سيركز عليها المساعد
    instruments: tuple = ("XAUUSD", "BTCUSD")

    # الأطر الزمنية
    main_timeframe: str = "M15"
    analysis_timeframes: tuple = ("H4", "H1", "M15", "M5")

    # إدارة المخاطر
    risk_per_trade: float = 2.0
    daily_loss_alert: float = 5.0

    # وضع التشغيل
    account_mode: str = "READ_ONLY"
    require_user_approval: bool = True
    automatic_execution: bool = False


def display_configuration(config):
    print("=" * 48)
    print("       AI TRADING ASSISTANT")
    print("=" * 48)

    print("\n[TRADING INSTRUMENTS]")
    for instrument in config.instruments:
        print(f"- {instrument}")

    print("\n[TIMEFRAME SETTINGS]")
    print(f"Main timeframe: {config.main_timeframe}")
    print(f"Analysis timeframes: {', '.join(config.analysis_timeframes)}")

    print("\n[RISK MANAGEMENT]")
    print(f"Risk per trade: {config.risk_per_trade}%")
    print(f"Daily loss alert: {config.daily_loss_alert}%")

    print("\n[SECURITY]")
    print(f"Account mode: {config.account_mode}")
    print(f"User approval required: {config.require_user_approval}")
    print(f"Automatic execution: {config.automatic_execution}")

    print("\nSystem initialized successfully.")
    print("No real trades will be executed.")
    print("=" * 48)


if __name__ == "__main__":
    config = TradingConfig()
    display_configuration(config)
