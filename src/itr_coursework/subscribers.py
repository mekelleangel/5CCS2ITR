import rospy

from sensor_msgs.msg import Image
from itr_coursework.msg import PackingCall, Observation

def packing_call_subscriber(callback):
    return rospy.Subscriber(
        "/packing/call",
        PackingCall,
        callback
    )

def observation_subscriber(callback):
    return rospy.Subscriber(
        "/packing/observations",
        Observation,
        callback
    )

def camera_subscriber(callback):
    return rospy.Subscriber(
        "/camera/image",
        Image,
        callback,
        queue_size = 1,
        buff_size = 2**24
    )