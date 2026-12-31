#!/usr/bin/env python3
# coding=utf-8
import rospy
from src import YoloDetector
from std_msgs import String
from sensor_msgs.msg import Image

from datatypes import ImageDetections
from .yolo_detector import YoloDetector


class YoloDetectorNode:
    '''
    When activated, it takes in all camera images, runs yolo on them, and 
    publishes the image alongside the detections
    '''
    def __init__(self):
        self.activated = False
        self.detector = YoloDetector()
        self.cam_subscriber = rospy.Subscriber(
            "/camera/image",
            Image,
            self.img_callback
        )

    def img_callback(self, msg):
        if self.activated:
            detections = self.detector.detect(msg)
            if detections:
                ids = ImageDetections(msg.header.stamp, detections)
                #* publish(ids)

if __name__ == "__main__":
    rospy.init_node("memory_node")
    yolo_detector = YoloDetectorNode()
    rospy.spin()