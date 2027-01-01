
import rospy
import smach_ros
from itr_coursework.srv import Collect, CollectRequest

from handlers import RecentImageHandler

class CollectObject(smach_ros.ServiceState):
    def __init__(self, handler: RecentImageHandler):
        self.handler = handler
        super().__init__(
            "/packing/collect",
            Collect,
            request_cb=self._request_cb,
            response_cb=self._response_cb,
            input_keys=["target_object"],
            server_wait_timeout=rospy.Duration(5.0)
        )

    def _request_cb(self, userdata, request):
        stamp = userdata.object_seen_stamp or self.handler.get_fresh_image_stamp(
            userdata.target_object, rospy.Time.now()
        )
        if stamp is None:
            rospy.logwarn(
                f"Could not get a recent image of {userdata.target_object} "
                "within the timeout period."
            )
            return None
        
        req = CollectRequest()
        req.object_name = userdata.target_object
        req.stamp = stamp
        return req