from typing import Any, Callable

from azure.core.credentials import AccessToken, TokenCredential

from ..models import TokenResponse
from ..provider import RemoteTokenProvider


class AzureRemoteCredentials(TokenCredential):
    """
    Adapter for azure-core.
    Uses RemoteTokenProvider internally.

    Usage:
        # Option 1: request_config (dict)
        creds = AzureRemoteCredentials(
            request_config={"method": "GET", "url": "...", "headers": {...}},
            cache_key="azure",
        )

        # Option 2: fetch_func
        creds = AzureRemoteCredentials(
            fetch_func=lambda: {"access_token": "...", "exp": 123},
            cache_key="azure",
        )
    """

    def __init__(
        self,
        request_config: dict[str, Any] | None = None,
        fetch_func: Callable[[], TokenResponse | dict] | None = None,
        cache_key: str = "azure",
        skew: float = 60.0,
    ):
        self._provider = RemoteTokenProvider(
            request_config=request_config,
            fetch_func=fetch_func,
            cache_key=cache_key,
            skew=skew,
        )

    def get_token(self, *scopes, **kwargs) -> AccessToken:
        """Implementation required by TokenCredential."""
        token = self._provider.get_token()
        cached = self._provider._cache.get(self._provider.cache_key, 0)
        exp = cached[1] if cached else 0
        return AccessToken(token, int(exp or 0))
