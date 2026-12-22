import rospy
from itr_coursework.msg import Observation
from itr_coursework.srv import FindObject, FindObjectResponse

class MemoryNode:
    """
    #*
    A node that listens for certain information, and stores them
    as member variables, and returns then via services
    !! Note: Memory persists only while the node is running. If the node stops or
    restars, the data is lost. So, idk have some way to make sure that doesnt
    happen
    """

    def __init__(self):
        rospy.init_node("memory_node")
        self.observations = []
        self.useful_observation = None
        self.observation_subscriber = rospy.Subscriber(
            "/packing/observations",
            Observation,
            self.observation_callback
        )
        self.find_object_service = rospy.Service(
            "/find_object",
            FindObject,
            self.find_object
        )

    def observation_callback(self, msg):
        self.observations.append(msg)

    def find_object(self, request):
        response = FindObjectResponse()
        response.seen = False
        for observation in self.observations:
            if observation.category == request.object_name:
                self.useful_observation = observation
                response.seen = True
                break

        return response
            

#*
if __name__ == "__main__":
    node = MemoryNode()
    rospy.spin()