"""Stops password guessing and floods of emails.

The counts are kept in memory, so they start again when the backend restarts.
That is enough while the backend runs as one single process.
"""
from datetime import datetime, timedelta, timezone


class Limit:
    def __init__(self, times: int, minutes: int):
        self.times, self.period = times, timedelta(minutes=minutes)
        self.seen: dict[str, list[datetime]] = {}

    def _recent(self, key: str) -> list[datetime]:
        start = datetime.now(timezone.utc) - self.period
        return [moment for moment in self.seen.get(key, []) if moment > start]

    def reached(self, key: str) -> bool:
        return len(self._recent(key)) >= self.times

    def count(self, key: str):
        for other in list(self.seen):  # forget what is over, so that the memory never fills up
            if not self._recent(other):
                self.seen.pop(other, None)
        self.seen[key] = [*self._recent(key), datetime.now(timezone.utc)]

    def forget(self, key: str):
        self.seen.pop(key, None)
