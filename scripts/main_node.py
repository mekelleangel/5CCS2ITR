#!/usr/bin/env python3
# coding=utf-8

import rospy
import smach
import smach_ros
from move_base_msgs.msg import MoveBaseAction

from itr_coursework.srv import Meet, FindObject
from itr.coursework.action import ApproachAction, ApproachGoal

from src import CallHandler
from src.navigator import create_move_goal

from src.states import (
    AwaitCall,
    SearchRoom,
    CheckRequests,
)

from src.callbacks import (
    activation_callback,
    meet_request_callback,
    speaker_callback,
    rotate_callback,
    detect_item_callback,
    detect_person_callback,
    goal_callback
)



'''
CANT MAKE OWN TOPICS!!!! #*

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
                "received": "ACTIVATE"
            },
            remapping = {
                "owner_room": "owner_room"
            }
        )

        smach.StateMachine.add(
            "ACTIVATE",
            smach.CBState(
                activation_callback,
                outcomes = ["succeeded"],
            ),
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
                "succeeded": "APPROACH_PERSON",
                "aborted": "AWAIT_CALL", #* what should it actually do?
                "preempted": "AWAIT_CALL" #* what should it actually do?
            }
        )


    # ----------------------------------------------------------------------------
        # gonna figure out Approach.action server shit later icl
        smach.StateMachine.add(
            "APPROACH_PERSON",
            smach_ros.ServiceState(
                "/approach_person",
                ApproachAction,
                goal = ApproachGoal(),
                result_slots = ["distance", "last_seen"],
            ),
            transitions={
                "succeeded": "MEET",
                "aborted": "", #*
                "preempted": "" #*
            }
        )


        smach.StateMachine.add(
            "MEET",
            smach_ros.ServiceState(
                "/packing/meet",
                Meet,
                request_cb = meet_request_callback,
                response_cb = meet_response_callback,
                input_keys = ["stamp"]
            ),
            transitions={
                "succeeded": "AWAIT_REQUEST",
            }
        )

        smach.StateMachine.add(
            "AWAIT_REQUEST",
            AwaitRequest(),
            transitions={
                "seen": "GO_TO_POSE",
                "not_seen": "GO_TO_ROOM_E",
            }
        )


        smach.StateMachine.add(
            "GO_TO_POSE",
            smach_ros.SimpleActionState(
                "move_base",
                MoveBaseAction,
                goal = create_move_goal("")
            ),
            transitions = {
                "succeeded": "DETECT_OBJECT",
                "aborted": "", #*
                "preempted": "" #*
            }
        )


        smach.StateMachine.add(
            "DETECT_OBJECT",
            smach_ros.ServiceState(
                "/detect_frame",
                YOLOLastFrame,
                response_cb = detect_item_callback,
                outcomes = ["found", "not_found", "succeeded", "aborted", "preempted"],
                input_keys = ["object"]
            ),
            transitions={
                "found": "APPROACH_OBJECT",
                "not_found": "", #*
                "succeeded": "", #*
                "aborted": "", #*
                "preempted": "" #*
            },
        )


        smach.StateMachine.add(
            "GO_TO_ROOM_E",
            smach_ros.SimpleActionState(
                "move_base",
                MoveBaseAction,
                goal = create_move_goal("")
            ),
            transitions = {
                "succeeded": "SEARCH_ROOM",
                "aborted": "", #*
                "preempted": "" #*
            }
        )


        smach.StateMachine.add(
            "SEARCH_ROOM",
            search_cc, # move around the room while using YOLO
            transitions={
                "found": "MOVE_TO_COLLECTION_POSITION",
                "not_found": "", #*
            }
        )

        smach.StateMachine.add(
            "MOVE_TO_COLLECTION_POSITION",
            smach_ros.SimpleActionState(
                "move_base",
                MoveBaseAction,
                goal = create_move_goal("")
            ),
            transitions = {
                "succeeded": "COLLECT_OBJECT",
                "aborted": "", #*
                "preempted": "" #*
            }
        )

        smach.StateMachine.add(
            "COLLECT_OBJECT",
            smach_ros.ServiceState(
                "packing/collect",
                Collect,
                request_cb = make_collect_request,
                response_cb = make_collect_response,
            ),
            transitions={
                "succeeded": "DELIVER_OBJECT",
                "aborted": "", #*
                "preempted": "" #*
            }
        )


        smach.StateMachine.add(
            "GO_TO_DELIVERY_ROOM",
            smach_ros.SimpleActionState(
                "move_base",
                MoveBaseAction,
                goal = create_move_goal("")
            ),
            transitions = {
                "succeeded": "DELIVER_OBJECT",
                "aborted": "", #*
                "preempted": "" #*
            }
        )

        # Uses approach person again, set goal as the stored location of the person

        smach.StateMachine.add(
            "DELIVER_OBJECT",
            smach.CBState(
                speaker_callback,
                outcomes = ["succeeded"],
                input_keys = ["message"]
            ),
            transitions = {
                "succeeded": "finished"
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
