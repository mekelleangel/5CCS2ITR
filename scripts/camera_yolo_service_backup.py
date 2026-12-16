#!/usr/bin/env python3
# coding=utf-8
import threading
import rospy
from cv_bridge import CvBridge
import cv2
from yolov4 import Detector

from sensor_msgs.msg import Image
from itr_coursework.srv import YOLOLastFrame, YOLOLastFrameResponse
from itr_coursework.msg import YOLODetection



# here, we just turn on the camera and start making detections on the images that come in
# we publish all the detections
# gonna make a subscriber that subscribes to this topic, filters them for detections
# that meet the criteria to be made an Observation, publishes the observation, and then
# saves it to the find_object service can look through them when called

# how to ensure this is always running though?

class Yolo:
    def __init__(self):
        self.running = False
        self.lock = threading.Lock() #*
        self.bridge = CvBridge()
        self.cv_image = None
        self.detector = Detector(
            gpu_id = 0,
            config_path = "/opt/darknet/cfg/yolov4.cfg",
            weights_path = "/opt/darknet/yolov4.weights",
            lib_darknet_path = "/opt/darknet/libdarknet.so",
            meta_path = "/home/k23046260/ros_ws/src/resit_coursework/cfg/coco.data"
        )
        self.control_subscriber = rospy.Subscriber(
            "/yolo/control",
            String,
            self.control_callback
        )
        self.cam_subscriber = rospy.Subscriber(
            "/camera/image",
            Image,
            self.img_callback
        )
        self.yolo_service = rospy.Service(
            '/detect_frame',
            YOLOLastFrame,
            self.run
        )
        self.publisher = rospy.Publisher(
            "/yolo/detections",
            YOLODetection, 
            queue_size=100 #*
        )

    def control_callback(self, message):
        match message.data:
            case "start": self.running = True
            case "stop": self.running = False


    def img_callback(self, msg):
        self.cv_image = self.bridge.imgmsg_to_cv2(
            msg,
            desired_encoding="bgr8"
        )

    #the moment running is set to true, this needs to be called and run in the background
    def run(self): # publishes detections for one image from camera
        rate = rospy.rate(5)
        while not rospy.is_shutdown():
            if self.running:
                with self.lock:
                    image = self.cv_image.copy() if self.cv_image is not None else None
                    if image is not None:
                        img_arr = self._resize_image(image)
                        detections = self._make_detections(img_arr)
                        self.publisher.publish(detections)


    def _resize_image(self, image):
        return cv2.resize(
            image,
            (
                self.detector.network_width(),
                self.detector.network_height()
            )
        )

    def _make_detections(self, img_arr):
        detections = self.detector.perform_detect(
            image_path_or_buf=img_arr,
        )
        # what fields do i need here to allow observer to figure out if a detection meets requirement?
        for detection in detections:
            d = YOLODetection(
                detection.class_name,
                detection.class_confidence,
                detection.left_x,
                detection.top_y,
                detection.width,
                detection.height
            )
            detections.append(d)

        return detections


import tf2_ros as tf2
def img_callback(self, msg):
    try:
        transform = self.tf_buffer.lookup_transform(
            "map",
            "base_footprint",
            msg.header.stamp,
            rospy.Duration(1)
        )
    except (tf2.LookupException, tf2.ConnectivityException, tf2.ExtrapolationException) as e:
        rospy.logwarn("Could not get pose for image at %s: %s", msg.header.stamp)
        return

    if transform is not None:

    cv_image = self.bridge.imgmsg_to_cv2(
        msg,
        desired_encoding="bgr8"
    )
    self.latest_image = {
        "header": msg.header,
        "image": cv_image,
        "transform": transform
    }