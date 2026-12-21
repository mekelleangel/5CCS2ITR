import rospy

from itr_coursework.srv import FindObject, FindObjectResponse

class FindObjectServer:

    def __init__(self):
        self.service = rospy.Service(
            "/find_object",
            FindObject,
            self.service
        )

    def service(self, request):
        obj = request.object_name
        response = FindObjectResponse()

        # figure out if we have seen it or not

        response.seen = True # or False