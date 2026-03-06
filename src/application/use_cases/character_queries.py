from uuid import UUID

from application.ports.unit_of_work import UnitOfWork
from domain.entities.character import Character
from domain.entities.item import Item
from domain.exceptions import NotFoundError


class GetCharacterUseCase:
    def __init__(self, uow: UnitOfWork):
        self._uow = uow

    def execute(self, character_id: UUID) -> Character:
        with self._uow:
            character = self._uow.characters.get_by_id(character_id)
            if character is None:
                raise NotFoundError("Character not found")
            return character


class ListCharacterItemsUseCase:
    def __init__(self, uow: UnitOfWork):
        self._uow = uow

    def execute(self, character_id: UUID) -> list[Item]:
        with self._uow:
            character = self._uow.characters.get_by_id(character_id)
            if character is None:
                raise NotFoundError("Character not found")
            return self._uow.items.list_by_character(character_id)
