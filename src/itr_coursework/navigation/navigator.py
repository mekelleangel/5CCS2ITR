"""
Moves robot between rooms and stored viewpoints
"""

import rospy
import math
from move_base_msgs.msg import MoveBaseGoal
from tf.transformations import quaternion_from_euler
from geometry_msgs.msg import Pose2D

from .map import Map

class Navigator:
    def __init__(self, map: Map):
        self.map = map

    def create_move_goal(self, target):
        """Create move goal to a given room or viewpoint"""
        match target:
            case str(): 
                room = self.map.get_room(target)
                x = room.centre.x
                y = room.centre.y
                qx, qy, qz, qw = 0, 0, 0, 1.0

            case Pose2D(): 
                x = target.x
                y = target.y
                qx, qy, qz, qw = quaternion_from_euler(0, 0, target.theta)

            case _: 
                return None

        goal = MoveBaseGoal()
        goal.target_pose.header.frame_id = "map"
        goal.target_pose.header.stamp = rospy.Time.now()

        goal.target_pose.pose.position.x = x
        goal.target_pose.pose.position.y = y
        goal.target_pose.pose.orientation.x = qx
        goal.target_pose.pose.orientation.y = qy
        goal.target_pose.pose.orientation.z = qz
        goal.target_pose.pose.orientation.w = qw
        

        return goal