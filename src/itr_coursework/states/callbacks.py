
from perception import ImageProcessor

def activate_cb(userdata, image_processor: ImageProcessor):
    image_processor.enable()
    return "success"

def prepare_return_cb(userdata):
    """Update userdata.target_pose to userdata.owner_pose, prepare userdata.message for owner."""
    userdata.target_pose = userdata.owner_pose
    userdata.message = f"Here is your {userdata.target_object}."
    return "succeeded"