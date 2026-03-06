from dataclasses import dataclass
from uuid import UUID

from domain.exceptions import InvalidOperationError


@dataclass
class Character:
    id: UUID
    user_id: UUID
    name: str
    level: int
    xp: int
    gold: int

    def award(self, xp: int, gold: int) -> None:
        if xp < 0 or gold < 0:
            raise InvalidOperationError("Loot values must be non-negative")

        self.xp += xp
        self.gold += gold
        self.level = self._calculate_level()

    def spend_gold(self, value: int) -> None:
        if value < 0:
            raise InvalidOperationError("Item price must be non-negative")
        if self.gold < value:
            raise InvalidOperationError("Not enough gold")
        self.gold -= value

    def _calculate_level(self) -> int:
        return max(1, (self.xp // 1000) + 1)
