#!/usr/bin/env python3
# coding=utf-8
import rospy
from src import YoloDetector
from std_msgs import String
from sensor_msgs.msg import Image
from itr_coursework.msg import ImageDetections


class YoloDetectorNode:
    '''
    When activated, it takes in all camera images, runs yolo on them, and 
    publishes the image alongside the detections
    '''
    def __init__(self):
        self.activated = False
        self.detector = YoloDetector()
        self.control_subscriber = rospy.Subscriber(
            "/camera/control",
            String,
            self.control_callback
        )
        self.cam_subscriber = rospy.Subscriber(
            "/camera/image",
            Image,
            self.img_callback
        )
        self.publisher = rospy.Publisher(
            "/camera/image/detections",
            ImageDetections,
            queue_size=100 #*
        )

    def control_callback(self, msg):
        if msg.data == "start":
            self.activated = True
            rospy.log("YoloDetectorNode activated")
        if msg.data == "stop":
            self.activated = True
            rospy.log("YoloDetectorNode deactivated")

    def img_callback(self, msg):
        if self.activated:
            detections = self.detector.detect(msg)
            if detections:
                ids = ImageDetections()
                ids.image = msg
                ids.detections = detections
                self.publisher.publish(ids)

if __name__ == "__main__":
    rospy.init_node("memory_node")
    yolo_detector = YoloDetectorNode()
    rospy.spin()