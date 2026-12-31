import rospy
import tf2_ros as tf2
from tf.transformations import euler_from_quaternion
from geometry_msgs.msg import Pose2D

# move to memory?
def get_pose_at_time(timestamp):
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


requestable_items = [] #* for now, remeber to dump