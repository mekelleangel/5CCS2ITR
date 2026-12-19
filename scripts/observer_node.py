#!/usr/bin/env python3
# coding=utf-8
import threading
import rospy
import tf2_ros as tf2

from src import YoloDetector, navigation

from std_msgs import String
from sensor_msgs.msg import Image
from itr_coursework.msg import View, YOLODetection, Observation



# here, we just turn on the camera and start making detections on the images that come in
# we publish all the detections
# gonna make a subscriber that subscribes to this topic, filters them for detections
# that meet the criteria to be made an Observation, publishes the observation, and then
# saves it to the find_object service can look through them when called

# how to ensure this is always running though?



class Observer:
    '''
    Takes in all camera images and looks up the position the robot was in when they saw it
    and publishes 
    '''
    def __init__(self):
        self.running = False
        self.detector = YoloDetector()
        self.lock = threading.Lock() #*
        self.tf_listener = tf2.TransformLIstener()
        self.latest_image = None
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
            "/camera/view",
            View,
            queue_size=100 #*
        )

    def control_callback(self, msg):
        match msg.data:
            case "start": self.running = True
            case "stop": self.running = False

    def img_callback(self, msg):
        if self.running:
            pose = navigation.get_pose(stamp = msg.header.stamp)
            if pose is None: 
                return
            view = View()
            view.image = msg
            view.pose = pose
            self.publisher.publish(view)


class Obs: #*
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
            note header is accessible via view.image.header as View.image is the og ros_msg_type from camera
            '''



'''
Takes in image and attaches to it the pose (position, direction) it was in when it saw it
Takes one (image, pose) and runs yolo detections on the image, outputting a series
of detections.
    For each detection, if the category = one of the requestable items, it publishes an Observation
    containing the:
        Header, Category, other objects in the image that are categorised with 70% confidence or above,
        the room, and the pose
Takes every published Observation and stores it in an internal database

- Takes in images and runs yolo on them and publishes (ros_img_msg, detections)
- Takes in every (ros_img_msg, detections) pair.
    observations, objects_in_view = [], []
    For detection in detections:
        if detection.category is a requestable item: 
            observations.append((detection.category)
        if detection.confidence >= 70:
            objects_in_view.append(detection.category)
    
    if observations:
        pose = navigation.get_pose(stamp = ros_img_msg.header.stamp)
        room = orient(pose)

        for category in observations:
            observation = Observation()
            observation.header = ros_img_msg.header
            observation.category = category
            observation.objects_in_view = objects_in_view
            observation.room = room
            observation.viewpoint = pose

            publisher.publish(observation)

- Takes in every observation and stores it in an internal memory system
'''