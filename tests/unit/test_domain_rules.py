from uuid import uuid4

import pytest

from domain.entities.adventure import Adventure, AdventureReport, LootDistribution
from domain.entities.character import Character
from domain.exceptions import InvalidOperationError


def test_finish_adventure_requires_loot_for_all_participants() -> None:
    adventure = Adventure(id=uuid4(), master_user_id=uuid4(), title="Dungeon")
    participant_a = uuid4()
    participant_b = uuid4()
    adventure.add_participant(participant_a)
    adventure.add_participant(participant_b)

    with pytest.raises(InvalidOperationError):
        adventure.finish(
            loot=[LootDistribution(character_id=participant_a, xp=100, gold=50)],
            report=AdventureReport(author_user_id=uuid4(), content="Good run"),
        )


def test_character_award_updates_level_by_xp_threshold() -> None:
    character = Character(
        id=uuid4(),
        user_id=uuid4(),
        name="Archer",
        level=1,
        xp=0,
        gold=0,
    )

    character.award(xp=2100, gold=10)

    assert character.level == 3
    assert character.xp == 2100
    assert character.gold == 10
