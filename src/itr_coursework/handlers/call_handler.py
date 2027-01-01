import threading

from subscribers import packing_call_subscriber

class CallHandler:
    def __init__(self):
        self.owner_room = None
        self.received_call = threading.Event()
        self.subscriber = packing_call_subscriber(
            self.handle_call
        )

    def handle_call(self, msg):
        self.owner_room = msg.room
        self.received_call.set()

    def reset(self):
        self.owner_room = None
        self.received_call.clear()