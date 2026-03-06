from typing import Protocol
from uuid import UUID

from domain.entities.adventure import Adventure


class AdventureRepository(Protocol):
    def get_by_id(self, adventure_id: UUID) -> Adventure | None: ...

    def add(self, adventure: Adventure) -> None: ...

    def update(self, adventure: Adventure) -> None: ...
