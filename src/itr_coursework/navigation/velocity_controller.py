"""
Publishes velocity commands- used inside /approach_person.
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
        self.rate = rospy.Rate(10)
        self.publisher = rospy.Publisher(
            "/cmd_vel",
            Twist,
            queue_size = 1
        )

    def drive(self, linear_x: float = 0.0, angular_z: float = 0.0):
        """Publish a velocity command"""
        cmd = Twist()
        cmd.linear.x = clamp(linear_x, self.max_linear_speed)
        cmd.angular.z = clamp(angular_z, self.max_angular_speed)
        self.publisher.publish(cmd)

    def stop(self):
        """Publish a zero velocity command until robot stops"""
        now = rospy.Time.now()
        deadline = now + rospy.Duration(1)
        timeout = now + rospy.Duration(5)
        warned = False

        while not rospy.is_shutdown() and not self.odom.stopped:
            match rospy.Time.now():
                case now if now > timeout:
                    self.drive(0.0, 0.0)
                    rospy.logerr(f"Robot failed to stop within 5s! Aborting stop loop.")
                    return

                case now if now > deadline and not warned:
                    rospy.logwarn(f"Robot not stopped within 1s; continuing...")
                    warned = True

            self.drive(0.0, 0.0)
            self.rate.sleep()

        self.drive(0.0, 0.0)


            
    def rotate(self, angular: float = 0.5):
        """Rotate the robot in place"""
        self.drive(angular_z = angular)

    def approach(self, distance: float = 0.0, bearing: float = 0.0):
        """Calculate and publish a bounded movement command"""
