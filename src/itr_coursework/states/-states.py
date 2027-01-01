import rospy
import actionlib
import smach

from src.publishers import velocity_publisher
from src.navigation import rotate, ROTATION_MAX, CMD_ZERO
from itr_coursework.msg import ApproachPersonAction, ApproachPersonGoal
from actionlib_msgs.msg import GoalStatus


class AwaitCallState(smach.State):
    def __init__(self, call_handler):
        smach.State.__init__(
            self,
            outcomes = ["received"],
            output_keys = ["owner_room"]
        )
        self.handler = call_handler
        self.publisher = velocity_publisher()

    def execute(self, userdata):
        while not rospy.is_shutdown():
            if self.preempt_requested(): 
                self.service_preempt()
                return "preempted"

            self.publisher.publish(CMD_ZERO)
            if self.handler.received_call.wait(timeout=0.1):
                userdata.owner_room = self.handler.owner_room
                return "received"
            
        return "preempted"


class ApproachPersonState(smach.State):
    def __init__(self):
        smach.State.__init__(
            self,
            outcomes = ["succeeded", "failed"],
        )
        self.client = actionlib.SimpleActionClient(
            "/approach_person", ApproachPersonAction
        )        

    """
    def execute(self, userdata):
        self.client.wait_for_server()
        self.client.send_goal(ApproachPersonGoal())
        self.client.wait_for_result()

        if self.client.get_state() == GoalStatus.SUCCEEDED:
            return "succeeded"
    """

    # add premption check
    def execute(self, userdata):
        self.client.send_goal(ApproachPersonGoal())

        while not rospy.is_shutdown():
            if self.preempt_requested():
                self.client.cancel_goal()
                self.service_preempt()
                return "preempted"

        if self.client.wait_for_result(rospy.Duration(0.1)):
            if self.client.get_state() == GoalStatus.SUCCEEDED:
                return "succeeded"
            return "failed"



class AwaitRequestState(smach.State):
    def __init__(self, request_handler):
        smach.State.__init__(
            self,
            outcomes = ["received"],
            output_keys = ["target_object", "target_viewpoint"]
        )
        self.handler = request_handler

    def execute(self, userdata):
        while not rospy.is_shutdown():
            if self.preempt_requested(): 
                self.service_preempt()
                return "preempted"

            self.handler.received_request.wait()
            userdata.target_object = self.handler.target_object
            userdata.target_pose = self.handler.target_pose
            return "received"
            
        return "preempted"

    


# ----------------------------------------------------------------------------


class SearchRoom(smach.State):
    def __init__(self):
        smach.State.__init__(
            self,
            outcomes=["inspecting", "cleared"],
            input_keys = ["rotation_count"],
            output_keys=["rotation_count"]
        )

    def execute(self, userdata):
        """rotate bot by 57 degrees"""
        if userdata.rotation_count < ROTATION_MAX:
            rotate()
            userdata.rotation_count += 1
            return "inspecting"

        userdata.rotation_count = 0
        return "cleared"







class CheckRequests(smach.State):
    def __init__(self, request_handler):
        smach.State.__init__(
            self,
            outcomes = ["has_request","no_request"],
            output_keys = ["request"]
        )
        self.handler = request_handler

    def execute(self, userdata):
        if self.handler.has_request:
            userdata.request = self.handler.next_request()
            return "has_request"
        return "no_request"





"""
class SearchItem(smach.State):
    def __init__(self):
        smach.State.__init__(
            self,
            outcomes = ["found"],
            input_keys = ["item"],
            output_keys = ["message"]
        )
        self.publisher = velocity_publisher()

    def execute(self, userdata):
        '''rotate until item found'''
        detector = YoloDetector(userdata.item)

        while not detector.found_target and not rospy.is_shutdown():
            self.publisher.publish(CMD_ROTATE)
            rate.sleep()
        
        self.publisher.publish(CMD_ZERO)
        userdata.message = f"{userdata.item} found in pantry"
        return "found"


class SearchPerson(smach.State):
    def __init__(self):
        smach.State.__init__(
            self,
            outcomes=["person", "missing"],
            input_keys = ["item", "delivery_room"],
            output_keys = ["message"]
        )
        self.publisher = velocity_publisher()

    def execute(self, userdata):
        '''
        rotate for 30 seconds. angular vel ensures
        will complete at least 2 full rotations
        '''
        detector = YoloDetector("person")
        start = rospy.Time.now()
        while (rospy.Time.now() - start).to_sec() < 30 and not rospy.is_shutdown():
            self.publisher.publish(CMD_ROTATE)

            if detector.found_target:
                self.publisher.publish(CMD_ZERO)
                userdata.message = f"I am delivering the requested {userdata.item}"
                return "person"
            
            rate.sleep()

        self.publisher.publish(CMD_ZERO)
        userdata.message = f"Nobody was available to collect the {userdata.item} in room {userdata.delivery_room}"
        return "missing"
"""