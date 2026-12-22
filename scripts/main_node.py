#!/usr/bin/env python3
# coding=utf-8

import rospy
import smach
import smach_ros
from move_base_msgs.msg import MoveBaseAction

from itr_coursework.srv import YOLOLastFrame

from src import CallHandler
from src.navigator import create_move_goal

from src.states import (
    AwaitCall,
    SearchRoom,
    CheckRequests,
)

from src.callbacks import (
    process_call_callback,
    speaker_callback,
    rotate_callback,
    detect_item_callback,
    detect_person_callback,
    goal_callback
)



'''
STATES

AWAITING_REQUEST = no request been made yet
GO_TO_OWNERS_ROOM
DETECT_OWNDER / INSPECT_ROOM_FOR_OWNER
GO_TO_OWNER (must use /approach_person action server)
PROCESS_CALL (aka learn what the owner is looking for)
SEARCH_MEMORY (must call /find_object)
SPEAK
BEGIN_SEARCH
...
TAKE_TO_OWNER

'''

'''
RENAMING

request_handler -> call_handler
well, anything 'request' becomes 'call'
'''



def main():

    call_handler = CallHandler()

    sm = smach.StateMachine(
        outcomes = ["finished"]
    )

    # shared userdata
    sm.userdata.owner_room = ""
    sm.userdata.request = None
    sm.userdata.item = ""
    sm.userdata.delivery_room = ""
    sm.userdata.message = ""
    sm.userdata.rotation_count = 0

    with sm:

        smach.StateMachine.add(
            "AWAIT_CALL",
            AwaitCall(call_handler),
            transitions = {
                "received": "GO_TO_OWNER_ROOM"
            },
            remapping = {
                "owner_room": "owner_room"
            }
        )

        smach.StateMachine.add(
            "GO_TO_OWNER_ROOM",
            smach_ros.SimpleActionState(
                "move_base",
                MoveBaseAction,
                goal_callbaack = lambda userdata, goal: create_move_goal(userdata.owner_room)
                # goal = navigator.create_move_goal("owner_room")
            ),
            transitions = {
                "succeeded": "SEARCH_ROOM",
                "aborted": "AWAIT_CALL", #* what should it actually do?
                "preempted": "AWAIT_CALL" #* what should it actually do?
            }
        )

        smach.StateMachine.add(
            "SEARCH_ROOM",
            SearchRoom(),
            transitions={
                "inspecting": "DETECT_PERSON",
                "cleared": "" #* means noone was found, so then what?
            },
            remapping={
                "rotation_count": "rotation_count" #* cleanup 'rotation to search' system
            }
        )

        smach.StateMachine.add(
            "DETECT_PERSON",
            smach_ros.ServiceState(
                "/detect_frame",
                YOLOLastFrame,
                response_cb=detect_person_callback,
                outcomes = ["failed", "succeeded", "aborted", "preempted"],
                output_keys = ["rotation_count"],
            ),
            transitions={
                "failed": "SEARCH_ROOM",
                "succeeded": "APPROACH_PERSON",
                "aborted": "", #*
                "preempted": "" #*
            },
            remapping={
                "rotation_count": "rotation_count"
            }
        )

        # below not done yet. above done up to "Find the person" in Robot Behaviour section!
        smach.StateMachine.add(
            "APPROACH_PERSON",
            smach_ros.SimpleActionState(
                "/approach_person",
                ApproachAction,
                goal_callbaack = lambda userdata, goal: create_move_goal(userdata.owner_room)
            ),
            transitions = {
                "succeeded": "MEET_OWNER",
                "aborted": "", #* ?
                "preempted": "" #* ?
            }
        )
    # ----------------------------------------------------------------------------

        smach.StateMachine.add(
            "PROCESS_REQUEST",
            smach.CBState(
                process_call_callback,
                outcomes=["done"],
                input_keys = ["..."],
                output_keys = ["...", "rotation_count"]
            ),
            transitions={
                "done": "GO_TO_PANTRY"
            },
            remapping = {
                "call": "call",
                "item": "item",
                "delivery_room": "delivery_room",
                "rotation_count": "rotation_count"
            }
        )


        smach.StateMachine.add(
            "GO_TO_PANTRY",
            smach_ros.SimpleActionState(
                "move_base",
                MoveBaseAction,
                goal = create_move_goal("pantry")
            ),
            transitions = {
                "succeeded": "ROTATE_PANTRY",
                "aborted": "GO_TO_LOBBY",
                "preempted": "GO_TO_LOBBY"
            }
        )


        smach.StateMachine.add(
            "ROTATE_PANTRY",
            smach.CBState(
                pantry_rotate_callback,
                outcomes=["rotated", "failed"]
            ),
            transitions = {
                "rotated": "DETECT_ITEM",
                "failed": "ROTATE_PANTRY"
            }
        )


        smach.StateMachine.add(
            "DETECT_ITEM",
            smach_ros.ServiceState(
                "/detect_frame",
                YOLOLastFrame,
                response_cb = detect_item_callback,
                outcomes = ["found", "not_found", "succeeded", "aborted", "preempted"],
                input_keys = ["item"],
                output_keys = ["message"]
            ),
            transitions={
                "found": "SAY_FOUND",
                "not_found": "ROTATE_PANTRY",
                "succeeded": "SAY_FOUND",
                "aborted": "GO_TO_LOBBY",
                "preempted": "GO_TO_LOBBY"
            },
            remapping={
                "item": "item",
                "message": "message"
            }
        )


        smach.StateMachine.add(
            "SAY_FOUND",
            smach.CBState(
                speaker_callback,
                outcomes = ["succeeded"],
                input_keys = ["message"]
            ),
            transitions = {
                "succeeded": "GO_TO_ROOM"
            },
            remapping = {
                "message": "message"
            }
        )


        smach.StateMachine.add(
            "GO_TO_ROOM",
            smach_ros.SimpleActionState(
                "move_base",
                MoveBaseAction,
                goal_cb = goal_callback,
                input_keys = ["delivery_room"]
            ),
            transitions = {
                "succeeded": "INSPECT_ROOM",
                "aborted": "GO_TO_LOBBY",
                "preempted": "GO_TO_LOBBY"
            },
            remapping = {
                "delivery_room": "delivery_room"
            }
        )

        smach.StateMachine.add(
            "INSPECT_ROOM",
            InspectRoom(),
            transitions={
                "inspecting": "DETECT_PERSON",
                "cleared": "GO_TO_FRONT_DESK"
            },
            remapping={
                "item": "item",
                "delivery_room": "delivery_room",
                "message": "message",
                "rotation_count": "rotation_count"
            }
        )

        smach.StateMachine.add(
            "DETECT_PERSON",
            smach_ros.ServiceState(
                "/detect_frame",
                YOLOLastFrame,
                response_cb=detect_person_callback,
                outcomes = ["found", "not_found", "succeeded", "aborted", "preempted"],
                input_keys = ["item"],
                output_keys = ["message", "rotation_count"],
            ),
            transitions={
                "found": "SAY_DELIVERING",
                "not_found": "INSPECT_ROOM",
                "succeeded": "SAY_FOUND",
                "aborted": "GO_TO_LOBBY",
                "preempted": "GO_TO_LOBBY"
            },
            remapping={
                "item": "item",
                "message": "message",
                "rotation_count": "rotation_count"
            }
        )


        smach.StateMachine.add(
            "SAY_DELIVERING",
            smach.CBState(
                speaker_callback,
                outcomes = ["succeeded"],
                input_keys = ["message"]
            ),
            transitions = {
                "succeeded": "CHECK_REQUESTS"
            },
            remapping = {
                "message": "message"
            }
        )


        smach.StateMachine.add(
            "GO_TO_FRONT_DESK",
            smach_ros.SimpleActionState(
                "move_base",
                MoveBaseAction,
                goal = create_move_goal("front_desk")
            ),
            transitions = {
                "succeeded": "SAY_FAILED",
                "aborted": "GO_TO_LOBBY",
                "preempted": "GO_TO_LOBBY"
            }
        )


        smach.StateMachine.add(
            "SAY_FAILED",
            smach.CBState(
                speaker_callback,
                outcomes = ["succeeded"],
                input_keys = ["message"]
            ),
            transitions = {
                "succeeded": "CHECK_REQUESTS"
            },
            remapping = {
                "message": "message"
            }
        )


        smach.StateMachine.add(
            "CHECK_REQUESTS",
            CheckRequests(request_handler),
            transitions = {
                "has_request": "PROCESS_CALL",
                "no_request": "GO_TO_LOBBY"
            },
            remapping = {
                "request": "request"
            }
        )


        smach.StateMachine.add(
            "GO_TO_LOBBY",
            smach_ros.SimpleActionState(
                "move_base",
                MoveBaseAction,
                goal = create_move_goal("lobby")
            ),
            transitions = {
                "succeeded": "AWAIT_CALL",
                "aborted": "GO_TO_LOBBY",
                "preempted": "GO_TO_LOBBY"
            }
        )

    sm.execute()

if __name__ == "__main__":
    rospy.init_node("main_node")
    global yolo_node
    yolo_node = Yolo()
    rospy.wait_for_service("/detect_frame")
    main()
