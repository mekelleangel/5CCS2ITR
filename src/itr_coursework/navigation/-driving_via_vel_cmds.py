
import rospy
from .velocity_controller import VelocityController

"""
Whenever you drive directly via VelocityController (e.g., driving forward a set distance, 
turning a set angle, or aligning to a marker), run a loop with rospy.Rate:
"""
def drive_for_duration(
        controller: VelocityController, 
        linear_x: float, 
        duration: float, 
        rate_hz: float = 20.0
    ):
    rate = rospy.Rate(rate_hz)
    end_time = rospy.Time.now() + rospy.Duration(duration)

    # 1. Keep publishing at 20 Hz until the goal condition is met
    while not rospy.is_shutdown() and rospy.Time.now() < end_time:
        controller.drive(linear_x=linear_x, angular_z=0.0)
        rate.sleep()

    # 2. Explicitly stop once completed
    controller.stop()