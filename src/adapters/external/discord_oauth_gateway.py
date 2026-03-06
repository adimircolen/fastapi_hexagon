from urllib.parse import urlencode

import httpx

from application.ports.gateways.discord_oauth_gateway import (
    DiscordIdentity,
    DiscordOAuthGateway,
)
from domain.exceptions import InvalidOperationError


class DiscordOAuthHttpGateway(DiscordOAuthGateway):
    AUTHORIZE_URL = "https://discord.com/api/oauth2/authorize"
    TOKEN_URL = "https://discord.com/api/oauth2/token"
    USER_ME_URL = "https://discord.com/api/users/@me"

    def __init__(self, client_id: str, client_secret: str, redirect_uri: str):
        self._client_id = client_id
        self._client_secret = client_secret
        self._redirect_uri = redirect_uri

    def get_authorization_url(self, state: str) -> str:
        query = urlencode(
            {
                "client_id": self._client_id,
                "response_type": "code",
                "redirect_uri": self._redirect_uri,
                "scope": "identify",
                "state": state,
            }
        )
        return f"{self.AUTHORIZE_URL}?{query}"

    def fetch_identity_by_code(self, code: str) -> DiscordIdentity:
        token = self._exchange_code_for_token(code)
        return self._fetch_identity(token)

    def _exchange_code_for_token(self, code: str) -> str:
        with httpx.Client(timeout=10.0) as client:
            response = client.post(
                self.TOKEN_URL,
                data={
                    "client_id": self._client_id,
                    "client_secret": self._client_secret,
                    "grant_type": "authorization_code",
                    "code": code,
                    "redirect_uri": self._redirect_uri,
                },
                headers={"Content-Type": "application/x-www-form-urlencoded"},
            )

        if response.status_code >= 400:
            raise InvalidOperationError("Could not exchange Discord authorization code")

        payload = response.json()
        access_token = payload.get("access_token")
        if not access_token:
            raise InvalidOperationError("Discord token response missing access token")
        return str(access_token)

    def _fetch_identity(self, access_token: str) -> DiscordIdentity:
        with httpx.Client(timeout=10.0) as client:
            response = client.get(
                self.USER_ME_URL,
                headers={"Authorization": f"Bearer {access_token}"},
            )

        if response.status_code >= 400:
            raise InvalidOperationError("Could not fetch Discord user profile")

        payload = response.json()
        discord_id = payload.get("id")
        username = payload.get("global_name") or payload.get("username")
        if not discord_id or not username:
            raise InvalidOperationError("Discord profile response missing required fields")

        return DiscordIdentity(discord_id=str(discord_id), username=str(username))
