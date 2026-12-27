import rospy
import threading

from itr_coursework.msg import PackingCall

class CallHandler:
    def __init__(self):
        self.owner_room = None
        self.received_call = threading.Event()
        rospy.Subscriber(
            "/packing/call",
            PackingCall,
            self.handle_call
        )

    def handle_call(self, msg):
        self.owner_room = msg.room
        self.received_call.set()