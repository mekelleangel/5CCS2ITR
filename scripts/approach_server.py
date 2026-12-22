"""
Node
Gotta be laucnhed by launch file
"""

import rospy
import actionlib

# gotta build some shit and python auto-generates these
from itr_coursework.msg import (
    ApproachAction,
    ApproachResult,
    ApproachFeedback
)


class ApproachPersonServer:
    def __init__(self):
        rospy.init_node("approach_person_node")
        self.server = actionlib.SimpleActionServer(
            '/approach_person',
            ApproachAction,
            execute_cb=self.execute,
            auto_start=False
        )
        self.server.start()
        rospy.loginfo("Approach person action server started")

    def execute(self, goal):
        result = ApproachResult()
        feedback = ApproachFeedback()

        rospy.loginfo("Received approach person goal")

        # Implement person searching and approaching behaviour

        # Example feedback
        feedback.distance = 2.0
        feedback.bearing = 0.3

        self.server.publish_feedback(feedback)

        # Once the task is complete:
        result.success = True
        result.distance = 0.75
        result.last_seen = rospy.Time.now()

        self.server.set_succeeded(result)