import rospy
import actionlib

from geometry_msgs.msg import Twist

# gotta build some shit and python auto-generates these
from itr_coursework.msg import (
    ApproachAction,
    ApproachResult,
    ApproachFeedback,
    ImageDetections
)
from itr_coursework.srv import Meet

from src.navigation import CMD_ZERO, CMD_ROTATE, CMD_STOP, ROTATION_TIME
from src.publishers import velocity_publisher


class ApproachPersonServer:
    def __init__(self):
        self.stop_distance = 0.75       # metres
        self.lost_timeout = 1.5         # seconds before aborting if object dissapears
        self.latest_distance = float()
        self.latest_bearing = float()
        self.last_seen = rospy.Time(0)

        self.latest_image_header = None
        self._person_visible = False
        self.velocity_publisher = velocity_publisher

        self.detection_subscriber = rospy.Subscriber(
            "/camera/image/detections",
            ImageDetections,
            self.detection_callback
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
        self._person_visible = any(
            detection.category.lower() == "person"
            for detection in msg.detections
        )
        self.latest_image_header = msg.image.header

    def odom_callback(self, msg):
        pass

    def execute(self, goal):
        try:
            while not rospy.is_shutdown():

                # search by turning until the person is visible or we do full rotation
                while not self.person_visible:
                    if self.preempted() or rospy.is_shutdown:
                        return

                    if self.full_rotation_completed:
                        self.stop_robot()
                        self.server.set_preempted(
                            ApproachResult(
                                success = False,
                                distance = self.latest_distance, #*
                                last_seen = self.last_seen, #*
                            )
                        )
                        return

                    self.rotate_robot()
                    self.publish_feedback()
                    rospy.sleep(0.1)

                # appraoch person while the person is in view
                while self.person_visible:
                    if self.preempted() or rospy.is_shutdown:
                        return

                    if 0.5 <= self.latest_distance <= 1:
                        self.stop_robot()
                        stamp = self.latest_image_header.stamp
                        self.meet_person(stamp) # call /packing/meet with the timestamp of the fresh image of the person
                        self.publish_person_location() # for MemoryNode to store
                        self.server.set_succeeded(
                            ApproachResult(
                                success = True,
                                distance = self.latest_distance, #*
                                last_seen = self.last_seen, #*
                            )
                        )
                        return

                    self.move_towards_person(self.latest_distance)
                    self.publish_feedback()
                    rospy.sleep(0.1)

                # if we reach here, the person in view was lost, so loop back to the top

        finally:
            self.stop_robot()




    def search_for_person(self):
        """
        turn on the spot and search with yolo until person is in view- use simultaneious thingy?
        if done simultaneous rotation and person not in view, ends in failure"""

        # search by turning until person in view or done a full rotation
        # if done full rotation, action ends in failure
        # Drive towards person until 0.5 m - 1.0 m in front of them
        # if the person leaves view as we drive, go back to searching
        # Stop robot

        """
        save starting bearing

        while not rospy.is_shutdown():
            if self.server.is_preempt_requested():
                self.stop_robot()
                return False

            while not self.person_visible: #detection callback will update this variable to true if 'person' in msg.detections and false if not
                self.velocity_publisher.publish(CMD_ROTATE)
                if rotation = full: 
                    return ApproachResult(success = False, ...)

            while self.person_visible:
                drive towards them until stoping distance
                stop robot
                publish person's location for MemoryNode to store
                call /packing/meet with the timestamp of a fresh image of the person
                return ApproachResult(success = True, ...)
            # we get here if setection callback makes person_visible false, and hence we loop back up to
            # the top, and go back to searching
        
        """
        rate = rospy.Rate(10)

        while not rospy.is_shutdown():
            if self.server.is_preempt_requested():
                self.stop_robot()
                return False

            if self.person_visible:
                self.stop_robot()
                return True

            self.rotate_robot()
            rate.sleep()

        return False

    def approach_person(self):
        rate = rospy.Rate(10)

        while not rospy.is_shutdown():
            if self.server.is_preempt_requested():
                self.stop_robot()
                return False

            if not self.person_visible:
                self.stop_robot()
                return False

            distance = self.get_person_distance

            if 0.5 <= distance <= 1.0:
                self.stop_robot()
                return True

            self.move_towards_person(distance)
            rate.sleep()

    def meet_person(self, person_image):
        meet_service = rospy.ServiceProxy("/packing/meet", Meet)
        response = meet_service(person_image.header.stamp)

    def rotate_robot(self):
        self.velocity_publisher.publish(CMD_ROTATE)

    def stop_robot(self):
        self.velocity_publisher.publish(CMD_STOP)

    def move_towards_person(self, distance):
        pass

    def publish_feedback(self):
        pass

    def publish_person_location(self):
        pass

    def preempted(self):
        if self.server.is_preempt_requested():
            self.stop_robot()
            self.server.set_preempted(
                ApproachResult(
                    success = False,
                    distance = 0, #*
                    last_seen = 0, #*
                )
            )
        return True

    def full_rotation_completed(self):
        pass

    @property
    def person_visible(self):
        return self._person_visible

    @property
    def get_person_distance(self):
        return 0








    def execute__(self, goal):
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
    rospy.init_node("approach_person_server")
    server = ApproachPersonServer()
    rospy.spin()