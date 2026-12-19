#!/usr/bin/env python3
# coding=utf-8
import rospy
from src import YoloDetector, navigation
from std_msgs import String
from sensor_msgs.msg import Image
from itr_coursework.msg import ImageDetections, Observation


class YoloDetectorNode:
    '''
    When running, it takes in all camera images, runs yolo on them, and 
    publishes detections
    '''
    def __init__(self):
        self.running = False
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
            self.running = True
        if msg.data == "stop":
            self.running = True

    def img_callback(self, msg):
        if self.running:
            detections = self.detector.detect(msg)
            if detections:
                ids = ImageDetections()
                ids.image = msg
                ids.detections = detections
                self.publisher.publish(ids)


class ObserverNode:
    '''
    Takes in every (image, detections) pair and filters for possible observations,
    then publishes them
    '''
    def __init__(self):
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
            pose = navigation.get_pose(stamp = header.stamp)
            room = navigation.orient(pose)

            for category in observations:
                observation = Observation()
                observation.header = header
                observation.category = category
                observation.objects_in_view = objects_in_view
                observation.room = room
                observation.viewpoint = pose

                self.publisher.publish(observation)



'''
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