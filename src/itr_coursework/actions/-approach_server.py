import rospy
import actionlib
import math

from geometry_msgs.msg import Twist, PointStamped, Pose2D


# gotta build some shit and python auto-generates these
from itr_coursework.msg import (
    ApproachAction,
    ApproachResult,
    ApproachFeedback,
    ImageDetections
)
from itr_coursework.srv import Meet

from src.navigation import CMD_ZERO, CMD_ROTATE, CMD_STOP, ROTATION_TIME, OdometryTracker, angle_difference
from src.publishers import velocity_publisher




class ApproachPersonServer:
    def __init__(self):
        self.stop_distance = 0.75       # metres
        self.lost_timeout = 1.5         # seconds before aborting if object dissapears
        self.latest_distance = float()
        self.last_seen = rospy.Time(0)

        self.rate = rospy.Rate(10)
        self.odom = OdometryTracker()
        self.latest_bearing = float()
        self.person_position = PointStamped()
        self.latest_image_stamp = None
        self._person_visible = False # should add threading lock here?
        self.velocity_publisher = velocity_publisher
        self.position_publisher = rospy.Publisher(
            "/packing/owner_position",
            Pose2D,
            queue_size = 1
        )
        self.detection_subscriber = rospy.Subscriber(
            "/camera/image/detections",
            ImageDetections,
            self.detection_callback
        )
        self.position_subscriber = rospy.Subscriber(
            "/camera/scene_point",
            PointStamped,
            self.position_callback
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
        if self._person_visible:
            self.latest_image_stamp = msg.image.header.stamp

    def position_callback(self, msg):
        if msg.header.stamp != self.latest_image_stamp: return
        # if msg.category == "person": #* not a field??? it doesnt tell you wtf its giving you the location for????
        pos = Pose2D
        pos.x = msg.point.x
        pos.y = msg.point.y
        self.person_position = pos


    def execute(self, goal):
        try:
            while not rospy.is_shutdown():

                self.rotation = 0.0
                previous_yaw = self.odom.yaw

                # search by turning until the person is visible or we do full rotation
                while not self.person_visible:
                    if self.preempted() or rospy.is_shutdown():
                        return

                    current_yaw = self.odom.yaw
                    self.rotation += angle_difference(current_yaw, previous_yaw)
                    previous_yaw = current_yaw

                    if self.full_rotation_completed():
                        return

                    self.rotate_robot()
                    self.publish_feedback()
                    rospy.sleep(0.1)

                # appraoch person while the person is in view
                while self.person_visible:
                    if self.preempted() or rospy.is_shutdown():
                        return

                    if 0.5 <= self.latest_distance <= 1:
                        self.stop_robot()
                        self.meet_person() # call /packing/meet with the timestamp of the fresh image of the person. #* should actually be called in main node not inside this node
                        self.position_publisher.publish(self.person_position) # for MemoryNode to store
                        self.server.set_succeeded(
                            ApproachResult(
                                success = True,
                                distance = self.latest_distance, #*
                                last_seen = self.last_seen, #*
                            )
                        )
                        return

                    self.move_towards_person()
                    self.publish_feedback()
                    rospy.sleep(0.1)

                # if we reach here, the person in view was lost, so loop back to the top

        finally:
            self.stop_robot()


    def meet_person(self):
        meet_service = rospy.ServiceProxy("/packing/meet", Meet)
        meet_service(self.latest_image_stamp)

    def rotate_robot(self):
        self.velocity_publisher.publish(CMD_ROTATE)

    def stop_robot(self):
        self.velocity_publisher.publish(CMD_STOP)
        while not rospy.is_shutdown() and (
            self.odom.linear_speed > 1e-3 or self.odom.angular_speed > 1e-3
            ):
            self.velocity_publisher.publish(CMD_STOP)
            self.rate.sleep()


    def move_towards_person(self):
        dx = self.person_position.x - self.odom.x
        dy = self.person_position.y - self.odom.y
        dist_error = math.hypot(dx, dy)
        desired_yaw = math.atan2(dy, dx)
        heading_error = angle_difference(desired_yaw, self.odom.yaw)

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
                    distance = self.latest_distance,
                    last_seen = self.last_seen,
                )
            )
            return True
        return False

    def full_rotation_completed(self):
        if abs(self.rotation) >= 2 * math.pi:
            self.stop_robot()
            self.server.set_aborted(
                ApproachResult(
                    success = False,
                    distance = self.latest_distance, #*
                    last_seen = self.last_seen, #*
                )
            )
            return True
        return False

    @property
    def person_visible(self):
        return self._person_visible

    @property
    def get_person_distance(self):
        return 0








    def execute__(self, goal):
        rospy.loginfo("Received approach person goal")

        try:
            while not rospy.is_shutdown():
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

                self.rate.sleep()
        finally:
            # publish location of person so MemoryNode can store it
            self.velocity_publisher.publish(CMD_ZERO)







if __name__ == "__main__":
    rospy.init_node("approach_person_server")
    server = ApproachPersonServer()
    rospy.spin()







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