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
