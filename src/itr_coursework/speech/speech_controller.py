import rospy
from std_msgs.msg import String


class SpeechController:
    def __init__(self, qs = 10):
        self.publisher = rospy.Publisher(
            "/tts/phrase", #* check they still use the same one
            String,
            queue_size = qs
        )

    def speak(self, message: str):
        self.publisher.publish(message)