from dataclasses import dataclass
from uuid import UUID

from application.ports.unit_of_work import UnitOfWork
from domain.exceptions import NotFoundError


@dataclass
class PurchaseItemCommand:
    character_id: UUID
    item_id: UUID


class PurchaseItemUseCase:
    def __init__(self, uow: UnitOfWork):
        self._uow = uow

    def execute(self, command: PurchaseItemCommand) -> None:
        with self._uow:
            character = self._uow.characters.get_by_id(command.character_id)
            if character is None:
                raise NotFoundError("Character not found")

            item = self._uow.items.get_by_id(command.item_id)
            if item is None:
                raise NotFoundError("Item not found")

            character.spend_gold(item.price)
            self._uow.characters.update(character)
            self._uow.characters.add_item_to_character(
                character_id=command.character_id,
                item_id=command.item_id,
            )
            self._uow.commit()
