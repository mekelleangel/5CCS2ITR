import rospy
import threading

from itr_coursework.msg import PackingRequest

class RequestHandler:
    def __init__(self):
        self.target_object = ""
        self.target_viewpoint = None
        self.received_request = threading.Event()
        rospy.Subscriber(
            "/packing/request",
            PackingRequest,
            self.handle_request
        )

    def handle_request(self, msg):
        self.target_object = msg.target_object
        self.target_viewpoint = msg.target_object
        self.received_request.set()