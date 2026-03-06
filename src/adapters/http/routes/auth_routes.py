import time

from fastapi import APIRouter, Depends, Query
from fastapi.responses import RedirectResponse

from adapters.external.discord_oauth_gateway import DiscordOAuthHttpGateway
from adapters.http.dependencies.oauth_state import OAuthStatePayload, OAuthStateSigner
from adapters.http.dependencies.uow import get_uow
from adapters.http.routes.errors import map_exception_to_http
from adapters.http.schemas.auth import DiscordAuthorizationUrlResponse, UserResponse
from adapters.persistence.sqlalchemy.uow import SqlAlchemyUnitOfWork
from application.use_cases.authenticate_with_discord import (
    AuthenticateWithDiscordCommand,
    AuthenticateWithDiscordUseCase,
)
from config.settings import get_settings
from domain.entities.enums import UserRole

router = APIRouter(prefix="/auth", tags=["auth"])


def _create_gateway() -> DiscordOAuthHttpGateway:
    settings = get_settings()
    return DiscordOAuthHttpGateway(
        client_id=settings.discord_client_id,
        client_secret=settings.discord_client_secret,
        redirect_uri=settings.discord_redirect_uri,
    )


def _create_state_signer() -> OAuthStateSigner:
    settings = get_settings()
    return OAuthStateSigner(secret=settings.oauth_state_secret)


@router.get("/discord/login", response_model=DiscordAuthorizationUrlResponse)
def discord_login_url(
    role: str = Query(default="PLAYER"),
) -> DiscordAuthorizationUrlResponse:
    try:
        normalized_role = UserRole(role.upper())
        state_signer = _create_state_signer()
        state = state_signer.dumps(
            OAuthStatePayload(role=normalized_role.value, iat=int(time.time()))
        )

        gateway = _create_gateway()
        url = gateway.get_authorization_url(state=state)
        return DiscordAuthorizationUrlResponse(authorization_url=url)
    except Exception as exc:  # noqa: BLE001
        raise map_exception_to_http(exc) from exc


@router.get("/discord/login/redirect")
def discord_login_redirect(
    role: str = Query(default="PLAYER"),
) -> RedirectResponse:
    try:
        normalized_role = UserRole(role.upper())
        state_signer = _create_state_signer()
        state = state_signer.dumps(
            OAuthStatePayload(role=normalized_role.value, iat=int(time.time()))
        )

        gateway = _create_gateway()
        url = gateway.get_authorization_url(state=state)
        return RedirectResponse(url=url, status_code=302)
    except Exception as exc:  # noqa: BLE001
        raise map_exception_to_http(exc) from exc


@router.get("/discord/callback", response_model=UserResponse)
def discord_callback(
    code: str,
    state: str,
    uow: SqlAlchemyUnitOfWork = Depends(get_uow),
) -> UserResponse:
    try:
        state_payload = _create_state_signer().loads(state)
        role = UserRole(state_payload.role)
        gateway = _create_gateway()

        user = AuthenticateWithDiscordUseCase(uow, gateway).execute(
            AuthenticateWithDiscordCommand(code=code, role=role)
        )
        return UserResponse(
            id=user.id,
            discord_id=user.discord_id,
            username=user.username,
            role=user.role.value,
        )
    except Exception as exc:  # noqa: BLE001
        raise map_exception_to_http(exc) from exc
