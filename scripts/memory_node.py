import rospy
from itr_coursework.msg import Observation

class MemoryNode:
    """
    #*
    A node that listens for certain information and stores them in
    as member variables.
    Will merge into ObserverNode if turns out I have no further need for
    for robot memories
    !! Note: Memory persists only while the node is running. If the node stops or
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
        self.observations.append(msg)

