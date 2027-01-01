import rospy
import smach_ros
from move_base_msgs.msg import MoveBaseAction
from actionlib_msgs.msg import GoalStatus

from navigation import Navigator, VelocityController

class GoToTargetPose(smach_ros.SimpleActionState):
    def __init__(
        self, 
        navigator: Navigator,
        controller: VelocityController, 
        timeout: float = 60.0
    ):
        self.navigator = navigator
        self.controller = controller
        super().__init__(
            "move_base",
            MoveBaseAction,
            goal_cb=self._goal_cb,
            result_cb=self._result_cb,
            input_keys=["target_pose"],
            exec_timeout=rospy.Duration(timeout),
            server_wait_timeout=rospy.Duration(5.0),
        )

    def _goal_cb(self, userdata, default_goal):
        return self.navigator.create_move_goal(userdata.target_pose)

    def _result_cb(self, userdata, status, result):
        self.controller.stop() # insures we are stationary before moving to other states
        if status == GoalStatus.SUCCEEDED:
            return "succeeded"
        return "aborted"
