import rospy
import actionlib

from geometry_msgs.msg import Twist

# gotta build some shit and python auto-generates these
from itr_coursework.msg import (
    ApproachAction,
    ApproachResult,
    ApproachFeedback
)
from src.navigation import CMD_ZERO, CMD_ROTATE, ROTATION_TIME


class ApproachPersonServer:
    def __init__(self):
        self.stop_distance = 0.75       # metres
        self.lost_timeout = 1.5         # seconds before aborting if object dissapears
        self.latest_distance = None
        self.latest_bearing = None
        self.last_seen = rospy.Time(0)
        # add subscriber to detection/bearing topic that uses detection_callback
        self.velocity_publisher = rospy.Publisher(
            "/cmd_vel",
            Twist,
            queue_size = 1
        )
        self.server = actionlib.SimpleActionServer(
            '/approach_person',
            ApproachAction,
            execute_cb=self.execute,
            auto_start=False
        )
        self.server.start()
        rospy.loginfo("Approach person action server started")

    def detection_callback(self, msg):
        # when person found, stop rotating and start moving towards them
        # via create move goal
        self.latest_distance = msg.distance
        self.latest_bearing = msg.bearing
        self.last_seen = rospy.Time.now()


    def execute(self, goal):
        rospy.loginfo("Received approach person goal")

        rate = rospy.rate(10)

        try:
            while not rospy.is_shutdown:
                if self.server.is_preempt_requested():
                    self.server.set_preempted(
                        ApproachResult(
                            success=False,
                            distance=self.latest_distance or -1.0,
                            last_seen=self.last_seen,
                        )
                    )
                    return

                # check if we havent seen the target recently
                if (rospy.Time.now() - self.last_seen).to_sec() > self.lost_timeout:
                    rospy.logwarn("Lost sight of target during approach.")
                    self.server.set_aborted(
                        ApproachResult(
                            success=False,
                            distance=self.latest_distance or -1.0,
                            last_seen=self.last_seen,
                        )
                    )
                    return

                dist = self.latest_distance
                bearing = self.latest_bearing

                # Publish live feedback
                self.server.publish_feedback(
                    ApproachFeedback(distance=dist, bearing=bearing)
                )

                # Check if we've arrived
                if dist <= self.stop_distance:
                    self.server.set_succeeded(
                        ApproachResult(
                            success=True,
                            distance=dist,
                            last_seen=self.last_seen,
                        )
                    )
                    return

                # turn on the spot until yolo detects a person
                self.velocity_publisher.publish(CMD_ROTATE)

                # Proportional steering + forward drive
                twist = Twist()
                twist.angular.z = max(-0.6, min(0.6, 1.2 * bearing))
                # Slow down if not facing the object yet, or as we get close
                if abs(bearing) < 0.4:
                    twist.linear.x = max(0.08, min(0.25, 0.4 * (dist - self.stop_distance)))
                self.velocity_publisher.publish(twist)

                rate.sleep()
        finally:
            # publish location of person so MemoryNode can store it
            self.velocity_publisher.publish(CMD_ZERO)

if __name__ == "__main__":
    rospy.init_node("approach_server")
    ApproachServer()
    rospy.spin()