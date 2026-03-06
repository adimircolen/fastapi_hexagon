from dataclasses import dataclass
from uuid import UUID, uuid4

from application.ports.unit_of_work import UnitOfWork
from domain.entities.adventure import Adventure, AdventureReport, LootDistribution
from domain.entities.enums import UserRole
from domain.exceptions import InvalidOperationError, NotFoundError


@dataclass
class CreateAdventureCommand:
    master_user_id: UUID
    title: str


@dataclass
class AddParticipantCommand:
    adventure_id: UUID
    character_id: UUID


@dataclass
class LootEntryInput:
    character_id: UUID
    xp: int
    gold: int


@dataclass
class FinishAdventureCommand:
    adventure_id: UUID
    author_user_id: UUID
    report_content: str
    loot_entries: list[LootEntryInput]


class CreateAdventureUseCase:
    def __init__(self, uow: UnitOfWork):
        self._uow = uow

    def execute(self, command: CreateAdventureCommand) -> Adventure:
        with self._uow:
            user = self._uow.users.get_by_id(command.master_user_id)
            if user is None:
                raise NotFoundError("Master user not found")
            if user.role != UserRole.GM:
                raise InvalidOperationError("Only GMs can create adventures")

            adventure = Adventure(
                id=uuid4(),
                master_user_id=command.master_user_id,
                title=command.title,
            )
            self._uow.adventures.add(adventure)
            self._uow.commit()
            return adventure


class AddAdventureParticipantUseCase:
    def __init__(self, uow: UnitOfWork):
        self._uow = uow

    def execute(self, command: AddParticipantCommand) -> Adventure:
        with self._uow:
            adventure = self._uow.adventures.get_by_id(command.adventure_id)
            if adventure is None:
                raise NotFoundError("Adventure not found")

            character = self._uow.characters.get_by_id(command.character_id)
            if character is None:
                raise NotFoundError("Character not found")

            adventure.add_participant(command.character_id)
            self._uow.adventures.update(adventure)
            self._uow.commit()
            return adventure


class FinishAdventureUseCase:
    def __init__(self, uow: UnitOfWork):
        self._uow = uow

    def execute(self, command: FinishAdventureCommand) -> Adventure:
        with self._uow:
            adventure = self._uow.adventures.get_by_id(command.adventure_id)
            if adventure is None:
                raise NotFoundError("Adventure not found")

            author = self._uow.users.get_by_id(command.author_user_id)
            if author is None:
                raise NotFoundError("Author user not found")
            if author.role != UserRole.GM:
                raise InvalidOperationError("Only GMs can finish adventures")

            loot_entries = [
                LootDistribution(
                    character_id=entry.character_id,
                    xp=entry.xp,
                    gold=entry.gold,
                )
                for entry in command.loot_entries
            ]
            report = AdventureReport(
                author_user_id=command.author_user_id,
                content=command.report_content,
            )
            adventure.finish(loot_entries, report)

            for entry in loot_entries:
                character = self._uow.characters.get_by_id(entry.character_id)
                if character is None:
                    raise NotFoundError("Character not found while applying loot")
                character.award(xp=entry.xp, gold=entry.gold)
                self._uow.characters.update(character)

            self._uow.adventures.update(adventure)
            self._uow.commit()
            return adventure
