from tf.transformations import quaternion_from_euler

from datatypes import Room


"""
#* Coord in room can be True for more than one Room (doorways, open-plan areas). Decide tie-breaker up front (first match, smallest area, or hysteresis so it doesn't flicker on a boundary).
#* Make sure (x, y) is in the same coordinate frame as your Room bounds (usually map, not odom—odom drifts).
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

    def get_room(self, name) -> Room:
        for room in self.rooms:
            if room.name == name.upper():
                return room
        raise LookupError(f"Room with name {name} does not exist")

    def orient(self, coords) -> str:
        """Return name of a location in the map using coordinates"""
        for room in self.rooms:
            if coords in room:
                return room.name
        raise LookupError(f"Coordinates {coords} do not exist within the map")

    def get_coordinates_for_room(self, room_name):
        room = self.get_room(room_name)
        q = quaternion_from_euler(0, 0, 90)
        return room.centre.x, room.centre.y, q