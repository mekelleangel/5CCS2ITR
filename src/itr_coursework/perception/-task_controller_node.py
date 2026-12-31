import rospy
from geometry_msgs.msg import Pose2D
from itr_coursework.msg import PackingRequest
from itr_coursework.srv import FindObject, FindObjectResponse, LookupObject
from src.navigation import Map

class TaskControllerNode:
    """
    """

    def __init__(self):
        self.map = Map()
        self.search_memory = rospy.ServiceProxy(
            "/memory/lookup", LookupObject
        )
        self.find_object_service = rospy.Service(
            "/find_object",
            FindObject,
            self.find_object_callback
        )
        self.request_publisher = rospy.Publisher(
            "/packing/request",
            PackingRequest,
            queue_size = 1
        )

    def find_object_callback(self, request):
        memory = self.search_memory(request.object_name)
        if memory.found:
            target_pose = memory.observation.viewpoint
        else:
            roomE = self.map.get_room("E")
            target_pose = Pose2D(roomE.centre.x, roomE.centre.y,)

        # publish the request for the request handler #* nvm not allowed fuck my life
        self.request_publisher.publish(
            PackingRequest(
                target_object = request.object_name,
                target_pose = target_pose
            )
        )
        return FindObjectResponse(seen=memory.found)



if __name__ == "__main__":
    rospy.init_node("task_controller_node")
    task_controller = TaskControllerNode()
    rospy.spin()