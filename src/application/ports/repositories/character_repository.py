from typing import Protocol
from uuid import UUID

from domain.entities.character import Character


class CharacterRepository(Protocol):
    def get_by_id(self, character_id: UUID) -> Character | None: ...

    def add(self, character: Character) -> None: ...

    def update(self, character: Character) -> None: ...

    def add_item_to_character(self, character_id: UUID, item_id: UUID) -> None: ...
