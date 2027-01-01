import rospy
import smach

from navigation import VelocityController
from geometry_msgs.msg import Pose2D

class AwaitCall(smach.State):
    def __init__(self, call_handler, controller: VelocityController):
        smach.State.__init__(
            self,
            outcomes = ["received", "preempted"],
            output_keys = ["target_pose"]
        )
        self.handler = call_handler
        self.controller = controller

    def execute(self, userdata):
        while not rospy.is_shutdown():
            if self.preempt_requested(): 
                self.service_preempt()
                return "preempted"

            self.controller.idle()
            if self.handler.received_call.wait(timeout=0.1):
                room = self.map.get_room(self.handler.owner_room)
                userdata.target_pose = Pose2D(room.x, room.y)
                self.handler.reset()
                return "received"
            
        return "preempted"
