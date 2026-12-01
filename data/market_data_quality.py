from datetime import datetime

from data.data_freshness import DataFreshnessChecker

from config.market_schedule import (
    MarketStatus,
    MarketSchedule,
    MarketScheduleChecker
)


class MarketDataQualityChecker:

    def __init__(self):
        self.freshness_checker = DataFreshnessChecker()
        self.schedule_checker = MarketScheduleChecker()

    def evaluate(
        self,
        profile_id: str,
        symbol: str,
        timeframe: str,
        last_candle_timestamp: datetime,
        schedule: MarketSchedule,
        now: datetime | None = None
    ) -> dict:

        normalized_symbol = symbol.strip().upper()

        if schedule.profile_id != profile_id:
            raise ValueError(
                "Schedule profile does not match requested account."
            )

        if schedule.symbol.strip().upper() != normalized_symbol:
            raise ValueError(
                "Schedule symbol does not match requested instrument."
            )

        market_result = self.schedule_checker.check(
            schedule=schedule,
            now=now
        )

        market_status = market_result["status"]

        # Market state takes priority over freshness.
        if market_status == MarketStatus.UNKNOWN.value:

            quality_status = "UNKNOWN"
            freshness_result = None

        elif market_status == MarketStatus.CLOSED.value:

            quality_status = "MARKET_CLOSED"
            freshness_result = None

        elif market_status == MarketStatus.CLOSE_ONLY.value:

            quality_status = "CLOSE_ONLY"
            freshness_result = None

        else:

            freshness_result = self.freshness_checker.check(
                last_candle_timestamp=last_candle_timestamp,
                timeframe=timeframe,
                now=now
            )

            if freshness_result["is_fresh"]:
                quality_status = "VALID"
            else:
                quality_status = "STALE"

        return {
            "profile_id": profile_id,
            "symbol": normalized_symbol,
            "timeframe": timeframe.strip().upper(),

            "quality_status": quality_status,

            "market_status": market_status,

            "freshness": freshness_result,

            "is_data_usable": (
                quality_status == "VALID"
            ),

            "is_new_trade_allowed": (
                quality_status == "VALID"
                and market_status == MarketStatus.OPEN.value
            )
        }