import rospy
import smach_ros
from actionlib_msgs.msg import GoalStatus
from itr_coursework.msg import ApproachAction, ApproachGoal

class ApproachPerson(smach_ros.SimpleActionState):
    def __init__(self, timeout: float = 30.0):
        super().__init__(
            "/approach_person",
            ApproachAction,
            goal_cb=self._goal_cb,
            result_cb=self._result_cb,
            output_keys=["final_distance", "person_seen_stamp"],
            exec_timeout=rospy.Duration(timeout),
            server_wait_timeout=rospy.Duration(5.0),
        )

    def _goal_cb(self, userdata, default_goal):
        return ApproachGoal()
    
    def _result_cb(self, userdata, status, result):
        if status == GoalStatus.SUCCEEDED and result.success:
            userdata.person_seen_stamp = result.last_seen
            userdata.person_distance = result.distance #* use this to calc owner position then save as userdata.owner_pose or something
            return "succeeded"
        return "aborted"