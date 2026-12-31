from geometry_msgs.msg import Twist

CMD_ZERO = Twist() # 0 velocity command
CMD_STOP = Twist() #* remove one

CMD_ROTATE = Twist()
CMD_ROTATE.linear.x = 0.0
CMD_ROTATE.angular.z = 0.5 # turning at 0.5 rad/sec...

ROTATION_TIME = 2 # ...means will rotate 1 radian (57.30 deg) in 2 secs...
ROTATION_MAX = 7 # ...and hence need to turn 7 time to view whole room + allowance

