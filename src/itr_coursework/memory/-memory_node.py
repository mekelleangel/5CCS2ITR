import rospy
from itr_coursework.msg import Observation
from itr_coursework.srv import LookupObject, LookupObjectResponse
from geometry_msgs.msg import Pose2D

class MemoryNode:
    """
    #* a mess
    A node that listens for certain information, and stores them
    as member variables, and returns then via services
    Note: Memory persists only while the node is running. If the node stops or
    restars, the data is lost. So, idk have some way to make sure that doesnt
    happen
    """

    def __init__(self):
        self._requestable_items = []
        self._observations = []
        self._owner_position = Pose2D()
        self.observation_subscriber = rospy.Subscriber(
            "/packing/observations",
            Observation,
            self.observation_callback
        )
        self.lookup_service = rospy.Service(
            "/memory/lookup",
            LookupObject,
            self.lookup_callback
        )
        rospy.init_node("memory_node")

    def observation_callback(self, msg):
        self._observations.insert(0, msg) #* prepend so recent memories to the front

    def lookup_callback(self, request):
        observation, found = None, False
        for obs in self._observations:
            if obs.category == request.object_name:
                observation, found = obs, True
                break
        return LookupObjectResponse(found=found, observation=observation)

    # or, to replace lookup service:
    def find(self, request):
        match request.lower():
            case "owner":
                return self._owner_position
            
            case item if item in self._requestable_items: 
                return self._search_observations(request)

    def save_owner_position(self, pose):
        self._owner_position.x = pose.x
        self._owner_position.y = pose.y
        # theta?

    def _search_observations(self, object_name):
        observation, found = None, False
        for obs in self._observations:
            if obs.category == object_name:
                observation, found = obs, True
                break
        return LookupObjectResponse(found=found, observation=observation)

    @property
    def requestable_items(self):
        return self._requestable_items



"""
if __name__ == "__main__":
    rospy.init_node("memory_node")
    memory = MemoryNode()
    rospy.spin()    
"""