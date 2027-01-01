"""
Custom types to store and pass data
"""
from rospy import Time
from geometry_msgs import Pose2D
from std_msgs.msg import Header

from dataclasses import dataclass

from . import Room


@dataclass(frozen=True)
class BBox:
    x1: int
    x2: int
    y1: int
    y2: int

    @property
    def centre(self) -> tuple[float, float]:
        return (
            (self.x1 + self.x2)/2, (self.y1 + self.y2)/2
        )
    
@dataclass
class Detection:
    category: str
    confidence: float
    bbox: BBox

@dataclass
class ImageDetections:
    header: Header
    detections: list[Detection]
    requestables: list[str] | None = None

@dataclass
class PositionEstimate:
    distance: float
    bearing: int
    image_stamp: Time

@dataclass #* needed?
class Viewpoint:
    pose: Pose2D
    room: Room
    image_stamp: Time

@dataclass
class ItemRecord:
    category: str
    viewpoint: Viewpoint
