"""
Publishes velocity command
"""


import rospy
from move_base_msgs.msg import MoveBaseGoal
from tf.transformations import quaternion_from_euler
from geometry_msgs.msg import Pose2D, Vector3, Twist

from .odometry import OdometryTracker

def clamp(val: float, limit: float):
    return max(-limit, min(val, limit))

class VelocityController:
    def __init__(self, max_linear: float = 0.5, max_angular: float = 1.0):
        self.max_linear_speed = abs(max_linear)
        self.max_angular_speed = abs(max_angular)
        self.odom = OdometryTracker()
        self.publisher = rospy.Publisher(
            "/cmd_vel",
            Twist,
            queue_size = 1
        )

    def publish(self, linear_x: float = 0.0, angular_z: float = 0.0):
        """Publish a velocity command"""
        cmd = Twist()
        cmd.linear.x = clamp(linear_x, self.max_linear_speed)
        cmd.angular.z = clamp(angular_z, self.max_angular_speed)
        self.publisher.publish(cmd)

    def stop(self):
        """Publish a zero velocity command to stop the robot
        #* Make sure move_base is canceled before calling stop(), or use twist_mux so move_base doesn't fight your zero commands (move base has priorty I bleieve)
        """
        self.publish(0.0, 0.0)

    def rotate(self, angular: float = 0.5):
        """Rotate the robot in place"""
        self.publish(angular_z = angular)

    def approach(self, distance: float = 0.0, bearing: float = 0.0):
        """Calculate and publish a bounded movement command"""
