

from dataclasses import dataclass, field
from fractions import Fraction
import math
import numbers
import unittest


@dataclass
class Pose2D:
    x: int = 3
    y: int = 4
    theta: int = 63



class NumTypeError(ValueError):
    def __init__(self, bad_value):
        self.bad_value = bad_value
        super().__init__(
            f"Cannot assign NumType to non-numeral: {bad_value!r}"
        )

class NumTypeMeta(type):
    def __call__(cls, n):
        if n is None: return n
        return cls.numtype(n)
    
    def numtype(self, n):
        """
        Return a numeric value (int, float, Decimal, or Fraction),
        or raise exception if invalid.
        """
        if isinstance(n, bool):
            raise NumTypeError(n)

        if isinstance(n, numbers.Real):
            if math.isnan(n):
                raise NumTypeError(n)
            return n

        if isinstance(n, str):
            cleaned = n.strip().replace(",", "")
            if not cleaned:
                raise NumTypeError(n)

            # Try standard float/int strings first (handles "42", "-2.5", "inf", "-0.0")
            try:
                val = float(cleaned)
                if math.isnan(val):
                    raise NumTypeError(n)
                return val
            except ValueError:
                pass

            # Fall back to fractions like "1/2" or "-3/4"
            try:
                return Fraction(cleaned)
            except (ValueError, ZeroDivisionError):
                raise NumTypeError(n)

        raise NumTypeError(n)



class NumType(metaclass=NumTypeMeta):
    pass
    




    
class AxisRange:
    
    @dataclass
    class _Range:
        bounds: AxisRange
        
        def __contains__(self, value):
            return self.bounds.lower <= value <= self.bounds.upper

        def __str__(self):
            return f"{self.bounds.lower}...{self.bounds.upper}"



    def __init__(self, lower = None, upper = None):
        lower = NumType(lower)
        upper = NumType(upper)
        if lower is None or upper is None:
            self._lower, self._upper = lower, upper
            return
        self._lower = min(lower, upper)
        self._upper = max(lower, upper)
        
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

    @property
    def lower(self): return self._lower

    @property
    def upper(self): return self._upper

    @lower.setter
    def lower(self, v):
        value = NumType(v)        
        if value is None or self.upper is None:
            self._lower = value
        else:
            self._lower = min(value, self.upper)
            self._upper = max(value, self.upper)

    @upper.setter
    def upper(self, v):
        value = NumType(v)
        if value is None or self.lower is None:
            self._upper = value
        else:
            self._lower = min(value, self.lower)
            self._upper = max(value, self.lower)
        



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

                                         


class TestRoom(unittest.TestCase):

    def setUp(self):
        self.room = Room("Test")

    def test_centre_property(self):
        self.room.x = (20, 40)
        self.room.y = (60, 80)
        self.assertEqual(self.room.centre, (30,70))

    def test_contains_override_allows_use_of_in_keyword_method(self):
        """
        I overrode the __contains__() method in Room so that you
        can easily check if a coordinate c is in a room using the syntax
        "if c in room"
        """
        self.room.x = (20, 40)
        self.room.y = (60, 80)
        try: True if (30,70) in self.room else False
        except(SyntaxError):
            self.fail("Syntax error raised by 'in' keyword")

    def test_contains_method_coordinate_formats(self):
        """
        Test all the permitted coordinate formats are accepted
        """
        self.room.x = (20, 40)
        self.room.y = (60, 80)
        coords = [
            Pose2D(30, 70),
            (30, 70),
            [30, 70],
            {"x": 30, "y": 70},
            {"X": 30, "Y": 70},
            ("20", "80"),
            (30.0, 70.00),
        ]
        for coord in coords:
            with self.subTest(case=coord):
                try: 
                    if coord in self.room: pass
                except Exception as e:
                    self.fail(f"Exception {e} raised")

    def test_contains_method_comparison_boundaries(self):
        self.room.x = (20, 40)
        self.room.y = (60, 80)

        x_boundaries = [
            [(10, 70), False],
            [(19, 70), False],
            [(20, 70), True],
            [(21, 70), True],
            [(30, 70), True],
            [(39, 70), True],
            [(40, 70), True],
            [(41, 70), False],
            [(100, 70), False],
        ]

        y_boundaries = [
            [(30, 50), False],
            [(30, 59), False],
            [(30, 60), True],
            [(30, 61), True],
            [(30, 79), True],
            [(30, 80), True],
            [(30, 81), False],
            [(30, 100), False],
        ]

        for (coords, boolean) in x_boundaries + y_boundaries:
            with self.subTest(case = coords):
                ans = coords in self.room
                self.assertEqual(
                   ans, boolean
                )

    def test_propeties_are_none_when_coordinates_are_none(self):
        values = [
            ("lower x", self.room.x.lower),
            ("upper x", self.room.x.upper),
            ("lower y", self.room.y.lower), 
            ("upper y", self.room.y.upper),
            ("centre x", self.room.centre[0]), 
            ("centre y", self.room.centre[1]),
        ]
        for case, value in values:
            with self.subTest(case=case, value=value):
                self.assertEqual(value, None)

    def test_accepts_string_numerals_as_room_coordinates_and_casts_as_float(self):
        for value in ["10", "20", "30"]:
            with self.subTest():
                self.room.x.lower = value
                self.assertEqual(self.room.x.lower, float(value))

        for value in [("40", "80"), ("40.5", "80.285")]:
            with self.subTest():
                self.room.x = value
                self.assertEqual(self.room.x.lower, float(value[0]))
                self.assertEqual(self.room.x.upper, float(value[1]))

    def test_rejects_non_numeral_coordinates_as_room_coordinates(self):
        for value in ["", "bad", True]:
            with self.subTest(), self.assertRaises(NumTypeError):
                self.room.x.lower = value

    def test_lower_bound_is_the_smaller_number_regardless_of_position_in_args(self):
        self.room.x = (40, 20)
        self.assertEqual(self.room.x.lower, 20)
        self.assertEqual(self.room.x.upper, 40)

    def test_lower_bound_is_the_smaller_number_even_if_updated_to_larger(self):
        self.room.x = (20, 40)
        self.room.x.lower = 50
        self.assertEqual(self.room.x.lower, 40)
        self.assertEqual(self.room.x.upper, 50)

    def test_coordinate_ranges(self):
        self.room.x = (70, 90)
        self.assertEqual(self.room.x.lower, 70)
        self.assertEqual(self.room.x.upper, 90)
        
    def test_room_coordinate_assignment_formatting(self):
        """
        There is a lot of flexibility with how you pass in the room
        coordinates.
        """
