from uuid import UUID

from pydantic import BaseModel


class CreateAdventureRequest(BaseModel):
    master_user_id: UUID
    title: str


class AddParticipantRequest(BaseModel):
    character_id: UUID


class LootEntryRequest(BaseModel):
    character_id: UUID
    xp: int
    gold: int


class FinishAdventureRequest(BaseModel):
    author_user_id: UUID
    report_content: str
    loot_entries: list[LootEntryRequest]


class AdventureResponse(BaseModel):
    id: UUID
    master_user_id: UUID
    title: str
    status: str
    participant_ids: list[UUID]
