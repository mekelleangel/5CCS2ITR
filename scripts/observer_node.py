#!/usr/bin/env python3
# coding=utf-8
import rospy
from src import Navigator
from itr_coursework.msg import ImageDetections, Observation

class ObserverNode:
    """
    Takes in every (image, detections) pair from the YoloDetectorNode,
    filters for observations, and then publishes them
    """
    def __init__(self):
        rospy.init_node("observer_node")
        self.navigator = Navigator()
        self.detection_subscriber = rospy.Subscriber(
            "/camera/image/detections",
            ImageDetections,
            self.detection_callback
        )
        self.publisher = rospy.Publisher(
            "/packing/observations",
            Observation,
            queue_size=100 #*
        )

    def detection_callback(self, msg):
        observations, objects_in_view = [], []
        for detection in msg.detections:
            if detection.category in ['requestable items']: #*
                observations.append(detection.category)
            if detection.confidence >= 70:
                objects_in_view.append(detection.category)
        
        if observations:
            header = msg.image.header
            pose = self.navigator.get_pose_at(header.stamp)
            room = self.navigator.orient(pose)

            for category in observations:
                observation = Observation()
                observation.header = header
                observation.category = category
                observation.objects_in_view = objects_in_view
                observation.room = room
                observation.viewpoint = pose

                self.publisher.publish(observation)


if __name__ == "__main__":
    rospy.init_node("observer_node")
    observer = ObserverNode()
    rospy.spin()