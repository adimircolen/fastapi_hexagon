from fastapi import APIRouter, Depends, status

from adapters.http.dependencies.uow import get_uow
from adapters.http.routes.errors import map_exception_to_http
from adapters.http.schemas.characters import CreateItemRequest, ItemResponse
from adapters.persistence.sqlalchemy.uow import SqlAlchemyUnitOfWork
from application.use_cases.create_item import CreateItemCommand, CreateItemUseCase

router = APIRouter(prefix="/items", tags=["items"])


@router.post("", response_model=ItemResponse, status_code=status.HTTP_201_CREATED)
def create_item(
    request: CreateItemRequest,
    uow: SqlAlchemyUnitOfWork = Depends(get_uow),
) -> ItemResponse:
    try:
        item = CreateItemUseCase(uow).execute(
            CreateItemCommand(name=request.name, price=request.price)
        )
        return ItemResponse(id=item.id, name=item.name, price=item.price)
    except Exception as exc:  # noqa: BLE001
        raise map_exception_to_http(exc) from exc
