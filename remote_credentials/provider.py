from typing import Any, Callable

import requests

from .cache import TokenCache
from .models import TokenResponse

DEFAULT_TIMEOUT = 30.0


class RemoteTokenProvider:
    """
    Generic remote token provider.
    Fetches token via HTTP request or custom function and caches locally.

    Expected response format:
    {"access_token": "...", "exp": ...}  (exp optional for static tokens)

    Usage:
        # Option 1: request_config - dict passed to requests.request()
        provider = RemoteTokenProvider(
            request_config={"method": "GET", "url": "...", "headers": {...}},
            cache_key="token",
        )

        # Option 2: fetch_func - function returning dict/TokenResponse with access_token and exp
        provider = RemoteTokenProvider(
            fetch_func=lambda: {"access_token": "...", "exp": 123},
            cache_key="token",
        )
    """

    def __init__(
        self,
        request_config: dict[str, Any] | None = None,
        fetch_func: Callable[[], TokenResponse | dict] | None = None,
        cache_key: str = "token",
        skew: float = 60.0,
    ):
        if request_config is None and fetch_func is None:
            raise ValueError("Either request_config or fetch_func must be provided")
        if request_config is not None and fetch_func is not None:
            raise ValueError("Only one of request_config or fetch_func can be provided")

        self._request_config = request_config
        self.fetch_func = fetch_func
        self.cache_key = cache_key
        self.skew = skew
        self._cache = TokenCache()

    @property
    def request_config(self) -> dict[str, Any] | None:
        """Returns the request configuration."""
        return self._request_config

    def _fetch(self) -> tuple[str, float | None]:
        """Fetches token from remote source."""
        if self.fetch_func is not None:
            data = self.fetch_func()
            if isinstance(data, dict):
                token_response = TokenResponse.model_validate(data)
            else:
                token_response = data
        else:
            assert self._request_config is not None
            config = {"timeout": DEFAULT_TIMEOUT, **self._request_config}
            r = requests.request(**config)
            r.raise_for_status()
            token_response = TokenResponse.model_validate(r.json())

        return token_response.access_token, token_response.exp

    def get_token(self) -> str:
        """Returns valid token (from cache or fetching new one)."""
        cached = self._cache.get(self.cache_key, self.skew)
        if cached:
            return cached[0]

        token, exp = self._fetch()
        self._cache.set(self.cache_key, token, exp)
        return token

    def refresh(self) -> str:
        """Forces refresh of token."""
        token, exp = self._fetch()
        self._cache.set(self.cache_key, token, exp)
        return token
