#!/usr/bin/env python3
# coding=utf-8
import rospy
from cv_bridge import CvBridge
import cv2
from yolov4 import Detector


from sensor_msgs.msg import Image
from resit_coursework.srv import YOLOLastFrame, YOLOLastFrameResponse
from resit_coursework.msg import YOLODetection


class Yolo:
    def __init__(self):
        self.bridge = CvBridge()
        self.cv_image = None
        self.detector = Detector(
            gpu_id = 0,
            config_path = "/opt/darknet/cfg/yolov4.cfg",
            weights_path = "/opt/darknet/yolov4.weights",
            lib_darknet_path = "/opt/darknet/libdarknet.so",
            meta_path = "/home/k23046260/ros_ws/src/resit_coursework/cfg/coco.data"
        )
        self.cam_subs = rospy.Subscriber(
            "/camera/image",
            Image,
            self.img_callback
        )
        self.yolo_srv = rospy.Service(
            '/detect_frame',
            YOLOLastFrame,
            self.yolo_service
        )

    def img_callback(self, msg):
        self.cv_image = self.bridge.imgmsg_to_cv2(
            msg,
            desired_encoding="bgr8"
        )

    def yolo_service(self, request):
        response = YOLOLastFrameResponse()
        if self.cv_image is None:
            return response

        cv_image = self.cv_image.copy()
        img_arr = cv2.resize(
            cv_image,
            (
                self.detector.network_width(),
                self.detector.network_height()
            )
        )
        rospy.loginfo("Before perform_detect()")

        detections = self.detector.perform_detect(
            image_path_or_buf=img_arr,
        )
        rospy.loginfo("after perform_detect()")

        for detection in detections:
            d = YOLODetection(
                detection.class_name,
                detection.class_confidence,
                detection.left_x,
                detection.top_y,
                detection.width,
                detection.height
            )
            response.detections.append(d)

        return response
