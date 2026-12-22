import rospy
from navigator import CMD_ROTATE, Navigator
from publishers import velocity_publisher

"""
def go_to(location):
    navigator = Navigator()
    goal = navigator.create_move_goal(location)
"""

def rotate():
    """
    rotate bot by 1 radian (57 degrees)
    """
    publisher = velocity_publisher()
    rate = rospy.Rate(10)

    while not rospy.is_shutdown():
        publisher.publish(CMD_ROTATE)
        rate.sleep()

    return True