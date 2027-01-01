import rospy
import smach
import smach_ros

# can change import lines when sourced setup
from src.itr_coursework.navigation import Map, Navigator,VelocityController
from src.itr_coursework.perception import ImageProcessor
from src.itr_coursework.handlers import CallHandler, RecentImageHandler
from src.itr_coursework import states, Memory

def create_components():
    pass


def create_state_machine(*args):

    # create components
    map = Map()
    memory = Memory()
    navigator = Navigator(map)
    controller = VelocityController()
    image_processor = ImageProcessor(memory)
    call_handler = CallHandler()
    recent_image_handler = RecentImageHandler()

    # create state machine
    sm = smach.StateMachine(outcomes = ["FINISHED"]) #* add 'aborted' or 'failed' state for when shit oes wrong?

    sm.userdata.simulation = True #* flag gets set by
    sm.userdata.target_room = ""
    sm.userdata.target_pose = None
    sm.userdata.target_object = ""
    sm.userdata.owner_pose = None
    sm.userdata.message = ""
    sm.userdata.person_seen_stamp = None
    sm.userdata.object_seen_stamp = None


    with sm:

        smach.StateMachine.add(
            "AWAIT_CALL",
            states.AwaitCall(call_handler, controller),
            transitions = {
                "received": "ACTIVATE"
            }
        )

        smach.StateMachine.add(
            "ACTIVATE",
            smach.CBState(
                states.activate_cb,
                cb_args = [image_processor],
                outcomes = ["succeeded"]
            ),
            transitions = {
                "succeeded": "GO_TO_OWNER"
            }
        )

        smach.StateMachine.add(
            "GO_TO_OWNER",
            states.GoToTargetPose(navigator, controller),
            transitions={
                "succeeded": "APPROACH_OWNER",
                "aborted": "AWAIT_CALL", #*
                "preempted": "AWAIT_CALL", #*
            }
        )

        smach.StateMachine.add(
            "APPROACH_OWNER",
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
                "object_seen": "GO_TO_OBJECT",
                "object_not_seen": "GO_TO_ROOM_E",
                "preempted": "AWAIT_CALL", #*
            }
        )

        smach.StateMachine.add(
            "GO_TO_OBJECT",
            states.GoToTargetPose(navigator, controller),
            transitions={
                "succeeded": "COLLECT_OBJECT",
                "aborted": "AWAIT_CALL", #*
                "preempted": "AWAIT_CALL", #*
            }
        )

        smach.StateMachine.add(
            "GO_TO_ROOM_E",
            states.GoToTargetPose(navigator, controller),
            transitions={
                "succeeded": "SEARCH_FOR_OBJECT",
                "aborted": "AWAIT_CALL", #*
                "preempted": "AWAIT_CALL", #*
            }
        )

        smach.StateMachine.add(
            "SEARCH_FOR_OBJECT",
            states.SearchForObject(recent_image_handler, controller),
            transitions={
                "found": "COLLECT_OBJECT",
                "failed": "AWAIT_CALL", #* or return to owner and say failed to find it?
                "preempted": "AWAIT_CALL", #*
            }
        )
        
        smach.StateMachine.add(
            "COLLECT_OBJECT",
            states.CollectObject(recent_image_handler),
            transitions={
                "succeeded": "PREPARE_RETURN",
                "aborted": "AWAIT_CALL", #*
                "preempted": "AWAIT_CALL", #*
            }
        )
        
        smach.StateMachine.add(
            "PREPARE_RETURN",
            smach.CBState(
                states.prepare_return_cb,
                outcomes = ["succeeded"],
                input_keys = ["owner_pose", "target_object"],
                output_keys = ["target_pose", "message"]
            ),
            transitions={
                "succeeded": "RETURN_TO_OWNER"
            }
        )
        
        smach.StateMachine.add(
            "RETURN_TO_OWNER",
            states.GoToTargetPose(navigator, controller),
            transitions={
                "succeeded": "REAPPROACH_OWNER",
                "aborted": "AWAIT_CALL", #*
                "preempted": "AWAIT_CALL", #*
            }
        )

        #* remove this if dont implement approach person
        smach.StateMachine.add(
            "REAPPROACH_OWNER",
            states.ApproachPerson(),
            transitions={
                "succeeded": "ANNOUNCE_DELIVERY",
                "aborted": "AWAIT_CALL", #*
                "preempted": "AWAIT_CALL", #*
            }
        )
        
        smach.StateMachine.add(
            "ANNOUNCE_DELIVERY",
            smach.CBState(
                states.speak_callback,
                outcomes = ["succeeded"],
                input_keys = ["message"],
            ),
            transitions={
                "succeeded": "FINISHED"
            }
        )

    return sm

def main():
    sm = create_state_machine()
    sm.execute()

if __name__ == "__main__":
    rospy.init_node("main_node")
    main()