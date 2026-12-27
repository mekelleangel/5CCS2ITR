import rospy
from itr_coursework.msg import Observation
from itr_coursework.srv import LookupObject, LookupObjectResponse
from geometry_msgs.msg import Pose2D

class MemoryNode:
    """
    #*
    A node that listens for certain information, and stores them
    as member variables, and returns then via services
    Note: Memory persists only while the node is running. If the node stops or
    restars, the data is lost. So, idk have some way to make sure that doesnt
    happen
    """

    def __init__(self):
        self.observations = []
        self.owner_position = Pose2D()
        self.observation_subscriber = rospy.Subscriber(
            "/packing/observations",
            Observation,
            self.observation_callback
        )
        self.position_subscriber = rospy.Subscriber(
            "/packing/owner_position",
            Pose2D,
            self.position_callback
        )
        self.lookup_service = rospy.Service(
            "/memory/lookup",
            LookupObject,
            self.lookup_callback
        )

    def observation_callback(self, msg):
        self.observations.insert(0, msg) #* prepend so recent memories to the front

    def position_callback(self, msg):
        self.owner_position.x = msg.x
        self.owner_position.y = msg.y
        # theta?
    
    def lookup_callback(self, request):
        observation, found = None, False
        for obs in self.observations:
            if obs.category == request.object_name:
                observation, found = obs, True
                break
        return LookupObjectResponse(found=found, observation=observation)



if __name__ == "__main__":
    rospy.init_node("memory_node")
    memory = MemoryNode()
    rospy.spin()