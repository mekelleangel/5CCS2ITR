import rospy
import smach_ros
from itr_coursework.srv import Meet, MeetRequest

from itr_coursework.navigation import pose_utils
from itr_coursework import Memory

class MeetPerson(smach_ros.ServiceState):

    def __init__(self, memory: Memory):
        self.memory = memory
        super().__init__(
            "/packing/meet",
            Meet,
            request_cb=self._request_cb,
            response_cb=self._response_cb,
            input_keys=["simulation", "person_seen_stamp", "person_distance"],
            output_keys=["owner_pose"],
            server_wait_timeout=rospy.Duration(5.0)
        )

    def _request_cb(self, userdata, request):
        req = MeetRequest()
        req.stamp = userdata.person_seen_stamp
        return req

    def _response_cb(self, userdata, response):
        if not response.accepted:
            return "aborted"
        
        if userdata.simulation == True:
            try:
                userdata.owner_pose = pose_utils.add_distance_to_pose(
                    self.memory.get_pose_at_time(userdata.person_seen_stamp),
                    userdata.person_distance
                )
            except RuntimeError as e:
                rospy.logerr(str(e))
                return "aborted"
                
