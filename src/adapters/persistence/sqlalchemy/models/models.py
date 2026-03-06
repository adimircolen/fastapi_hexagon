from sqlalchemy import ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from adapters.persistence.sqlalchemy.base import Base


class UserModel(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    discord_id: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    username: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(32), index=True)


class CharacterModel(Base):
    __tablename__ = "characters"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    name: Mapped[str] = mapped_column(String(255))
    level: Mapped[int] = mapped_column(Integer, default=1)
    xp: Mapped[int] = mapped_column(Integer, default=0)
    gold: Mapped[int] = mapped_column(Integer, default=0)

    items: Mapped[list["CharacterItemModel"]] = relationship(
        back_populates="character", cascade="all, delete-orphan"
    )


class ItemModel(Base):
    __tablename__ = "items"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    name: Mapped[str] = mapped_column(String(255), unique=True)
    price: Mapped[int] = mapped_column(Integer)


class AdventureModel(Base):
    __tablename__ = "adventures"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    master_user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    title: Mapped[str] = mapped_column(String(255))
    status: Mapped[str] = mapped_column(String(32), index=True)

    participants: Mapped[list["AdventureParticipantModel"]] = relationship(
        back_populates="adventure", cascade="all, delete-orphan"
    )
    loot_entries: Mapped[list["LootEntryModel"]] = relationship(
        back_populates="adventure", cascade="all, delete-orphan"
    )
    report: Mapped["AdventureReportModel | None"] = relationship(
        back_populates="adventure", cascade="all, delete-orphan", uselist=False
    )


class AdventureParticipantModel(Base):
    __tablename__ = "adventure_participants"

    adventure_id: Mapped[str] = mapped_column(
        ForeignKey("adventures.id"), primary_key=True
    )
    character_id: Mapped[str] = mapped_column(
        ForeignKey("characters.id"), primary_key=True
    )

    adventure: Mapped[AdventureModel] = relationship(back_populates="participants")


class LootEntryModel(Base):
    __tablename__ = "loot_entries"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    adventure_id: Mapped[str] = mapped_column(ForeignKey("adventures.id"), index=True)
    character_id: Mapped[str] = mapped_column(ForeignKey("characters.id"), index=True)
    xp: Mapped[int] = mapped_column(Integer)
    gold: Mapped[int] = mapped_column(Integer)

    adventure: Mapped[AdventureModel] = relationship(back_populates="loot_entries")


class AdventureReportModel(Base):
    __tablename__ = "adventure_reports"

    adventure_id: Mapped[str] = mapped_column(
        ForeignKey("adventures.id"), primary_key=True
    )
    author_user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    content: Mapped[str] = mapped_column(Text)

    adventure: Mapped[AdventureModel] = relationship(back_populates="report")


class CharacterItemModel(Base):
    __tablename__ = "character_items"
    __table_args__ = (UniqueConstraint("character_id", "item_id"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    character_id: Mapped[str] = mapped_column(ForeignKey("characters.id"), index=True)
    item_id: Mapped[str] = mapped_column(ForeignKey("items.id"), index=True)

    character: Mapped[CharacterModel] = relationship(back_populates="items")
