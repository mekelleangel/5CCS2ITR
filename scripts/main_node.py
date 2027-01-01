import rospy
import smach
import smach_ros

# can change import lines when sourced setup
from src.itr_coursework.navigation import Navigator, Map
from src.itr_coursework.perception import ImageProcessor
from src.itr_coursework.handlers import CallHandler
from src.itr_coursework import states, Memory

def create_components():
    pass


def create_state_machine(*args):

    # create components
    map = Map()
    memory = Memory()
    navigator = Navigator(map)
    image_processor = ImageProcessor(memory)
    call_handler = CallHandler()

    # create state machine
    sm = smach.StateMachine(outcomes = ["finished"])

    sm.userdata.simulation = True #* flag gets set by
    sm.userdata.target_room = ""
    sm.userdata.target_pose = None
    sm.userdata.target_object = ""
    sm.userdata.owner_pose = None


    with sm:

        smach.StateMachine.add(
            "AWAIT_CALL",
            states.AwaitCall(call_handler),
            transitions = {
                "received": "ACTIVATE"
            }
        )

        smach.StateMachine.add(
            "ACTIVATE",
            smach.CBState(
                states.activate_cb(image_processor),
                outcomes = ["succeeded"]
            ),
            transitions = {
                "succeeded": "GO_TO_TARGET_ROOM"
            }
        )

        smach.StateMachine.add(
            "GO_TO_TARGET_ROOM",
            states.GoToTargetRoom(navigator),
            transitions={
                "succeeded": "APPROACH_PERSON",
                "aborted": "AWAIT_CALL", #*
                "preempted": "AWAIT_CALL", #*
            }
        )

        smach.StateMachine.add(
            "APPROACH_PERSON",
            states.ApproachPerson(),
            transitions={
                "succeeded": "MEET_PERSON",
                "aborted": "AWAIT_CALL", #*
                "preempted": "AWAIT_CALL", #*
            }
        )

        smach.StateMachine.add(
            "MEET_PERSON",
            states.MeetPerson(memory),
            transitions={
                "succeeded": "GET_OBJECT_REQUEST",
                "aborted": "AWAIT_CALL", #*
                "preempted": "AWAIT_CALL", #*
            }
        )

        smach.StateMachine.add(
            "GET_OBJECT_REQUEST",
            states.GetObjectRequest(memory, map),
            transitions={
                "received": "RETRIEVE_OBJECT",
                "preempted": "AWAIT_CALL", #*
            }
        )

    return sm

def main():
    sm = create_state_machine()
    sm.execute()

if __name__ == "__main__":
    rospy.init_node("main_node")
    main()