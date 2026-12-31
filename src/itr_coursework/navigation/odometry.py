import rospy
from tf.transformations import  euler_from_quaternion
from geometry_msgs.msg import Vector3
from nav_msgs.msg import Odometry

import math
from dataclasses import dataclass

from datatypes import Room


def angle_difference(alpha, beta):
    return math.atan2(
        math.sin(alpha - beta),
        math.cos(alpha - beta)
    )

class OdometryTracker:
    def __init__(self):
        self.x = 0.0
        self.y = 0.0
        self.yaw = 0.0
        self.linear_velocity = Vector3()
        self.angular_velocity = Vector3()
        self.odometry_subscriber = rospy.Subscriber(
            "/odom",
            Odometry,
            self.odom_callback
        )

    def odom_callback(self, msg):
        self.x = msg.pose.pose.position.x
        self.y = msg.pose.pose.position.y
        q = msg.pose.pose.orientation
        _, _, yaw = euler_from_quaternion(
            [q.x, q.y, q.z, q.w]
        )
        self.yaw = yaw
        self.linear_velocity = msg.twist.twist.linear
        self.angular_velocity = msg.twist.twist.angular

    @property
    def linear_speed(self):
        return math.sqrt(
            self.linear_velocity.x**2 +
            self.linear_velocity.y**2 +
            self.linear_velocity.z**2
        )

    @property
    def angular_speed(self):
        return math.sqrt(
            self.angular_velocity.x**2 +
            self.angular_velocity.y**2 +
            self.angular_velocity.z**2
        )


