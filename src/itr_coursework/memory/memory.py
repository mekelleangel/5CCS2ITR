"""
Memory node to save all data we need to retrieve later.
"""

import rospy
import tf2_ros as tf2
from geometry_msgs.msg import Pose2D
from tf.transformations import euler_from_quaternion

import threading

from itr_coursework.srv import FindObject, FindObjectResponse, FindOwner, FindOwnerResponse #*
from itr_coursework.msg import Observation

from .observations import Observations

class Memory:
    def __init__(self):
        self._tf_buffer = tf2.Buffer()
        self._tf_listener = tf2.TransformListener(self._tf_buffer)
        self._find_object_service = rospy.Service(
            "/find_object",
            FindObject,
            self._find_object_callback
        )

        self.find_object_event = threading.Event()
        self.requestable_items = [] #*
        self.observations = Observations()
        self.requested_object = ""
        self.requested_object_viewpoint: Pose2D | None = None
        
    def _find_object_callback(self, request):
        observation = self.observations.find(request.object_name)
        seen = False if observation is None else True

        self.requested_object = request.object_name
        self.requested_object_viewpoint = observation.viewpoint if observation else None
        self.find_object_event.set()
        

        return FindObjectResponse(seen=seen)

    def get_pose_at_time(self, timestamp):
        try:
            transform = self._tf_buffer.lookup_transform(
                "map",
                "base_footprint",
                timestamp,
                rospy.Duration(1)
            )
        except (tf2.LookupException, tf2.ConnectivityException, tf2.ExtrapolationException) as e:
            raise RuntimeError("TF lookup failed: could not determine robot pose in map frame")

        pose = Pose2D()
        pose.x = transform.transform.translation.x
        pose.y = transform.transform.translation.y

        rotation = transform.transform.rotation
        quaternion = (rotation.x, rotation.y, rotation.z, rotation.w)
        roll, pitch, yaw = euler_from_quaternion(quaternion)
        pose.theta = yaw

        return pose
