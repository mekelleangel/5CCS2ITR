
from speech import SpeechController
from perception import ImageProcessor
from navigation.pose_utils import add_distance_to_pose

def activate_cb(userdata, image_processor: ImageProcessor):
    image_processor.enable()
    return "success"

def prepare_return_cb(userdata):
    """Update userdata.target_pose to userdata.owner_pose, prepare userdata.message for owner."""
    userdata.target_pose = add_distance_to_pose(userdata.owner_pose, -0.75)
    userdata.message = f"Here is your {userdata.target_object}."
    return "succeeded"

def speak_callback(userdata):
    controller = SpeechController()
    controller.speak(userdata.message)
    return "succeeded"