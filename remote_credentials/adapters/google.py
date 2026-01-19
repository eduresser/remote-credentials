from datetime import datetime, timezone
from typing import Any, Callable

import google.auth.credentials

from ..models import TokenResponse
from ..provider import RemoteTokenProvider


class GoogleRemoteCredentials(google.auth.credentials.Credentials):
    """
    Adapter for google-auth.
    Uses RemoteTokenProvider internally.

    Usage:
        # Option 1: request_config (dict)
        creds = GoogleRemoteCredentials(
            request_config={"method": "GET", "url": "...", "headers": {...}},
            cache_key="google",
        )

        # Option 2: fetch_func
        creds = GoogleRemoteCredentials(
            fetch_func=lambda: {"access_token": "...", "exp": 123},
            cache_key="google",
        )
    """

    def __init__(
        self,
        request_config: dict[str, Any] | None = None,
        fetch_func: Callable[[], TokenResponse | dict] | None = None,
        cache_key: str = "google",
        skew: float = 60.0,
    ):
        super().__init__()
        self._provider = RemoteTokenProvider(
            request_config=request_config,
            fetch_func=fetch_func,
            cache_key=cache_key,
            skew=skew,
        )
        self._sync_from_cache()

    def _sync_from_cache(self) -> None:
        """Synchronizes internal state with cache."""
        cached = self._provider._cache.get(self._provider.cache_key, self._provider.skew)
        if cached:
            self.token, exp = cached
            if exp:
                self.expiry = datetime.fromtimestamp(exp, tz=timezone.utc).replace(tzinfo=None)

    def refresh(self, request) -> None:
        """Implementation required by google.auth.credentials.Credentials."""
        token = self._provider.refresh()
        self.token = token
        cached = self._provider._cache.get(self._provider.cache_key, 0)
        if cached and cached[1]:
            self.expiry = datetime.fromtimestamp(cached[1], tz=timezone.utc).replace(tzinfo=None)
