import rospy
from itr_coursework.msg import Observation
from itr_coursework.srv import LookupObject, LookupObjectResponse
from geometry_msgs.msg import Pose2D

class Observations:
    """
    A node that listens for observations and stores them
    Note: Memory persists only while the node is running. If the node stops or
    restars, the data is lost. So, idk have some way to make sure that doesnt
    happen
    """

    def __init__(self):
        self.entries = []
        self.observation_subscriber = rospy.Subscriber(
            "/packing/observations",
            Observation,
            self.observation_callback
        )

    def observation_callback(self, msg):
        self.entries.insert(0, msg) #* prepend so recent memories to the front

    def find(self, category):
        return next(
           (entry.viewpoint for entry in self.entries if entry.category == category), 
           None
        )
       



"""
if __name__ == "__main__":
    rospy.init_node("observations")
    memory = Observations()
    rospy.spin()    
"""