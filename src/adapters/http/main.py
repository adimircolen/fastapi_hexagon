from fastapi import FastAPI

from adapters.http.routes.adventure_routes import router as adventure_router
from adapters.http.routes.auth_routes import router as auth_router
from adapters.http.routes.character_routes import router as character_router
from adapters.http.routes.item_routes import router as item_router
from adapters.persistence.sqlalchemy.base import Base
from adapters.persistence.sqlalchemy.session import engine


def create_app() -> FastAPI:
    app = FastAPI(title="RPG Adventures API", version="0.1.0")

    Base.metadata.create_all(bind=engine)

    app.include_router(auth_router)
    app.include_router(character_router)
    app.include_router(adventure_router)
    app.include_router(item_router)

    return app


app = create_app()
