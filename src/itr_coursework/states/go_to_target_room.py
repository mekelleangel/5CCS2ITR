import rospy
import smach_ros
from move_base_msgs.msg import MoveBaseAction

from navigation import Navigator

class GoToTargetRoom(smach_ros.SimpleActionState):
    def __init__(self, navigator, timeout: float = 60.0):
        self.navigator = navigator
        super().__init__(
            "move_base",
            MoveBaseAction,
            goal_cb=self._goal_cb,
            input_keys=["target_room"],
            exec_timeout=rospy.Duration(timeout),
            server_wait_timeout=rospy.Duration(5.0),
        )

    def _goal_cb(self, userdata, default_goal):
        move_goal = self.navigator.create_move_goal(userdata.target_room)
        if move_goal is None:
            rospy.logerr(f"Invalid target room: {userdata.target_room}")
        return move_goal
