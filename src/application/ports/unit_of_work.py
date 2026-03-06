from typing import Protocol

from application.ports.repositories.adventure_repository import AdventureRepository
from application.ports.repositories.character_repository import CharacterRepository
from application.ports.repositories.item_repository import ItemRepository
from application.ports.repositories.user_repository import UserRepository


class UnitOfWork(Protocol):
    users: UserRepository
    characters: CharacterRepository
    adventures: AdventureRepository
    items: ItemRepository

    def __enter__(self) -> "UnitOfWork": ...

    def __exit__(self, exc_type, exc, tb) -> None: ...

    def commit(self) -> None: ...

    def rollback(self) -> None: ...
