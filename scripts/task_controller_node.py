import rospy
from itr_coursework.msg import PackingRequest
from itr_coursework.srv import FindObject, FindObjectResponse, LookupObject

class TaskControllerNode:
    """
    """

    def __init__(self):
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
            target_viewpoint = memory.observation.viewpoint
        else:
            target_viewpoint = "Room E" #*

        self.request_publisher.publish(
            PackingRequest(
                target_object = request.object_name,
                target_viewpoint = target_viewpoint
            )
        )
        return FindObjectResponse(seen=memory.found)



if __name__ == "__main__":
    rospy.init_node("task_controller_node")
    task_controller = TaskControllerNode()
    rospy.spin()