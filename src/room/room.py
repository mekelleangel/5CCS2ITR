

from dataclasses import dataclass, field
from axis_range import AxisRange
from numtype import NumType

"""
System to allow easy setting and checking of room bounds in order 
to figure out which room the robot is in

Note- Most of this is completely unecessary things I added for fun
"""


@dataclass
class Room:
    name: str = ""
    _x: AxisRange = field(default_factory=AxisRange)
    _y: AxisRange = field(default_factory=AxisRange)

    def __contains__(self, coord):
        match coord:
            case (cx, cy): x,y = cx,cy
            case [cx, cy]: x,y = cx,cy
            case {"x": cx, "y": cy}: x,y = cx,cy
            case {"X": cx, "Y": cy}: x,y = cx,cy
            case c if "x" in dir(c) and "y" in dir(c): x,y = c.x, c.y
            case c if "X" in dir(c) and "Y" in dir(c): x,y = c.x, c.y

        if NumType(x) in self.x.range and NumType(y) in self.y.range:
            return True

        return False


    def __str__(self):
        return f"Room: {self.name} \nx coordinates: {self.x}, \ny coordinates: {self.y} \ncentre: {self.centre}"

    @property
    def x(self): return self._x

    @property
    def y(self): return self._y
    
    @x.setter
    def x(self, value):
        match value:
            case x if isinstance(x, AxisRange): self._x = x
            case (x1, x2): self._x = AxisRange(x1, x2)
            case [x1, x2]: self._x = AxisRange(x1, x2)
            case _:
                raise ValueError(f"Unsupported type for Room attribute x")

    @y.setter
    def y(self, value):
        match value:
            case y if isinstance(y, AxisRange): self._y = y
            case (y1, y2): self._y = AxisRange(y1, y2)
            case [y1, y2]: self._y = AxisRange(y1, y2)
            case _:
                raise ValueError(f"Unsupported type for Room attribute y")
                
    @property
    def centre(self):
        return (self.x.midpoint, self.y.midpoint)

                                        