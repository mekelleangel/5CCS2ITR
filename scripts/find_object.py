import rospy

from itr_coursework.srv import FindObject, FindObjectResponse

class FindObjectService:

    def __init__(self):
        self.service = rospy.Service(
            "/find_object",
            FindObject,
            self.find_object_service
        )

    def find_object_service(self, request):
        obj = request.object_name
        response = FindObjectResponse()

        # figure out if we have seen it or not

        response.seen = True # or False