from geometry_msgs.msg import Pose2D
import math

def add_distance_to_pose(pose: Pose2D, distance: float, bearing: float = 0.0):
    """Return a new Pose2D offset by distance along pose.theta + bearing"""
    heading = pose.theta + bearing
    return Pose2D(
        x = pose.x + distance * math.cos(heading),
        y = pose.y + distance * math.sin(heading),
        theta = pose.theta
    )

def angle_difference(alpha, beta):
    return math.atan2(
        math.sin(alpha - beta),
        math.cos(alpha - beta)
    )

#*
def quaternion_to_yaw(quaternion): pass
def yaw_to_quaternion(yaw): pass
def normalize_angle(angle): pass
def distance_between_poses(pose_a, pose_b): pass
def transform_to_pose(transform): pass