"""Pure date maths for day-ahead events in the PROGRAM time zone (Pacific, 'GMT-08:00 / PST' in the app).

No browser, no UI. The app validates event times in the program time zone, not the machine's, and rejects an event
that spans midnight there ("Validation failed: Events cannot span a day", lessons L1). This module only computes a
start/end; when the window does not fit it raises `RerunLater` and the stage stops (never heal or shift the time).
"""
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

PACIFIC = ZoneInfo("America/Los_Angeles")


class RerunLater(RuntimeError):
    """The event window does not fit in the program's Pacific day; rerun after the stated time. Message starts
    with 'RERUN_LATER:'. Never caught and healed by a helper."""


def pacific_now() -> datetime:
    """Timezone-aware 'now' in the program (Pacific) time zone."""
    return datetime.now(PACIFIC)


def _round_up_5(moment: datetime) -> datetime:
    """Round `moment` up to the next whole 5 minutes (seconds dropped)."""
    moment = moment.replace(second=0, microsecond=0)
    extra = (-moment.minute) % 5
    return moment + timedelta(minutes=extra)


def pacific_short_lead_window(
    now: datetime | None = None,
    after: datetime | None = None,
    lead_minutes: int = 5,
    duration_minutes: int = 1,
    gap_minutes: int = 20,
) -> tuple[datetime, datetime]:
    """Return (start, end) in Pacific for a near-now event (short-lead lifecycle cases such as TC-16).

    start = Pacific now + `lead_minutes`, rounded UP to 5 minutes. When `after` is given (the end of an earlier event on
    the same program), start = max(that, after + `gap_minutes`): a program needs at least 15 minutes between events
    (standards.md), 20 leaves a margin. end = start + `duration_minutes`.

    Raises `RerunLater` when end would reach the next Pacific day (an event cannot span midnight); never shifts the time.
    """
    now = now or pacific_now()
    now = now.replace(tzinfo=PACIFIC) if now.tzinfo is None else now.astimezone(PACIFIC)
    start = _round_up_5(now + timedelta(minutes=lead_minutes))
    if after is not None:
        after = after.replace(tzinfo=PACIFIC) if after.tzinfo is None else after.astimezone(PACIFIC)
        start = max(start, _round_up_5(after + timedelta(minutes=gap_minutes)))
    end = start + timedelta(minutes=duration_minutes)
    if end.date() != start.date():
        next_midnight = datetime.combine(start.date() + timedelta(days=1), datetime.min.time(), tzinfo=PACIFIC)
        raise RerunLater(
            f"RERUN_LATER: event {start:%Y-%m-%d %H:%M} -> {end:%Y-%m-%d %H:%M} Pacific would span midnight "
            f"Pacific; rerun after {next_midnight:%Y-%m-%d %H:%M} Pacific."
        )
    return start, end


def pacific_start_plus_25h(
    now: datetime | None = None,
    after: datetime | None = None,
    lead_hours: int = 25,
    duration_minutes: int = 60,
    gap_minutes: int = 30,
) -> tuple[datetime, datetime]:
    """Return (start, end) in Pacific for a day-ahead event.

    start = Pacific now + `lead_hours` (default 25 h, so the event is more than 24 h away), rounded UP to 5 minutes.
    When `after` is given (the end of an earlier event on the same program), start = max(that, after + `gap_minutes`)
    because a program needs at least 15 minutes between events; 30 leaves a margin (gap rule, standards.md).
    end = start + `duration_minutes`.

    Raises `RerunLater` when end would reach the next Pacific day (an event cannot span midnight) and never shifts the
    time to make it fit. `now` and `after` may be naive (read as Pacific) or timezone-aware (converted to Pacific).
    """
    now = (now or pacific_now())
    now = now.replace(tzinfo=PACIFIC) if now.tzinfo is None else now.astimezone(PACIFIC)
    start = _round_up_5(now + timedelta(hours=lead_hours))
    if after is not None:
        after = after.replace(tzinfo=PACIFIC) if after.tzinfo is None else after.astimezone(PACIFIC)
        start = max(start, _round_up_5(after + timedelta(minutes=gap_minutes)))
    end = start + timedelta(minutes=duration_minutes)
    if end.date() != start.date():
        next_midnight = datetime.combine(start.date() + timedelta(days=1), datetime.min.time(), tzinfo=PACIFIC)
        rerun_after = next_midnight - timedelta(hours=lead_hours)
        raise RerunLater(
            f"RERUN_LATER: event {start:%Y-%m-%d %H:%M} -> {end:%Y-%m-%d %H:%M} Pacific would span midnight "
            f"Pacific; rerun after {rerun_after:%Y-%m-%d %H:%M} Pacific (or after midnight Pacific)."
        )
    return start, end
