from dataclasses import dataclass
from typing import Protocol


@dataclass
class DiscordIdentity:
    discord_id: str
    username: str


class DiscordOAuthGateway(Protocol):
    def get_authorization_url(self, state: str) -> str: ...

    def fetch_identity_by_code(self, code: str) -> DiscordIdentity: ...
