import rospy
from itr_coursework.msg import Observation

class Observations:
    """
    A node that listens for observations and stores them
    Note: Memory persists only while the node is running. If the node stops or
    restars, the data is lost. So, idk have some way to make sure that doesnt
    happen
    """

    def __init__(self):
        self.observations = []
        self.observation_subscriber = rospy.Subscriber(
            "/packing/observations",
            Observation,
            self.observation_callback
        )

    def observation_callback(self, msg):
        self.observations.insert(0, msg) #* prepend so recent memories to the front

    def find(self, category):
        return next(
           (ob for ob in self.observations if ob.category == category), 
           None
        )
       



"""
if __name__ == "__main__":
    rospy.init_node("observations")
    memory = Observations()
    rospy.spin()    
"""