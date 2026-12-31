#!/usr/bin/env python3
# coding=utf-8
import rospy

import threading

from sensor_msgs.msg import Image
from itr_coursework.msg import Observation

import memory
from navigation import Map
from datatypes import ImageDetections
from .yolo_detector import YoloDetector


class ImageProcessor:
    '''
    When activated, it takes in all camera images, runs yolo on them, and 
    publishes the image alongside the detections
    '''
    def __init__(self):
        self.activated = False
        self._lock = threading.Lock()
        self._new_frame_event = threading.Event()
        self._latest_image: Image | None = None
        self._map = Map()
        self._detector = YoloDetector()
        self._cam_subscriber = rospy.Subscriber(
            "/camera/image",
            Image,
            self._cam_callback,
            queue_size = 1,
            buff_size = 2**24
        )
        self._obs_publisher = rospy.Publisher(
            "/packing/observations",
            Observation,
            queue_size=100 #*
        )
        self._worker = threading.Thread(target=self._inference_loop, daemon=True)
        self._worker.start()

    def _cam_callback(self, msg):
        if not self.activated:
            return
        with self._lock:
            self._latest_image = msg
            self._new_frame_event.set()

    def _inference_loop(self) -> None:
        while not rospy.is_shutdown():
            # Block until a new frame arrives (timeout ensures clean exit on Ctrl+C)
            if not self._new_frame_event.wait(timeout=0.5):
                continue

            with self._lock:
                msg = self._latest_image
                self._latest_image = None
                self._new_frame_event.clear()

            if msg is not None:
                detections = self._detector.detect(msg)
                if detections:
                    ids = ImageDetections(msg.header, detections)
                    self.process(ids)

    def enable(self):
        self.activated = True

    def disable(self):
        self.activated = False

    def process(self, ids: ImageDetections):
        ids.detections = [d for d in ids.detections if d.confidence >= 70]
        requestables = [
            d.category for d in ids.detections 
            if d.category in memory.requestable_items
        ]
        if requestables:
            ids.requestables = requestables
            self.make_observations(ids)

    def make_observations(self, ids):
            header = ids.header
            pose = memory.get_pose_at_time(header.stamp)
            room_name = self._map.orient(pose)
            objects_in_view = [d.category for d in ids.detections]

            for category in ids.requestables:
                observation = Observation()
                observation.header = header
                observation.category = category
                observation.objects_in_view = objects_in_view
                observation.room = room_name
                observation.viewpoint = pose

                self._obs_publisher.publish(observation)




if __name__ == "__main__":
    rospy.init_node("image_processor")
    image_processor = ImageProcessor()
    rospy.spin()
