import rospy
import smach_ros
from itr_coursework.srv import Collect, CollectRequest

from itr_coursework.navigation import pose_utils
from itr_coursework import Memory

class CollectObject(smach_ros.ServiceState):
    """
    #* must do this while stationary
    """

    def __init__(self, memory: Memory):
        self.memory = memory
        super().__init__(
            "/packing/collect",
            Collect,
            request_cb=self._request_cb,
            response_cb=self._response_cb,
            input_keys=["target_object", "object_seen_stamp"],
            server_wait_timeout=rospy.Duration(5.0)
        )

    def _request_cb(self, userdata, request):
        req = CollectRequest()
        req.object_name = userdata.target_object
        req.stamp = userdata.object_seen_stamp
        return req