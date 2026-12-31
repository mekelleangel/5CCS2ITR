"""
Moves robot between rooms and stored viewpoints
"""

import rospy
from move_base_msgs.msg import MoveBaseGoal
from tf.transformations import quaternion_from_euler
from geometry_msgs.msg import Pose2D

from .map import Map

class Navigator:
    def __init__(self, map: Map):
        self.map = map
        self.timeout = 0.5 # navigation timeout

    def create_move_goal(self, target):
        """Create move goal to a given room or viewpoint"""
        match target:
            case str(): x, y, q = self.map.get_coordinates_for_room(target)
            case Pose2D(): x, y, q = self._parse_coords_from_pose(target)
            case _: return None

        goal = MoveBaseGoal()
        goal.target_pose.header.frame_id = "map"
        goal.target_pose.header.stamp = rospy.Time.now()

        goal.target_pose.pose.position.x = x
        goal.target_pose.pose.position.y = y

        goal.target_pose.pose.orientation.x = q[0]
        goal.target_pose.pose.orientation.y = q[1]
        goal.target_pose.pose.orientation.z = q[2]
        goal.target_pose.pose.orientation.w = q[3]

        return goal        

    def _parse_coords_from_pose(self, pose):
        q = quaternion_from_euler(0, 0, pose.theta)
        return pose.x, pose.y, q