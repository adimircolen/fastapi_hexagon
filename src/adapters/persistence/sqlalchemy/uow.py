from sqlalchemy.orm import Session

from adapters.persistence.sqlalchemy.repositories.repositories import (
    SqlAlchemyAdventureRepository,
    SqlAlchemyCharacterRepository,
    SqlAlchemyItemRepository,
    SqlAlchemyUserRepository,
)


class SqlAlchemyUnitOfWork:
    def __init__(self, session: Session):
        self.session = session
        self.users = SqlAlchemyUserRepository(session)
        self.characters = SqlAlchemyCharacterRepository(session)
        self.adventures = SqlAlchemyAdventureRepository(session)
        self.items = SqlAlchemyItemRepository(session)

    def __enter__(self) -> "SqlAlchemyUnitOfWork":
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        if exc_type is not None:
            self.rollback()

    def commit(self) -> None:
        self.session.commit()

    def rollback(self) -> None:
        self.session.rollback()
