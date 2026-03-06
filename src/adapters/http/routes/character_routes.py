from fastapi import APIRouter, Depends, status

from adapters.http.dependencies.uow import get_uow
from adapters.http.routes.errors import map_exception_to_http
from adapters.http.schemas.characters import (
    CharacterResponse,
    CreateCharacterRequest,
    ItemResponse,
    PurchaseItemRequest,
)
from adapters.persistence.sqlalchemy.uow import SqlAlchemyUnitOfWork
from application.use_cases.character_queries import (
    GetCharacterUseCase,
    ListCharacterItemsUseCase,
)
from application.use_cases.create_character import (
    CreateCharacterCommand,
    CreateCharacterUseCase,
)
from application.use_cases.purchase_item import PurchaseItemCommand, PurchaseItemUseCase

router = APIRouter(prefix="/characters", tags=["characters"])


@router.post("", response_model=CharacterResponse, status_code=status.HTTP_201_CREATED)
def create_character(
    request: CreateCharacterRequest,
    uow: SqlAlchemyUnitOfWork = Depends(get_uow),
) -> CharacterResponse:
    try:
        character = CreateCharacterUseCase(uow).execute(
            CreateCharacterCommand(user_id=request.user_id, name=request.name)
        )
        return CharacterResponse(
            id=character.id,
            user_id=character.user_id,
            name=character.name,
            level=character.level,
            xp=character.xp,
            gold=character.gold,
        )
    except Exception as exc:  # noqa: BLE001
        raise map_exception_to_http(exc) from exc


@router.get("/{character_id}", response_model=CharacterResponse)
def get_character(
    character_id: str,
    uow: SqlAlchemyUnitOfWork = Depends(get_uow),
) -> CharacterResponse:
    try:
        from uuid import UUID

        character = GetCharacterUseCase(uow).execute(UUID(character_id))
        return CharacterResponse(
            id=character.id,
            user_id=character.user_id,
            name=character.name,
            level=character.level,
            xp=character.xp,
            gold=character.gold,
        )
    except Exception as exc:  # noqa: BLE001
        raise map_exception_to_http(exc) from exc


@router.post("/{character_id}/items/purchase", status_code=status.HTTP_204_NO_CONTENT)
def purchase_item(
    character_id: str,
    request: PurchaseItemRequest,
    uow: SqlAlchemyUnitOfWork = Depends(get_uow),
) -> None:
    try:
        from uuid import UUID

        PurchaseItemUseCase(uow).execute(
            PurchaseItemCommand(
                character_id=UUID(character_id),
                item_id=request.item_id,
            )
        )
    except Exception as exc:  # noqa: BLE001
        raise map_exception_to_http(exc) from exc


@router.get("/{character_id}/items", response_model=list[ItemResponse])
def list_character_items(
    character_id: str,
    uow: SqlAlchemyUnitOfWork = Depends(get_uow),
) -> list[ItemResponse]:
    try:
        from uuid import UUID

        items = ListCharacterItemsUseCase(uow).execute(UUID(character_id))
        return [ItemResponse(id=item.id, name=item.name, price=item.price) for item in items]
    except Exception as exc:  # noqa: BLE001
        raise map_exception_to_http(exc) from exc
