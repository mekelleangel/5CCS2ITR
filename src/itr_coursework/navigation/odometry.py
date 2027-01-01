import rospy
from tf.transformations import  euler_from_quaternion
from geometry_msgs.msg import Vector3
from nav_msgs.msg import Odometry

import math
import threading


def angle_difference(alpha, beta):
    return math.atan2(
        math.sin(alpha - beta),
        math.cos(alpha - beta)
    )

class OdometryTracker:
    def __init__(self, timeout: float = 5.0):
        self._lock = threading.RLock()
        self.x = 0.0
        self.y = 0.0
        self.yaw = 0.0
        self.linear_velocity = Vector3()
        self.angular_velocity = Vector3()

        initial_msg = rospy.wait_for_message("/odom", Odometry, timeout=timeout)
        self._odom_callback(initial_msg)

        self.odometry_subscriber = rospy.Subscriber(
            "/odom",
            Odometry,
            self._odom_callback,
            queue_size = 1
        )

    def _odom_callback(self, msg):
        q = msg.pose.pose.orientation
        _, _, yaw = euler_from_quaternion(
            [q.x, q.y, q.z, q.w]
        )
        with self._lock: #* lock while we update shared variables
            self.x = msg.pose.pose.position.x
            self.y = msg.pose.pose.position.y
            self.yaw = yaw
            self.linear_velocity = msg.twist.twist.linear
            self.angular_velocity = msg.twist.twist.angular


    @property
    def pose(self):
        with self._lock:
            return self.x, self.y, self.yaw

    @property
    def linear_speed(self):
        with self._lock:
            v = self.linear_velocity
            return math.hypot(v.x, v.y, v.z)

    @property
    def angular_speed(self):
        with self._lock:
            w = self.angular_velocity
            return math.hypot(w.x, w.y, w.z)

    @property
    def stopped(self):
        with self._lock:
            return self.linear_speed < 0.01 and self.angular_speed < 0.02

    @property
    def fully_rotated(self):
        pass

