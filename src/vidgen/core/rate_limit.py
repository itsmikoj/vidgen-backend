import time
from collections import defaultdict, deque

from fastapi import HTTPException, status

PRUNE_THRESHOLD = 10_000


class RateLimiter:
    def __init__(self, max_calls: int, window_s: int) -> None:
        self._max_calls = max_calls
        self._window_s = window_s
        self._calls: dict[str, deque[float]] = defaultdict(deque)

    def check(self, key: str) -> None:
        now = time.monotonic()
        if len(self._calls) > PRUNE_THRESHOLD:
            self._prune(now)
        calls = self._calls[key]
        while calls and now - calls[0] > self._window_s:
            calls.popleft()
        if len(calls) >= self._max_calls:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Too many attempts, try again later",
                headers={"Retry-After": str(self._window_s)},
            )
        calls.append(now)

    def _prune(self, now: float) -> None:
        for key in [k for k, calls in self._calls.items() if not calls or now - calls[-1] > self._window_s]:
            del self._calls[key]
