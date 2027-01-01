"""
Memory node to save all data we need to retrieve later. Should be started by launch file?
Or, initialise it in machine and pass it to states?
"""

import rospy
import tf2_ros as tf2
from geometry_msgs.msg import Pose2D
from tf.transformations import euler_from_quaternion

from itr_coursework.srv import FindObject, FindObjectResponse, FindOwner, FindOwnerResponse #*

from navigation import Map
from .observations import Observations

class Memory:
    def __init__(self):
        self.map = Map()
        self.requestable_items = []
        self.observations = Observations()
        self.object_viewpoint: Pose2D | None = None
        self.owner_position = Pose2D()
        self.find_object_service = rospy.Service(
            "/find_object",
            FindObject,
            self.find_object_callback
        )
        self.find_owner_service = rospy.Service(
            "/find_owner",
            FindOwner,
            self.find_owner_callback
        )
        
    def find_object_callback(self, request):
        viewpoint = self.observations.find(request.object_name)
        if viewpoint:
            seen = True
            self.object_viewpoint = viewpoint
            
        else:
            seen = False
            roomE = self.map.get_room("E")
            self.object_viewpoint = Pose2D(roomE.centre.x, roomE.centre.y,)

        return FindObjectResponse(seen=seen)

    def find_owner_callback(self, request):
        return FindOwnerResponse(position = self.owner_position)

    def save_owner_position(self, pose):
        self.owner_position.x = pose.x
        self.owner_position.y = pose.y
        # theta?

    def get_pose_at_time(self, timestamp):
        try:
            transform = tf2.Buffer().lookup_transform(
                "map",
                "base_footprint",
                timestamp,
                rospy.Duration(1)
            )
        except (tf2.LookupException, tf2.ConnectivityException, tf2.ExtrapolationException) as e:
            rospy.logwarn("Could not get pose")
            return None

        pose = Pose2D()
        pose.x = transform.transform.translation.x
        pose.y = transform.transform.translation.y

        rotation = transform.transform.rotation
        quaternion = (rotation.x, rotation.y, rotation.z, rotation.w)
        roll, pitch, yaw = euler_from_quaternion(quaternion)
        pose.theta = yaw

        return pose
