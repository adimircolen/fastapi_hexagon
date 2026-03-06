from dataclasses import dataclass
from uuid import uuid4

from application.ports.unit_of_work import UnitOfWork
from domain.entities.item import Item


@dataclass
class CreateItemCommand:
    name: str
    price: int


class CreateItemUseCase:
    def __init__(self, uow: UnitOfWork):
        self._uow = uow

    def execute(self, command: CreateItemCommand) -> Item:
        with self._uow:
            item = Item(id=uuid4(), name=command.name, price=command.price)
            self._uow.items.add(item)
            self._uow.commit()
            return item
