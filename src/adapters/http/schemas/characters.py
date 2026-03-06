from uuid import UUID

from pydantic import BaseModel


class CreateCharacterRequest(BaseModel):
    user_id: UUID
    name: str


class CharacterResponse(BaseModel):
    id: UUID
    user_id: UUID
    name: str
    level: int
    xp: int
    gold: int


class ItemResponse(BaseModel):
    id: UUID
    name: str
    price: int


class PurchaseItemRequest(BaseModel):
    item_id: UUID


class CreateItemRequest(BaseModel):
    name: str
    price: int
