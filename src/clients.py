# Copyright 2026 Canonical Ltd.
# See LICENSE file for licensing details.

"""HTTP client for OAuth token exchange."""

from types import TracebackType

import requests
from typing_extensions import Self, Type

from constants import LOCAL_CERTIFICATES_FILE


class HTTPClient:
    """HTTP client for performing OAuth2 client credentials token exchange."""

    def __init__(
        self, token_url: str, http_proxy: str = "", https_proxy: str = "", no_proxy: str = ""
    ) -> None:
        self._token_url = token_url.rstrip("/")
        self._session = requests.Session()
        # Not the proxy and the CA bundle of the hook's environment.
        self._session.trust_env = False
        # The proxy of the workload, unless no_proxy names the endpoint's host.
        proxies = {k: v for k, v in {"http": http_proxy, "https": https_proxy}.items() if v}
        if proxies and not (
            no_proxy and requests.utils.should_bypass_proxies(self._token_url, no_proxy=no_proxy)
        ):
            self._session.proxies = proxies
        # The certificate is verified: against the charm's CA bundle, when it has built one.
        self._session.verify = (
            str(LOCAL_CERTIFICATES_FILE) if LOCAL_CERTIFICATES_FILE.exists() else True
        )

    @property
    def proxied(self) -> bool:
        """Whether the token request goes through a proxy."""
        return bool(requests.utils.select_proxy(self._token_url, self._session.proxies))

    def __enter__(self) -> Self:
        """Enter the context manager."""
        return self

    def __exit__(
        self,
        exc_type: Type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType,
    ) -> None:
        """Exit the context manager and close the session."""
        self._session.close()

    def get_access_token(self, client_id: str, client_secret: str) -> str:
        """Exchange client credentials for an access token.

        Args:
            client_id: The OAuth2 client ID.
            client_secret: The OAuth2 client secret.

        Returns:
            The access token string.

        Raises:
            ValueError: If the answer's access token is empty or not a string.
        """
        response = self._session.post(
            self._token_url,
            data={
                "grant_type": "client_credentials",
            },
            auth=(client_id, client_secret),
            # Not the library's default, which waits for ever.
            timeout=10,
        )
        response.raise_for_status()
        token_data = response.json()
        token = token_data["access_token"]
        if not isinstance(token, str) or not token:
            raise ValueError("empty or invalid access_token")
        return token
