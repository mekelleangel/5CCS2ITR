import rospy
import tf2_ros as tf2
from move_base_msgs.msg import MoveBaseGoal
from tf.transformations import quaternion_from_euler, euler_from_quaternion
from geometry_msgs.msg import Twist, Pose2D
from publishers import velocity_publisher

from dataclasses import dataclass

# --- CONSTANTS ------------------------------------------------------------------------

CMD_ZERO = Twist() # 0 velocity command

CMD_ROTATE = Twist()
CMD_ROTATE.linear.x = 0.0
CMD_ROTATE.angular.z = 0.5 # turning at 0.5 rad/sec...

ROTATION_TIME = 2 # ...means will rotate 1 radian (57.30 deg) in 2 secs...
ROTATION_MAX = 7 # ...and hence need to turn 7 time to view whole room + allowance

ROOM_COORDS = {
    "A": {"x": 0-10, "y": 0-5}
}

@dataclass
class RoomCoordinates: pass

"""
Range is a type with a method range that returns all numbers from min to max
to 1dp
x = Range(0, 10)
x = [0.1, 0.2, ..., 9.8, 9.9, 10]

Abstract class ROOM: String name, Range x, Range y, centre
instantiated by room

for room in rooms:
    if pose.x in room.x and pose.y in room.y: return A

for room in rooms:
    if pose.x within room.x.range and pose.y within room.y.range: return A

class Coords:
    self.min
    self.max
    
    @property
    def range(self): 
        
"""
class Interval:
    def __init__(self, lower, upper):
        self.lower = lower
        self.upper = upper

    def __contains__(self, value):
        return self.lower <= value <= self.upper

class Room:
    def __init__(self, name, x, y):
        self.name = name
        self.x = x
        self.y = y

x = Interval(1, 5)
y = Interval(3, 9)
room = Room("A", x, y)

if 4 in room.x: print (4)

# --- CONSTANTS ------------------------------------------------------------------------

def orient(pose):
    '''
    get a Pose2D type and calculate which room robot is in
    Pose2D has attributes Pose2D.x Pose2D.y Pose2D.theta
    '''
    if pose.x in room.x.range: return ""
    return ""


def get_pose(target_frame="map", source_frame="base_footprint", 
        stamp=rospy.Time.now(), duration=1):
    try:
        transform = tf2.Buffer().lookup_transform(
            target_frame,
            source_frame,
            stamp,
            rospy.Duration(duration)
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


def coords(location): #*
    """go to centre of rooms for yolo"""
    if location.lower() == "pantry":
        return [2.0, 8.0, 0.0]
    if location.lower() == "lobby":
        return [6.0, 3.3, 0.0]
    if location.lower() == "front_desk":
        return [2.0, 3.0, 0.0]
    if location.lower() == "b":
        return [6.0, 8.0, 0.0]
    if location.lower() == "c":
        return [10.5, 8.0, 0.0]
    if location.lower() == "f":
        return [10.4, 2.6, 0.0]
    return [6.0, 3.3, 0.0] #go back to lobby if all fails


def create_move_goal(location):
    x, y, yaw = coords(location)
    q = quaternion_from_euler(0, 0, yaw)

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
