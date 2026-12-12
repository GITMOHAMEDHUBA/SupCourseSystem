"""One place for 'now' and 'today' so tests can move time (deadlines, 15-minute lock)."""
from datetime import date, datetime

_fixed: datetime | None = None


def set_now(value: datetime | None) -> None:
    global _fixed
    _fixed = value


def now() -> datetime:
    return _fixed or datetime.now()


def today() -> date:
    return now().date()
