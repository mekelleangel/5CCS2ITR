#!/usr/bin/env python3
# coding=utf-8
import rospy

from itr_coursework.msg import Observation

from navigation import Map
import memory
from datatypes import ImageDetections

class ObserverNode:
    """
    Takes in every (image, detections) pair from the YoloDetectorNode,
    filters for observations, and then publishes them
    """
    def __init__(self):
        self.map = Map()
        self.publisher = rospy.Publisher(
            "/packing/observations",
            Observation,
            queue_size=100 #*
        )
        rospy.init_node("observer_node")

    def make_observations(self, ids: ImageDetections):
        observations, objects_in_view = [], []
        for detection in ids.detections:
            if detection.category in ['requestable items']: #*
                observations.append(detection.category)
            if detection.confidence >= 70:
                objects_in_view.append(detection.category)
        
        if observations:
            header = ids.header
            pose = memory.get_pose_at_time(header.stamp)
            room = self.map.orient(pose)

            for category in observations:
                observation = Observation()
                observation.header = header
                observation.category = category
                observation.objects_in_view = objects_in_view
                observation.room = room
                observation.viewpoint = pose

                self.publisher.publish(observation)

"""
if __name__ == "__main__":
    rospy.init_node("observer_node")
    observer = ObserverNode()
    rospy.spin()
"""