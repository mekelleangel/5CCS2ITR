
from perception import ImageProcessor

def activate_cb(image_processor: ImageProcessor):
    image_processor.enable()
    if image_processor.enabled:
        return "success"
    return "failed"