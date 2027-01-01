"""
Handler for retrieving the timestamp from the most recent image of a target object
"""

import rospy
import threading
from subscribers import observation_subscriber

class RecentImageHandler:
    def __init__(self):
        self._lock = threading.Lock()
        self._target = None
        self._latest_stamp = None
        self._last_seen_by_category = {}
        self.target_found = threading.Event()
        self._subscriber = observation_subscriber(self._observation_callback)

    def _observation_callback(self, msg):
        with self._lock:
            self._last_seen_by_category[msg.category] = msg.header.stamp
            if self._target == msg.category:
                self._latest_stamp = msg.header.stamp
                self.target_found.set()

    def get_fresh_image_stamp(
        self, 
        object_name: str,
        min_stamp: rospy.Time, 
        timeout: float = 3.0
    ):
        with self._lock:
            self._target = object_name
            self._latest_stamp = None
            self.target_found.clear()

        try:
            deadline = rospy.Time.now() + rospy.Duration(timeout)
            while not rospy.is_shutdown() and rospy.Time.now() < deadline:
                if self.target_found.wait(timeout=0.1):
                    with self._lock:
                        if self._latest_stamp is not None and self._latest_stamp >= min_stamp:
                            return self._latest_stamp
                        self.target_found.clear()
            return None

        finally:
            with self._lock:
                self._target = None

    def has_recent_detection(self, object_name: str, max_age: float = 0.5):
        with self._lock:
            stamp = self._last_seen_by_category.get(object_name)
            if stamp is None:
                return False

            return (rospy.Time.now() - stamp) <= rospy.Duration(max_age)