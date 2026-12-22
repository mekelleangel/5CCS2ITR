#!/usr/bin/env python3
# coding=utf-8

import rospy
import smach
import smach_ros
from move_base_msgs.msg import MoveBaseAction

from itr_coursework.srv import Meet, Collect, FindObject
from itr_coursework.msg import YOLODetection
from itr.coursework.action import ApproachAction, ApproachGoal

from src import CallHandler
from src.navigator import Navigator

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
    navigator = Navigator()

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
                goal_callbaack = lambda userdata, goal: navigator.create_move_goal(userdata.owner_room)
                # goal = navigator.create_move_goal("owner_room")
            ),
            transitions = {
                "succeeded": "APPROACH_PERSON",
                "aborted": "AWAIT_CALL", #* what should it actually do?
                "preempted": "AWAIT_CALL" #* what should it actually do?
            }
        )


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
                input_keys = ["stamp"]
            ),
            transitions={
                "succeeded": "AWAIT_REQUEST",
            }
        )

        smach.StateMachine.add(
            "AWAIT_OBJECT_REQUEST",
            AwaitObjectRequest(),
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
                goal = MemoryNode.useful_observation #*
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
                "/camera/image/detections/last",
                YOLODetection,
                response_cb = detect_item_callback,
                outcomes = ["found", "not_found", "succeeded", "aborted", "preempted"],
                input_keys = ["object"]
            ),
            transitions={
                "found": "COLLECT_OBJECT",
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
                goal = navigator.create_move_goal("E")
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
                "found": "COLLECT_OBJECT",
                "not_found": "", #*
            }
        )

        smach.StateMachine.add(
            "COLLECT_OBJECT",
            smach_ros.ServiceState(
                "packing/collect",
                Collect,
                request_cb = make_collect_request_callback,
                response_cb = make_collect_response_callback,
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
                goal_callbaack = lambda userdata, goal: navigator.create_move_goal(userdata.owner_room)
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


    sm.execute()

if __name__ == "__main__":
    rospy.init_node("main_node")
    global yolo_node
    yolo_node = Yolo()
    rospy.wait_for_service("/detect_frame")
    main()
