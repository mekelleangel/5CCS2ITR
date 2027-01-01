"""
Handler for retrieving the timestamp from the most recent image of a target object
"""

import rospy
import threading
from subscribers import observation_subscriber

class RecentImageHandler:
    def __init__(self):
        self._event = threading.Event()
        self._lock = threading.Lock()
        self._target = None
        self._latest_stamp = None
        self._subscriber = observation_subscriber(self._observation_callback)

    def _observation_callback(self, msg):
        with self._lock:
            if self._target == msg.category:
                self._latest_stamp = msg.header.stamp
                self._event.set()

    def get_fresh_image_stamp(
        self, 
        object_name: str,
        min_stamp: rospy.Time, 
        timeout: float = 3.0
    ):
        with self._lock:
            self._target = object_name
            self._latest_stamp = None
            self._event.clear()

        try:
            deadline = rospy.Time.now() + rospy.Duration(timeout)
            while not rospy.is_shutdown() and rospy.Time.now() < deadline:
                if self._event.wait(timeout=0.1):
                    with self._lock:
                        if self._latest_stamp is not None and self._latest_stamp >= min_stamp:
                            return self._latest_stamp
                        self._event.clear()
            return None

        finally:
            with self._lock:
                self._target = None