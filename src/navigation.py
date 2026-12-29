import rospy
import tf2_ros as tf2
from move_base_msgs.msg import MoveBaseGoal
from tf.transformations import quaternion_from_euler, euler_from_quaternion
from geometry_msgs.msg import Twist, Pose2D, Vector3
from nav_msgs.msg import Odometry
from publishers import velocity_publisher

from dataclasses import dataclass
from src import Room

# --- CONSTANTS ------------------------------------------------------------------------

CMD_ZERO = Twist() # 0 velocity command
CMD_STOP = Twist() #* remove one

CMD_ROTATE = Twist()
CMD_ROTATE.linear.x = 0.0
CMD_ROTATE.angular.z = 0.5 # turning at 0.5 rad/sec...

ROTATION_TIME = 2 # ...means will rotate 1 radian (57.30 deg) in 2 secs...
ROTATION_MAX = 7 # ...and hence need to turn 7 time to view whole room + allowance


# --- FUNCTIONS ------------------------------------------------------------------------


"""
#* Coord in room can be True for more than one Room (doorways, open-plan areas). Decide your tie-breaker up front (first match, smallest area, or hysteresis so it doesn't flicker on a boundary).
#* Make sure (x, y) is in the same coordinate frame as your Room bounds (usually map, not odom—odom drifts).

"""

class Map:
    def __init__(self):
        self._roomA = Room("A", [10, 20], [10,20]) #* add coordinates
        self._roomB = Room("B", [10, 20], [10,20])
        self._roomC = Room("C", [10, 20], [10,20])
        self._roomD = Room("D", [10, 20], [10,20])
        self._roomE = Room("E", [10, 20], [10,20])
        self._roomF = Room("F", [10, 20], [10,20])

    @property
    def rooms(self): return [
        self._roomA, self._roomB, self._roomC, 
        self._roomD, self._roomE, self._roomF,
    ]

    def get_room(self, name):
        for room in self.rooms:
            if room.name == name:
                return room
        return "" #* some kinda error if room can't be found

    def orient(self, coords):
        """Figure out where in the map you are using coordinates"""
        for room in self.rooms:
            if coords in room:
                return room.name
        return "" #* some kinda error if room can't be found


class Navigator:
    def __init__(self, map):
        self.map = map

    def create_move_goal(self, target):
        match target:
            case str(): x, y, q = self._get_coordinates_from_name(target)
            case Pose2D(): x, y, q = self._get_coordinates_from_pose(target)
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
    

    def _get_coordinates_from_name(self, room_name):
        room = self.map.get_room(room_name)
        x, y = room.centre
        q = quaternion_from_euler(0, 0, 90)

        return x, y, q


    def _get_coordinates_from_pose(self, pose):
        q = quaternion_from_euler(0, 0, pose.theta) #* what yaw should it have? facing the door?
        return pose.x, pose.y, q


# move to memory?
def get_pose_at(timestamp):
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
    

def rotate():
    """
    rotate bot by 1 radian (57 degrees)
    sends command then waits for rotation to complete
    before sending stop cmd
    """
    publisher = velocity_publisher()
    start = rospy.Time.now()
    rate = rospy.Rate(10)

    while ((rospy.Time.now() - start).to_sec() < ROTATION_TIME
           and not rospy.is_shutdown()):
        publisher.publish(CMD_ROTATE)
        rate.sleep()

    publisher.publish(CMD_ZERO)
    rate.sleep()

    return True


import math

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


def angle_difference(alpha, beta):
    return math.atan2(
        math.sin(alpha - beta),
        math.cos(alpha - beta)
    )