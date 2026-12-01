from collections.abc import Mapping

from analysis.technical_analysis import TechnicalAnalyzer
from config.instruments import (
    get_account_profile,
    get_instrument_symbol,
)


class MultiInstrumentAnalyzer:
    """
    Analyzes multiple instruments independently.

    Supports:
    - XAUUSD (Gold)
    - BTCUSD (Bitcoin)

    Each instrument uses its own:
    - Broker symbol
    - Candle DataFrame
    - Market schedule
    - Technical analysis result

    No trade execution is performed.
    """

    SUPPORTED_INSTRUMENTS = (
        "XAUUSD",
        "BTCUSD",
    )

    def analyze(
        self,
        profile_id: str,
        candles_by_instrument: dict,
        schedules_by_instrument: dict,
        timeframe: str = "M15",
    ) -> dict:

        # Validate account profile ID
        if not isinstance(profile_id, str):
            raise TypeError(
                "Account profile ID must be a string."
            )

        normalized_profile_id = profile_id.strip()

        if not normalized_profile_id:
            raise ValueError(
                "Account profile ID cannot be empty."
            )

        # Validate input mappings
        if not isinstance(candles_by_instrument, Mapping):
            raise TypeError(
                "Candles must be provided as a mapping."
            )

        if not isinstance(schedules_by_instrument, Mapping):
            raise TypeError(
                "Schedules must be provided as a mapping."
            )

        # Validate account profile
        profile = get_account_profile(
            normalized_profile_id
        )

        results = {}

        # Analyze each instrument independently
        for logical_symbol in self.SUPPORTED_INSTRUMENTS:

            instrument_result = {
                "logical_symbol": logical_symbol,
                "status": "ERROR",
                "analysis": None,
                "error": None,
            }

            try:

                # Resolve account-specific broker symbol
                broker_symbol = get_instrument_symbol(
                    normalized_profile_id,
                    logical_symbol
                )

                instrument_result["broker_symbol"] = (
                    broker_symbol
                )

                # Check instrument configuration
                if logical_symbol not in profile.instruments:
                    raise ValueError(
                        f"{logical_symbol} is not configured "
                        f"for account {normalized_profile_id}."
                    )

                # Retrieve candles using logical symbol
                if logical_symbol not in candles_by_instrument:
                    raise ValueError(
                        f"Missing candle data for {logical_symbol}."
                    )

                candles = candles_by_instrument[
                    logical_symbol
                ]

                # Retrieve schedule using logical symbol
                if logical_symbol not in schedules_by_instrument:
                    raise ValueError(
                        f"Missing market schedule for {logical_symbol}."
                    )

                schedule = schedules_by_instrument[
                    logical_symbol
                ]

                # Ensure schedule belongs to the correct account
                if schedule.profile_id != normalized_profile_id:
                    raise ValueError(
                        f"Market schedule profile mismatch "
                        f"for {logical_symbol}."
                    )

                # Ensure schedule uses the actual broker symbol
                if schedule.symbol.strip().upper() != broker_symbol.upper():
                    raise ValueError(
                        f"Market schedule symbol mismatch for "
                        f"{logical_symbol}. "
                        f"Expected: {broker_symbol}, "
                        f"received: {schedule.symbol}."
                    )

                # Create an independent technical analyzer
                technical_analyzer = TechnicalAnalyzer()

                # Analyze this instrument independently
                analysis = technical_analyzer.analyze(
                    candles=candles,
                    timeframe=timeframe,
                    symbol=broker_symbol,
                    profile_id=normalized_profile_id,
                    schedule=schedule,
                )

                instrument_result["analysis"] = analysis
                instrument_result["status"] = "SUCCESS"

            except Exception as exc:

                instrument_result["error"] = {
                    "type": type(exc).__name__,
                    "message": str(exc),
                }

            results[logical_symbol] = instrument_result

        # Determine overall analysis status
        successful_count = sum(
            result["status"] == "SUCCESS"
            for result in results.values()
        )

        if successful_count == len(results):
            overall_status = "SUCCESS"

        elif successful_count > 0:
            overall_status = "PARTIAL_SUCCESS"

        else:
            overall_status = "FAILED"

        return {
            "profile_id": normalized_profile_id,
            "timeframe": timeframe.strip().upper(),
            "status": overall_status,
            "successful_instruments": successful_count,
            "failed_instruments": (
                len(results) - successful_count
            ),
            "results": results,
        }