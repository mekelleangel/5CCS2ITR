"""
A class to implement the position estimater for the simulated robot
"""
import rospy
from geometry_msgs import PointStamped

from datatypes import Detection
from . import BasePositionEstimater

class SimPositionEstimater(BasePositionEstimater):
    def __init__(self):
        self.latest_scene_point: PointStamped | None = None
        self.latest_person_detection: Detection | None = None
        self.scene_point_subscriber = rospy.Subscriber(
            "/camera/scene_point",
            PointStamped,
            self.scene_point_cb
        )
        super().__init__()

    def get_position(self):
        """Match the point to the person detection using the image timestamp and calculate distance and bearing"""

    def scene_point_cb(self, msg):
        """Recieve /camera/scene_point publications"""

    def update_person_detection(self, detection, stamp):
        """Record a YOLO person detection"""