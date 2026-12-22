import rospy
from std_msgs.msg import String
from geometry_msgs.msg import Twist


def speech_publisher(qs = 10):
    return rospy.Publisher(
        "/tts/phrase", 
        String,
        queue_size = qs
    )

def velocity_publisher(qs = 1):
    return rospy.Publisher(
        "/cmd_vel",
        Twist,
        queue_size = qs
    )
