"""
A class to implement the position estimater for the real robot
#* remember to check the laser frame and camera alignment before converting bearings to scan angles.
"""
import rospy
from sensor_msgs.msg import LaserScan

from datatypes import BBox
from . import BasePositionEstimater

class RealPositionEstimater(BasePositionEstimater):
    def __init__(self):
        self.image_width: int #* type?
        self.horizontal_fov: int #* type?
        self.latest_scan: LaserScan | None = None
        self.latest_person_bbox: BBox | None = None
        self.scan_subscriber = rospy.Subscriber(
            "/scan",
            LaserScan,
            self.scan_cb
        )
        super().__init__()

    def get_position(self):
        """Match the point to the person detection using the image timestamp and calculate distance and bearing"""

    def scan_cb(self, msg):
        """Recieve /scan publications"""

    def update_person_detection(self, detection, stamp):
        """Store the person bounding box"""

    def pixel_to_bearing(self, pixel_x):
        """Convert horizontal pixel position to bearing"""

    def bbox_to_scan_angles(self, bbox):
        """Calculate the angular interval covered by the person"""

    def get_valid_ranges(self, angle_min, angle_max):
        """Extract finite, positive laser readings within valid sensor limits"""

    def get_person_position(self):
        """Calculate distance and bearing from the bounding box and laser readings"""