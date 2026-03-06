from dataclasses import dataclass
from uuid import UUID

from domain.entities.enums import UserRole


@dataclass
class User:
    id: UUID
    discord_id: str
    username: str
    role: UserRole
