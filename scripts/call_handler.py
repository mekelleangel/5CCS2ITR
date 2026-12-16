import rospy
from queue import Queue

from itr_coursework.msg import PackingCall

class CallHandler:
    def __init__(self):
        self.owner_room = None
        rospy.Subscriber(
            "/packing/call",
            PackingCall,
            self.callback
        )

    @property
    def has_call(self):
        return self.owner_room is not None

    def callback(self, call):
        self.owner_room = call.room