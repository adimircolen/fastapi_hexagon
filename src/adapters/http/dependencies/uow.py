from collections.abc import Generator

from adapters.persistence.sqlalchemy.session import SessionLocal
from adapters.persistence.sqlalchemy.uow import SqlAlchemyUnitOfWork


def get_uow() -> Generator[SqlAlchemyUnitOfWork, None, None]:
    session = SessionLocal()
    try:
        yield SqlAlchemyUnitOfWork(session)
    finally:
        session.close()
