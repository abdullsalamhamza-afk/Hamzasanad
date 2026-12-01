from dataclasses import dataclass
from datetime import datetime, timezone, timedelta
from enum import Enum


class MarketStatus(str, Enum):
    OPEN = "OPEN"
    CLOSED = "CLOSED"
    CLOSE_ONLY = "CLOSE_ONLY"
    UNKNOWN = "UNKNOWN"


@dataclass(frozen=True)
class SchedulePeriod:
    start: datetime
    end: datetime
    status: MarketStatus

    def __post_init__(self):

        if self.start.tzinfo is None:
            raise ValueError(
                "Schedule start must include timezone information."
            )

        if self.end.tzinfo is None:
            raise ValueError(
                "Schedule end must include timezone information."
            )

        if self.end <= self.start:
            raise ValueError(
                "Schedule end must be later than start."
            )

        if not isinstance(self.status, MarketStatus):
            raise ValueError(
                "Invalid market status."
            )


@dataclass
class MarketSchedule:
    profile_id: str
    symbol: str
    source: str
    updated_at: datetime
    periods: list[SchedulePeriod]

    def __post_init__(self):

        if not self.profile_id.strip():
            raise ValueError("Profile ID cannot be empty.")

        if not self.symbol.strip():
            raise ValueError("Symbol cannot be empty.")

        if not self.source.strip():
            raise ValueError("Schedule source cannot be empty.")

        if self.updated_at.tzinfo is None:
            raise ValueError(
                "Schedule update time must include timezone information."
            )

        if not isinstance(self.periods, list):
            raise TypeError(
                "Schedule periods must be a list."
            )

        # Validate all periods and reject overlaps globally.
        ordered_periods = sorted(
            self.periods,
            key=lambda period: period.start.astimezone(timezone.utc)
        )

        for index in range(1, len(ordered_periods)):

            previous_period = ordered_periods[index - 1]
            current_period = ordered_periods[index]

            previous_end = previous_period.end.astimezone(timezone.utc)
            current_start = current_period.start.astimezone(timezone.utc)

            if current_start < previous_end:
                raise ValueError(
                    "Overlapping market schedule periods detected."
                )


class MarketScheduleChecker:

    def __init__(
        self,
        max_age_hours: float = 24
    ):

        if max_age_hours <= 0:
            raise ValueError(
                "Maximum schedule age must be positive."
            )

        self.max_age = timedelta(
            hours=max_age_hours
        )

    def check(
        self,
        schedule: MarketSchedule,
        now: datetime | None = None
    ) -> dict:

        if now is None:
            now = datetime.now(timezone.utc)

        if now.tzinfo is None:
            raise ValueError(
                "Current time must include timezone information."
            )

        current_time = now.astimezone(timezone.utc)

        updated_at = schedule.updated_at.astimezone(timezone.utc)

        schedule_age = (
            current_time - updated_at
        )

        if schedule_age.total_seconds() < 0:
            raise ValueError(
                "Schedule update time cannot be in the future."
            )

        is_schedule_fresh = (
            schedule_age <= self.max_age
        )

        if not is_schedule_fresh:

            status = MarketStatus.UNKNOWN

        else:

            matching_periods = [
                period
                for period in schedule.periods
                if (
                    period.start.astimezone(timezone.utc)
                    <= current_time
                    < period.end.astimezone(timezone.utc)
                )
            ]

            if len(matching_periods) > 1:
                raise ValueError(
                    "Overlapping market schedule periods detected."
                )

            if not matching_periods:
                status = MarketStatus.UNKNOWN

            else:
                status = matching_periods[0].status

        return {
            "profile_id": schedule.profile_id,
            "symbol": schedule.symbol,
            "status": status.value,
            "source": schedule.source,
            "schedule_updated_at": updated_at.isoformat(),
            "checked_at": current_time.isoformat(),
            "schedule_age_seconds": (
                schedule_age.total_seconds()
            ),
            "max_age_seconds": (
                self.max_age.total_seconds()
            ),
            "is_schedule_fresh": is_schedule_fresh,
            "is_trading_allowed": (
                is_schedule_fresh
                and status == MarketStatus.OPEN
            ),
            "is_schedule_known": (
                is_schedule_fresh
                and status != MarketStatus.UNKNOWN
            )
        }