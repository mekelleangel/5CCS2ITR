from tf.transformations import quaternion_from_euler

from datatypes import Room


"""
#* Coord in room can be True for more than one Room (doorways, open-plan areas). Decide tie-breaker up front (first match, smallest area, or hysteresis so it doesn't flicker on a boundary).
#* Make sure (x, y) is in the same coordinate frame as your Room bounds (usually map, not odom—odom drifts).

give coords, get room name
give coords, get room

give room name, get room object
give room name, get coords (centre, entrance)


should always return room objects because they contain everything we need

give room name, get room object
give coords, get room object

"""

class Map:
    def __init__(self):
        self._roomA = Room("A", [10, 20], [10,20]) #* add coordinates
        self._roomB = Room("B", [10, 20], [10,20])
        self._roomC = Room("C", [10, 20], [10,20])
        self._roomD = Room("D", [10, 20], [10,20])
        self._roomE = Room("E", [10, 20], [10,20])
        self._roomF = Room("F", [10, 20], [10,20])

    @property
    def rooms(self): return [
        self._roomA, self._roomB, self._roomC, 
        self._roomD, self._roomE, self._roomF,
    ]

    def get_room(self, name: str) -> Room:
        for room in self.rooms:
            if room.name == name.upper():
                return room
        raise LookupError(f"Room with name {name} does not exist")

    def orient(self, coords) -> Room:
        """Return the room the given coordinates are in"""
        for room in self.rooms:
            if coords in room:
                return room
        raise LookupError(f"Coordinates {coords} are not in any room")

    def get_room_waypoints(self, room):
        """Return search or navigation waypoints"""

    def transform_point(self, point, target_frame, stamp):
        """Transform a detected point into another frame"""