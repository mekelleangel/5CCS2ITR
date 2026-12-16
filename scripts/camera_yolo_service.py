#!/usr/bin/env python3
# coding=utf-8
import threading
import rospy
from cv_bridge import CvBridge
import cv2
from yolov4 import Detector

from sensor_msgs.msg import Image
from itr_coursework.srv import YOLOLastFrame, YOLOLastFrameResponse
from itr_coursework.msg import YOLODetection, Observation



# here, we just turn on the camera and start making detections on the images that come in
# we publish all the detections
# gonna make a subscriber that subscribes to this topic, filters them for detections
# that meet the criteria to be made an Observation, publishes the observation, and then
# saves it to the find_object service can look through them when called

# how to ensure this is always running though?



class YoloDetector:
    def __init__(self):
        self.bridge = CvBridge()
        self.detector = Detector(
            gpu_id = 0,
            config_path = "/opt/darknet/cfg/yolov4.cfg",
            weights_path = "/opt/darknet/yolov4.weights",
            lib_darknet_path = "/opt/darknet/libdarknet.so",
            meta_path = "/home/k23046260/ros_ws/src/resit_coursework/cfg/coco.data"
        )

    def detect(self, msg):
        img_arr = self._format_image(msg)
        detections = self._make_detections(img_arr)
        return detections

    def _format_image(self, msg):
        cv_image = self.bridge.imgmsg_to_cv2(
            msg,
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





class EyesIdk: #*
    '''
    Takes in all camera images and looks up the position the robot was in when they saw it
    used to be and publishes all the items the robot is seeing
    '''
    def __init__(self):
        self.running = False
        self.detector = YoloDetector()
        self.lock = threading.Lock() #*
        self.control_subscriber = rospy.Subscriber(
            "/yolo/control",
            String,
            self.control_callback
        )
        self.cam_subscriber = rospy.Subscriber(
            "/camera/image",
            Image,
            self.run_yolo
        )
        self.publisher = rospy.Publisher(
            "/yolo/detections",
            YOLODetection, # a list of YOLOdetections, actually. is that important?
            queue_size=100 #*
        )

    def control_callback(self, msg):
        match msg.data:
            case "start": self.running = True
            case "stop": self.running = False

    def run_yolo(self, msg):
        if self.running: # cant i just start the node 'normally' and destroy it when not needed?
            with self.lock: #* ensures detections on this image finish before we start the next? idk
                detections = self.detector.detect(msg)
                self.publisher.publish(detections)

    def _get_pose(self, msg):
        pass


class Observer:
    '''
    Takes in all the objects the robot is seeing, filters them for 
    '''
    def __init__(self):
        self.detection_subscriber = rospy.Subscriber(
            "/yolo/detections",
            YOLODetection, # a list of YOLOdetections, actually. is that important?
            self.make_observations
        )
        self.publisher = rospy.Publisher(
            "/packing/observations",
            Observation,
            queue_size=100 #*
        )

        def make_observations(self, msg):
            '''
            '''



'''
Takes in image and attaches to it the pose (position, direction) and room it was in when it saw it
Takes one (image, pose, room) and runs yolo detections on the image, outputting a series
of detections.
    For each detection, if the category = one of the requestable items, it publishes an Observation
    containing the:
        Header, Category, other objects in the image that are categorised with 70% confidence or above,
        the room, and the pose
Takes every published Observation and stores it in an internal database

'''