from dataclasses import dataclass
from uuid import uuid4

from application.ports.unit_of_work import UnitOfWork
from domain.entities.enums import UserRole
from domain.entities.user import User


@dataclass
class RegisterUserCommand:
    discord_id: str
    username: str
    role: UserRole


class RegisterUserUseCase:
    def __init__(self, uow: UnitOfWork):
        self._uow = uow

    def execute(self, command: RegisterUserCommand) -> User:
        with self._uow:
            existing = self._uow.users.get_by_discord_id(command.discord_id)
            if existing is not None:
                existing.username = command.username
                existing.role = command.role
                self._uow.commit()
                return existing

            user = User(
                id=uuid4(),
                discord_id=command.discord_id,
                username=command.username,
                role=command.role,
            )
            self._uow.users.add(user)
            self._uow.commit()
            return user
