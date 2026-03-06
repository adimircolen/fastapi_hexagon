from dataclasses import dataclass
from uuid import UUID


@dataclass
class Item:
    id: UUID
    name: str
    price: int
