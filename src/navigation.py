import rospy
import tf2_ros as tf2
from move_base_msgs.msg import MoveBaseGoal
from tf.transformations import quaternion_from_euler, euler_from_quaternion
from geometry_msgs.msg import Twist, Pose2D
from publishers import velocity_publisher

from dataclasses import dataclass
from src import Room

# --- CONSTANTS ------------------------------------------------------------------------

CMD_ZERO = Twist() # 0 velocity command

CMD_ROTATE = Twist()
CMD_ROTATE.linear.x = 0.0
CMD_ROTATE.angular.z = 0.5 # turning at 0.5 rad/sec...

ROTATION_TIME = 2 # ...means will rotate 1 radian (57.30 deg) in 2 secs...
ROTATION_MAX = 7 # ...and hence need to turn 7 time to view whole room + allowance

#* set these coords
ROOMS = [
    Room("A", [10, 10], [10,10]),
    Room("B", [10, 10], [10,10]),
    Room("C", [10, 10], [10,10]),
    Room("D", [10, 10], [10,10]),
    Room("E", [10, 10], [10,10]),
    Room("F", [10, 10], [10,10]),
]

# --- FUNCTIONS ------------------------------------------------------------------------


"""
#* Coord in room can be True for more than one Room (doorways, open-plan areas). Decide your tie-breaker up front (first match, smallest area, or hysteresis so it doesn't flicker on a boundary).
#* Make sure (x, y) is in the same coordinate frame as your Room bounds (usually map, not odom—odom drifts).

"""

class Navigator:
    def __init__(self):
        self.map = [
            Room("A", [10, 10], [10,10]),
            Room("B", [10, 10], [10,10]),
            Room("C", [10, 10], [10,10]),
            Room("D", [10, 10], [10,10]),
            Room("E", [10, 10], [10,10]),
            Room("F", [10, 10], [10,10]),
        ]

    def get_room(self, name):
        for room in self.map:
            if room.name == name:
                return room

    
    def get_pose_at(self, timestamp):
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

    def get_room_at(self, coords):
        for room in self.map:
            if coords in room:
                return room.name

    def orient(self, pose=None):
        '''
        get a Pose2D type and calculate which room robot is in
        Pose2D has attributes Pose2D.x Pose2D.y Pose2D.theta
        '''
        if pose is None: 
            pose = self.get_pose()
        for room in ROOMS:
            if pose in room:
                return room.name
            
        return "" #* some kinda error if room can't be found


    def create_move_goal(self, room_name):
        room = self.get_room(room_name)
        x, y = room.centre
        q = quaternion_from_euler(0, 0, 90) #* what yaw should it have?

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
