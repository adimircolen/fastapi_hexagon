from dataclasses import dataclass
from uuid import UUID, uuid4

from application.ports.unit_of_work import UnitOfWork
from domain.entities.character import Character
from domain.exceptions import NotFoundError


@dataclass
class CreateCharacterCommand:
    user_id: UUID
    name: str


class CreateCharacterUseCase:
    def __init__(self, uow: UnitOfWork):
        self._uow = uow

    def execute(self, command: CreateCharacterCommand) -> Character:
        with self._uow:
            user = self._uow.users.get_by_id(command.user_id)
            if user is None:
                raise NotFoundError("User not found")

            character = Character(
                id=uuid4(),
                user_id=command.user_id,
                name=command.name,
                level=1,
                xp=0,
                gold=0,
            )
            self._uow.characters.add(character)
            self._uow.commit()
            return character
