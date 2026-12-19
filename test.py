

from dataclasses import dataclass

'''
/memory/room/A
/memory/room/B
...
/memory/room/F
'''

"""

class Interval:
    def __init__(self, lower, upper):
        self.lower = lower
        self.upper = upper

    def __contains__(self, value):
        return self.lower <= value <= self.upper

class Room:
    def __init__(self, name, x, y):
        self.name = name
        self.x = x
        self.y = y


x = Interval(1, 5)
y = Interval(3, 9)

room = Room(
    "A",
    Interval(1, 5),
    Interval(3, 9)
)

if x in room.x

Room:
    name
    x.1 x.2 x.range
    y.1 y.2 y.range


class CoordRange:
    self.1 = Int
    self.2 = Int
    
    def __contains__(self, value):
        return self.1 <= value <= self.2

x_coord_range = CoordRange(2.5, 17.6)

"""

'''



class AxisRange:
    @dataclass
    class Range:
        bounds: CoordRange
        
        def __contains__(self, value):
            return self.bounds.lower <= value <= self.bounds.upper
    
    @property
    def range(self): return self.Range(self)

@dataclass
class Room:
    name: str = ""
    x: AxisRange = None
    y: AxisRange = None

x = AxisRange()
x.lower = 0
x.upper = 10

y = AxisRange()
y.lower = 10
y.upper = 20

room = Room()
room.name = "A"
room.x = x
room.y = y

room.x.lower
room.x.upper
room.x.range

if 5 in room.x.range: print("yes")
'''


@dataclass
class Pose2D:
    x: int = 3
    y: int = 4
    theta: int = 63

    
class AxisRange:
    
    @dataclass
    class _Range:
        bounds: AxisRange
        
        def __contains__(self, value):
            return self.bounds.lower <= value <= self.bounds.upper

        def __str__(self):
            return f"{self.bounds.lower}...{self.bounds.upper}"



    def __init__(self, lower = None, upper = None):
        if lower is None or upper is None:
            self.lower, self.upper = lower, upper

        else:
            self.lower = min(lower, upper)
            self.upper = max(lower, upper)
        
    def __str__(self):
            return f"{self.lower} and {self.upper}"

    @property
    def _guarded(self):
        return self.lower is not None and self.upper is not None
    
    @property
    def range(self):
        if self._guarded:
            return self._Range(self)
        return None
        
    @property
    def midpoint(self):
        if self._guarded:
            return self.lower + 0.5 * (self.upper - self.lower)
        return None



@dataclass
class Room:
    name: str = ""
    _x: AxisRange = AxisRange()
    _y: AxisRange = AxisRange()

    def __contains__(self, coord):
        return coord.x in self.x.range and coord.y in self.y.range

    def __str__(self):
        return f"Room: {self.name}, x coordinates: {self.x}, y coordinates: {self.y}"

    @property
    def centre(self):
        return (self.x.midpoint, self.y.midpoint)

    @property
    def x(self): return self._x

    @property
    def y(self): return self._y
    
    @x.setter
    def x(self, value):
        match value:
            case (x1, x2) if isinstance(x1, int) and isinstance(x2, int): #other num types
                self._x = AxisRange(x1, x2)
                
            case x if isinstance(x, AxisRange):
                self._x = x
                
            case _: raise Exception

    @y.setter
    def y(self, value):
        match value:
            case (y1, y2) if isinstance(y1, int) and isinstance(y2, int):
                self._y = AxisRange(y1, y2)
                
            case y if isinstance(y, AxisRange):
                self._y = y
                
            case _: raise Exception
                
        

'''
room = Room()
room.name = "A"
room.x = AxisRange(20, 35)
room.y = AxisRange(15, 45)

print(room.x.lower)
print(room.x.upper)
print(room.x.range)
print(room.centre)


if 3 in room.x.range: print("yes")
if 4 in room.y.range: print("yes")

pose = Pose2D(3,4)
if pose in room: print("yes")
else: print("no")
'''


roomB = Room("B")
print(roomB, "\n")

roomB.x.lower = 6
print(roomB, "\n")

roomB.x.upper = 19
print(roomB, "\n")

roomB.x = AxisRange(20, 35)
print(roomB, "\n")


roomB.y = (5, -10)
print(roomB, "\n")
print(roomB.y.midpoint, "\n")

roomB.y = (-10, 5)
print(roomB, "\n")
print(roomB.y.midpoint, "\n")


roomB.y = (-5, 10)
print(roomB, "\n")
print(roomB.y.midpoint, "\n")

roomB.y = (10, -5)
print(roomB, "\n")
print(roomB.y.midpoint, "\n")

# check centres n shit when empty
