from dataclasses import dataclass

from application.ports.gateways.discord_oauth_gateway import DiscordOAuthGateway
from application.ports.unit_of_work import UnitOfWork
from application.use_cases.register_user import RegisterUserCommand, RegisterUserUseCase
from domain.entities.enums import UserRole
from domain.entities.user import User


@dataclass
class AuthenticateWithDiscordCommand:
    code: str
    role: UserRole


class AuthenticateWithDiscordUseCase:
    def __init__(self, uow: UnitOfWork, gateway: DiscordOAuthGateway):
        self._uow = uow
        self._gateway = gateway

    def execute(self, command: AuthenticateWithDiscordCommand) -> User:
        identity = self._gateway.fetch_identity_by_code(command.code)
        register_user = RegisterUserUseCase(self._uow)
        return register_user.execute(
            RegisterUserCommand(
                discord_id=identity.discord_id,
                username=identity.username,
                role=command.role,
            )
        )
