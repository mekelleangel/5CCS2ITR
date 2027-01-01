import rospy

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