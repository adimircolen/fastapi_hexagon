import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    discord_client_id: str
    discord_client_secret: str
    discord_redirect_uri: str
    oauth_state_secret: str


def get_settings() -> Settings:
    return Settings(
        discord_client_id=os.getenv("DISCORD_CLIENT_ID", ""),
        discord_client_secret=os.getenv("DISCORD_CLIENT_SECRET", ""),
        discord_redirect_uri=os.getenv(
            "DISCORD_REDIRECT_URI",
            "http://127.0.0.1:8000/auth/discord/callback",
        ),
        oauth_state_secret=os.getenv("OAUTH_STATE_SECRET", "change-me"),
    )
