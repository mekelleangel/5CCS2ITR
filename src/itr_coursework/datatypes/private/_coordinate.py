from dataclasses import dataclass
from .numtype import NumType

@dataclass
class Coordinate:
    x : NumType | None = None
    y : NumType | None = None

    def __repr__(self):
        return f"({self.x!r}, ({self.y!r})"

    def __iter__(self):
        yield self.x
        yield self.y