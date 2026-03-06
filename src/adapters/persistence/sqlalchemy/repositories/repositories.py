from uuid import UUID

from sqlalchemy.orm import Session

from adapters.persistence.sqlalchemy.models.models import (
    AdventureModel,
    AdventureParticipantModel,
    AdventureReportModel,
    CharacterItemModel,
    CharacterModel,
    ItemModel,
    LootEntryModel,
    UserModel,
)
from domain.entities.adventure import Adventure, AdventureReport, LootDistribution
from domain.entities.character import Character
from domain.entities.enums import AdventureStatus, UserRole
from domain.entities.item import Item
from domain.entities.user import User


def _to_user_entity(model: UserModel) -> User:
    return User(
        id=UUID(model.id),
        discord_id=model.discord_id,
        username=model.username,
        role=UserRole(model.role),
    )


def _to_character_entity(model: CharacterModel) -> Character:
    return Character(
        id=UUID(model.id),
        user_id=UUID(model.user_id),
        name=model.name,
        level=model.level,
        xp=model.xp,
        gold=model.gold,
    )


def _to_item_entity(model: ItemModel) -> Item:
    return Item(id=UUID(model.id), name=model.name, price=model.price)


def _to_adventure_entity(model: AdventureModel) -> Adventure:
    loot_entries = [
        LootDistribution(
            character_id=UUID(entry.character_id),
            xp=entry.xp,
            gold=entry.gold,
        )
        for entry in model.loot_entries
    ]
    report = None
    if model.report is not None:
        report = AdventureReport(
            author_user_id=UUID(model.report.author_user_id),
            content=model.report.content,
        )

    return Adventure(
        id=UUID(model.id),
        master_user_id=UUID(model.master_user_id),
        title=model.title,
        status=AdventureStatus(model.status),
        participant_ids=[UUID(p.character_id) for p in model.participants],
        loot=loot_entries,
        report=report,
    )


class SqlAlchemyUserRepository:
    def __init__(self, session: Session):
        self._session = session

    def get_by_id(self, user_id: UUID) -> User | None:
        model = self._session.get(UserModel, str(user_id))
        return _to_user_entity(model) if model else None

    def get_by_discord_id(self, discord_id: str) -> User | None:
        model = (
            self._session.query(UserModel)
            .filter(UserModel.discord_id == discord_id)
            .one_or_none()
        )
        return _to_user_entity(model) if model else None

    def add(self, user: User) -> None:
        model = self._session.get(UserModel, str(user.id))
        if model is None:
            self._session.add(
                UserModel(
                    id=str(user.id),
                    discord_id=user.discord_id,
                    username=user.username,
                    role=user.role.value,
                )
            )
            return

        model.discord_id = user.discord_id
        model.username = user.username
        model.role = user.role.value


class SqlAlchemyCharacterRepository:
    def __init__(self, session: Session):
        self._session = session

    def get_by_id(self, character_id: UUID) -> Character | None:
        model = self._session.get(CharacterModel, str(character_id))
        return _to_character_entity(model) if model else None

    def add(self, character: Character) -> None:
        self._session.add(
            CharacterModel(
                id=str(character.id),
                user_id=str(character.user_id),
                name=character.name,
                level=character.level,
                xp=character.xp,
                gold=character.gold,
            )
        )

    def update(self, character: Character) -> None:
        model = self._session.get(CharacterModel, str(character.id))
        if model is None:
            return
        model.name = character.name
        model.level = character.level
        model.xp = character.xp
        model.gold = character.gold

    def add_item_to_character(self, character_id: UUID, item_id: UUID) -> None:
        self._session.add(
            CharacterItemModel(
                character_id=str(character_id),
                item_id=str(item_id),
            )
        )


class SqlAlchemyItemRepository:
    def __init__(self, session: Session):
        self._session = session

    def get_by_id(self, item_id: UUID) -> Item | None:
        model = self._session.get(ItemModel, str(item_id))
        return _to_item_entity(model) if model else None

    def list_by_character(self, character_id: UUID) -> list[Item]:
        query = (
            self._session.query(ItemModel)
            .join(CharacterItemModel, CharacterItemModel.item_id == ItemModel.id)
            .filter(CharacterItemModel.character_id == str(character_id))
        )
        return [_to_item_entity(model) for model in query.all()]

    def add(self, item: Item) -> None:
        self._session.add(ItemModel(id=str(item.id), name=item.name, price=item.price))


class SqlAlchemyAdventureRepository:
    def __init__(self, session: Session):
        self._session = session

    def get_by_id(self, adventure_id: UUID) -> Adventure | None:
        model = self._session.get(AdventureModel, str(adventure_id))
        return _to_adventure_entity(model) if model else None

    def add(self, adventure: Adventure) -> None:
        model = AdventureModel(
            id=str(adventure.id),
            master_user_id=str(adventure.master_user_id),
            title=adventure.title,
            status=adventure.status.value,
        )
        model.participants = [
            AdventureParticipantModel(
                adventure_id=str(adventure.id),
                character_id=str(character_id),
            )
            for character_id in adventure.participant_ids
        ]
        model.loot_entries = [
            LootEntryModel(
                adventure_id=str(adventure.id),
                character_id=str(entry.character_id),
                xp=entry.xp,
                gold=entry.gold,
            )
            for entry in adventure.loot
        ]
        if adventure.report is not None:
            model.report = AdventureReportModel(
                adventure_id=str(adventure.id),
                author_user_id=str(adventure.report.author_user_id),
                content=adventure.report.content,
            )

        self._session.add(model)

    def update(self, adventure: Adventure) -> None:
        model = self._session.get(AdventureModel, str(adventure.id))
        if model is None:
            return

        model.title = adventure.title
        model.status = adventure.status.value
        model.master_user_id = str(adventure.master_user_id)

        model.participants.clear()
        for character_id in adventure.participant_ids:
            model.participants.append(
                AdventureParticipantModel(
                    adventure_id=str(adventure.id),
                    character_id=str(character_id),
                )
            )

        model.loot_entries.clear()
        for entry in adventure.loot:
            model.loot_entries.append(
                LootEntryModel(
                    adventure_id=str(adventure.id),
                    character_id=str(entry.character_id),
                    xp=entry.xp,
                    gold=entry.gold,
                )
            )

        if adventure.report is None:
            model.report = None
        else:
            model.report = AdventureReportModel(
                adventure_id=str(adventure.id),
                author_user_id=str(adventure.report.author_user_id),
                content=adventure.report.content,
            )
