from dataclasses import dataclass, field
from uuid import UUID

from domain.entities.enums import AdventureStatus
from domain.exceptions import InvalidOperationError


@dataclass
class LootDistribution:
    character_id: UUID
    xp: int
    gold: int


@dataclass
class AdventureReport:
    author_user_id: UUID
    content: str


@dataclass
class Adventure:
    id: UUID
    master_user_id: UUID
    title: str
    status: AdventureStatus = AdventureStatus.OPEN
    participant_ids: list[UUID] = field(default_factory=list)
    loot: list[LootDistribution] = field(default_factory=list)
    report: AdventureReport | None = None

    def add_participant(self, character_id: UUID) -> None:
        if self.status == AdventureStatus.FINISHED:
            raise InvalidOperationError("Cannot add participant to finished adventure")
        if character_id in self.participant_ids:
            return
        self.participant_ids.append(character_id)

    def finish(self, loot: list[LootDistribution], report: AdventureReport) -> None:
        if self.status == AdventureStatus.FINISHED:
            raise InvalidOperationError("Adventure already finished")
        if not self.participant_ids:
            raise InvalidOperationError("Adventure must have participants")
        if not loot:
            raise InvalidOperationError("Adventure must have loot")
        if not report.content.strip():
            raise InvalidOperationError("Adventure report is required")

        loot_character_ids = {entry.character_id for entry in loot}
        participant_ids = set(self.participant_ids)
        if loot_character_ids != participant_ids:
            raise InvalidOperationError(
                "Loot must include all and only adventure participants"
            )

        if any(entry.gold < 0 or entry.xp < 0 for entry in loot):
            raise InvalidOperationError("Loot values must be non-negative")

        self.loot = loot
        self.report = report
        self.status = AdventureStatus.FINISHED
