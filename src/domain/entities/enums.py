from enum import Enum


class UserRole(str, Enum):
    PLAYER = "PLAYER"
    GM = "GM"


class AdventureStatus(str, Enum):
    OPEN = "OPEN"
    FINISHED = "FINISHED"
