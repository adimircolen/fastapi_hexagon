from uuid import UUID

from fastapi import APIRouter, Depends, status

from adapters.http.dependencies.uow import get_uow
from adapters.http.routes.errors import map_exception_to_http
from adapters.http.schemas.adventures import (
    AddParticipantRequest,
    AdventureResponse,
    CreateAdventureRequest,
    FinishAdventureRequest,
)
from adapters.persistence.sqlalchemy.uow import SqlAlchemyUnitOfWork
from application.use_cases.manage_adventure import (
    AddAdventureParticipantUseCase,
    AddParticipantCommand,
    CreateAdventureCommand,
    CreateAdventureUseCase,
    FinishAdventureCommand,
    FinishAdventureUseCase,
    LootEntryInput,
)

router = APIRouter(prefix="/adventures", tags=["adventures"])


@router.post("", response_model=AdventureResponse, status_code=status.HTTP_201_CREATED)
def create_adventure(
    request: CreateAdventureRequest,
    uow: SqlAlchemyUnitOfWork = Depends(get_uow),
) -> AdventureResponse:
    try:
        adventure = CreateAdventureUseCase(uow).execute(
            CreateAdventureCommand(
                master_user_id=request.master_user_id,
                title=request.title,
            )
        )
        return AdventureResponse(
            id=adventure.id,
            master_user_id=adventure.master_user_id,
            title=adventure.title,
            status=adventure.status.value,
            participant_ids=adventure.participant_ids,
        )
    except Exception as exc:  # noqa: BLE001
        raise map_exception_to_http(exc) from exc


@router.post("/{adventure_id}/participants", response_model=AdventureResponse)
def add_participant(
    adventure_id: str,
    request: AddParticipantRequest,
    uow: SqlAlchemyUnitOfWork = Depends(get_uow),
) -> AdventureResponse:
    try:
        adventure = AddAdventureParticipantUseCase(uow).execute(
            AddParticipantCommand(
                adventure_id=UUID(adventure_id),
                character_id=request.character_id,
            )
        )
        return AdventureResponse(
            id=adventure.id,
            master_user_id=adventure.master_user_id,
            title=adventure.title,
            status=adventure.status.value,
            participant_ids=adventure.participant_ids,
        )
    except Exception as exc:  # noqa: BLE001
        raise map_exception_to_http(exc) from exc


@router.post("/{adventure_id}/finish", response_model=AdventureResponse)
def finish_adventure(
    adventure_id: str,
    request: FinishAdventureRequest,
    uow: SqlAlchemyUnitOfWork = Depends(get_uow),
) -> AdventureResponse:
    try:
        adventure = FinishAdventureUseCase(uow).execute(
            FinishAdventureCommand(
                adventure_id=UUID(adventure_id),
                author_user_id=request.author_user_id,
                report_content=request.report_content,
                loot_entries=[
                    LootEntryInput(
                        character_id=entry.character_id,
                        xp=entry.xp,
                        gold=entry.gold,
                    )
                    for entry in request.loot_entries
                ],
            )
        )
        return AdventureResponse(
            id=adventure.id,
            master_user_id=adventure.master_user_id,
            title=adventure.title,
            status=adventure.status.value,
            participant_ids=adventure.participant_ids,
        )
    except Exception as exc:  # noqa: BLE001
        raise map_exception_to_http(exc) from exc
