from typing import Protocol
from uuid import UUID

from domain.entities.user import User


class UserRepository(Protocol):
    def get_by_id(self, user_id: UUID) -> User | None: ...

    def get_by_discord_id(self, discord_id: str) -> User | None: ...

    def add(self, user: User) -> None: ...
