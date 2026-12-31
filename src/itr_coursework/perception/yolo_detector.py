#!/usr/bin/env python3
# coding=utf-8

from cv_bridge import CvBridge
import cv2
from yolov4 import Detector

from datatypes import Detection, BBox

class YoloDetector:
    """
    Takes in an image in the ros image message format, runs
    yolo detection on it, and returns a list of YOLODetections
    """
    def __init__(self):
        self.bridge = CvBridge()
        self.detector = Detector(
            gpu_id = 0,
            config_path = "/opt/darknet/cfg/yolov4.cfg",
            weights_path = "/opt/darknet/yolov4.weights",
            lib_darknet_path = "/opt/darknet/libdarknet.so",
            meta_path = "/home/k23046260/ros_ws/src/itr_coursework/cfg/coco.data" #*
        )

    def _format_image(self, ros_img_msg):
        cv_image = self.bridge.imgmsg_to_cv2(
            ros_img_msg, 
            desired_encoding="bgr8"
        )
        return cv2.resize(
            cv_image.copy(),
            (
                self.detector.network_width(),
                self.detector.network_height()
            )
        )
    
    def _make_detections(self, img_arr):
        detections = self.detector.perform_detect(
            image_path_or_buf=img_arr,
        )
        for detection in detections:
            bbox = BBox(
                x1 = detection.left_x,
                x2 = detection.right_x,
                y1 = detection.left_y,
                y2 = detection.right_y
            )
        
            if detection.confidence >= 70:
                d = Detection(
                    category = detection.class_name,
                    confidence = detection.class_confidence,
                    bbox = bbox
                )
                detections.append(d)

        return detections


    def detect(self, ros_img_msg):
        img_arr = self._format_image(ros_img_msg)
        detections = self._make_detections(img_arr)
        return detections

    def detect_object(self, object, ros_img_msg):
        for detection in self.detect(ros_img_msg):
            if detection.class_name.lower() == object.lower():
                return detection
            return False

    def detect_person(self, ros_img_msg):
        return self.detect_object("person", ros_img_msg)