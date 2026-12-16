import rospy

from publishers import speech_publisher
from navigation import rotate, create_move_goal
from scripts.yolo_server import Yolo

def process_request_callback(userdata):
    userdata.item = userdata.request.request
    userdata.delivery_room = userdata.request.room
    userdata.rotation_count = 0
    return "done"

def speaker_callback(userdata):
    publisher = speech_publisher()
    publisher.publish(userdata.message)
    return "succeeded"

def rotate_callback(userdata):
    rotated = rotate()  # rotate bot by 57 degrees
    if rotated: return "rotated"
    return "failed"

### service state callbacks ###
def detect_item_callback(userdata, response):
    for detection in response.detections:
        if detection.class_name == userdata.item:
            userdata.message = f"{userdata.item} found in pantry"
            return "found"
    return "not_found"

def detect_person_callback(userdata, response):
    for detection in response.detections:
        if detection.class_name == "person":
            userdata.rotation_count = 0 # reset rotation count for next use
            #* also reset userdata.owner_room?
            return "succeeded"
    return "failed"

def goal_callback(userdata, goal):
    return create_move_goal(userdata.delivery_room)