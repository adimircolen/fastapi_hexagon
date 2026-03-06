from typing import Protocol
from uuid import UUID

from domain.entities.item import Item


class ItemRepository(Protocol):
    def get_by_id(self, item_id: UUID) -> Item | None: ...

    def list_by_character(self, character_id: UUID) -> list[Item]: ...

    def add(self, item: Item) -> None: ...
