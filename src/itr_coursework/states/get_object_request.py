import rospy
import smach
from geometry_msgs.msg import Pose2D
from itr_coursework import Memory
from itr_coursework.navigation import Map

class GetObjectRequest(smach.State):
    def __init__(self, memory: Memory, map: Map):
        smach.State.__init__(
            self,
            outcomes = ["received", "preempted"],
            output_keys = ["target_object", "target_pose"]
        )
        self.memory = memory
        self.map = map

    def execute(self, userdata):
        while not rospy.is_shutdown():
            if self.preempt_requested(): 
                self.service_preempt()
                return "preempted"

            if self.memory.find_object_event.wait(timeout=0.1):
                userdata.target_object = self.memory.requested_object

                if self.memory.remedy_observation:
                    userdata.target_pose = self.memory.remedy_observation.viewpoint

                else:
                    room = self.map.get_room("E")
                    userdata.target_pose = Pose2D(room.centre.x, room.centre.y)

                self.memory.find_object_event.clear()
                return "received"
            
        return "preempted"
