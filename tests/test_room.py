
import unittest
# from geometry_msgs.msg import Pose2D 
# from src import Room, NumTypeError


#* uncomment the imports above and remove everything below up until the line when running in ros

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from room import Room, NumTypeError

from dataclasses import dataclass
@dataclass
class Pose2D:
    x: int
    y: int
    theta: int

# -------------------------------------------------------------------------------


class TestRoom(unittest.TestCase):

    def setUp(self):
        self.room = Room("Test")

    def test_centre_property(self):
        self.room.x = (20, 40)
        self.room.y = (60, 80)
        self.assertEqual(self.room.centre.x, 30)
        self.assertEqual(self.room.centre.y, 70)
        self.assertEqual(self.room.centre, Room.Coordinate(30, 70))

    def test_centre_property_with_none_values(self):
        self.assertEqual(self.room.centre.x, None)
        self.assertEqual(self.room.centre.y, None)
        self.assertEqual(self.room.centre, Room.Coordinate(None, None))

    def test_centre_property_with_mixed_values(self):
        self.room.x = (20, 40)
        self.room.y.lower = 60
        self.assertEqual(self.room.centre.x, 30)
        self.assertEqual(self.room.centre.y, None)
        self.assertEqual(self.room.centre, Room.Coordinate(30, None))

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
            Pose2D(30, 70, 60),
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
            ("centre x", self.room.centre.x), 
            ("centre y", self.room.centre.y),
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
