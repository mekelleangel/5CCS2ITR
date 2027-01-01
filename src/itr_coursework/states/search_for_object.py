import rospy
import smach

import math

from handlers import RecentImageHandler
from navigation import VelocityController
from navigation.pose_utils import angle_difference


class SearchForObject(smach.State):
    def __init__(self, handler: RecentImageHandler, controller: VelocityController):
        smach.State.__init__(
            self,
            outcomes = ["found", "failed", "preempted"],
            input_keys = ["target_object"],
            output_keys = ["object_seen_stamp"]
        )
        self.handler = handler
        self.controller = controller

    def execute(self, userdata): #* realistically this should be the thing getting us to centre of the room
        previous_yaw = self.controller.odom.yaw
        rotation = 0.0
        target_angle = 2.0 * math.pi + 0.3  # Full 360° plus a small overlap margin
        search_start = rospy.Time.now()

        while not rospy.is_shutdown():
            if self.preempt_requested(): 
                self.controller.stop()
                self.service_preempt()
                return "preempted"

            self.controller.rotate()

            # Check if a fresh observation of target_object has arrived
            stamp = self.handler.get_fresh_image_stamp(
                userdata.target_object, search_start, timeout=0.1
            )
            if stamp is not None:
                self.controller.stop()
                userdata.object_seen_stamp = stamp
                return "found"

            # update rotation based on change in yaw
            current_yaw = self.controller.odom.yaw
            rotation += abs(angle_difference(current_yaw, previous_yaw))
            previous_yaw = current_yaw

            # If we've completed a full rotation, stop and return "failed"
            if rotation >= target_angle:
                self.controller.stop()
                return "failed"

        self.controller.stop()
        return "preempted"