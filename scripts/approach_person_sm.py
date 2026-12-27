import rospy
import smach
import smach_ros
import actionlib

from move_base_msgs.msg import MoveBaseAction
from geometry_msgs.msg import Twist

# gotta build some shit and python auto-generates these
from itr_coursework.msg import (
    YOLODetection,
    ApproachAction,
    ApproachResult,
    ApproachFeedback
)
from src.navigation import CMD_ZERO, CMD_ROTATE, ROTATION_TIME
from src.actions import rotate



# returns false when person detected to stop rotation
def detection_callback(userdata, msg):
    """takes in detections for an image and looks for people"""
    for detection in msg.detections:
        if detection.category.lower() == "person":
            rospy.loginfo("person spotted. stopping rotation")
            return False
    return True


def build_approach_person_state_machine():
    sm = smach.StateMachine(
        outcomes = ["reached_person", "person_not_found", "failed"]
    )

    with sm:

        search_cc = smach.Concurrence(
            outcomes=["found", "not_found", "preempted"],
            default_outcome="not_found",
            outcome_map={
                "found": {"WATCH_FOR_PERSON": "invalid"},
                "not_found": {"ROTATE": "succeeded"},
            },
            # Stop other child if one finishes
            child_termination_cb=lambda outcome_map: True,
        )

        with search_cc:
            # make custom .action to rotate bot?
            smach.Concurrence.add(
                "ROTATE",
                smach_ros.SimpleActionState(
                    "move_base",
                    MoveBaseAction,
                    goal = rotate
                ),
            )

            smach.Concurrence.add(
                "WATCH_FOR_PERSON",
                smach_ros.MonitorState(
                    "/camera/image/detections",
                    YOLODetection,
                    detection_callback
                )
            )

        smach.StateMachine.add(
            "SEARCH_PERSON",
            search_cc,
            transitions = {
                "found": "APPROACH_PERSON",
                "not_found": "person_not_found",
                "preempted": "failed"
            }
        )

        smach.StateMachine.add(
            "APPROACH_PERSON",
            smach_ros.SimpleActionState(
                "/approach_person",
                ApproachAction,
                result_slots = ["success", "distance", "last_seen"],
            ),
            transitions = {
                "found": "APPROACH_PERSON",
                "not_found": "person_not_found",
                "preempted": "failed"
            }
        )