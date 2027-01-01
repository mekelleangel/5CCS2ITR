import rospy
import smach

from navigation import VelocityController

class AwaitCall(smach.State):
    def __init__(self, call_handler):
        smach.State.__init__(
            self,
            outcomes = ["received", "preempted"],
            output_keys = ["target_room"]
        )
        self.handler = call_handler
        self.controller = VelocityController()

    def execute(self, userdata):
        while not rospy.is_shutdown():
            if self.preempt_requested(): 
                self.service_preempt()
                return "preempted"

            self.controller.idle()
            if self.handler.received_call.wait(timeout=0.1):
                userdata.target_room = self.handler.owner_room
                self.handler.reset()
                return "received"
            
        return "preempted"
