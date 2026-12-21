"""
System to allow easy setting and checking of room bounds in order 
to figure out which room the robot is in

Dear code inspector, if you see this, it this is super uneccessary and nothing 
to do with the coursework, I just did it for fun cause I got sidetracked oops 
But it was useful in the end so I used it
"""

from dataclasses import dataclass
from .axis_range import AxisRange
from .numtype import NumType


class Room:
    @dataclass
    class Coordinate:
        x : NumType | None = None
        y : NumType | None = None

        def __repr__(self):
            return f"({self.x!r}, ({self.y!r})"

        def __iter__(self):
            yield self.x
            yield self.y

    def __init__(self, name = "", x = None, y = None):
        self.name = name
        self.x = AxisRange() if x is None else x
        self.y = AxisRange() if y is None else y

    def __repr__(self):
        return f"Room(name={self.name!r}, x={self.x!r}, y={self.y!r})"
    
    def __str__(self):
        return (
            f"Room: {self.name} \n"
            f"x coordinates: {self.x}, \n"
            f"y coordinates: {self.y} \n"
            f"centre: {self.centre}"
        )

    def __contains__(self, coord):
        match coord:
            case (x, y) if not isinstance(coord, (str, bytes)): 
                pass
            case {"x": x, "y": y} | {"X": x, "Y": y}: 
                pass
            case object(x=x, y=y) | object(X=x, Y=y): 
                pass
            case _: return False
        return x in self.x.range and y in self.y.range

    @staticmethod
    def _parse_range(value, axis: str) -> AxisRange:
        match value:
            case AxisRange(): 
                return value
            case (lower, upper) if not isinstance(value, (str, bytes)): 
                return AxisRange(lower, upper)
            case _: 
                raise ValueError(f"Unsupported format for {axis} range")
    
    @property
    def x(self): return self._x
    
    @x.setter
    def x(self, value):
        self._x = self._parse_range(value, "x")

    @property
    def y(self): return self._y

    @y.setter
    def y(self, value):
            self._y = self._parse_range(value, "y")
                
    @property
    def centre(self):
        return self.Coordinate(self.x.midpoint, self.y.midpoint)