from pydantic import BaseModel
from uuid import UUID


class DiscordAuthorizationUrlResponse(BaseModel):
    authorization_url: str


class UserResponse(BaseModel):
    id: UUID
    discord_id: str
    username: str
    role: str
