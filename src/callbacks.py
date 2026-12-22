import rospy
from std_msgs import String

from itr_coursework.srv import MeetRequest
from src.publishers import speech_publisher
from src.navigator import rotate, Navigator



def activation_callback(userdata):
    publisher = rospy.Publisher(
        "/camera/control",
        String,
        queue_size=1
    )
    publisher.publish("start")
    return "succeeded"


def meet_request_callback(userdata):
    request = MeetRequest()
    request.stamp = userdata.last_seen
    return request

def meet_response_callback(userdata):
    usedata.object

def find_object_request_callback(userdata):
    pass

def speaker_callback(userdata):
    publisher = speech_publisher()
    publisher.publish(userdata.message)
    return "succeeded"


# ----------------------------------------------------------------------------


def rotate_callback(userdata):
    rotated = rotate()  # rotate bot by 57 degrees
    if rotated: return "rotated"
    return "failed"

def process_request_callback(userdata):
    userdata.item = userdata.request.request
    userdata.delivery_room = userdata.request.room
    userdata.rotation_count = 0
    return "done"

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
    return Navigator().create_move_goal(userdata.delivery_room)