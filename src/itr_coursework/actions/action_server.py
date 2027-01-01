
from navigation import OdometryTracker

'''
Receive goal
     │
     ▼
Check cancellation
     │
     ▼
Person visible? ── No ──► Rotate and search
     │                         │
    Yes                   Full turn?
     │                         │
     ▼                         └──► Failure
Approach person
     │
     ▼
Distance between 0.5 and 1.0 m?
     │
    Yes
     │
     ▼
Stop with person in view
     │
     ▼
Return success, distance, image timestamp


'''

class ActionServer:
    def __init__(self):
        '''
        self.action_server
        self.person_source
        self.velocity_controller
        self.odom = OdometryTracker()
        self.feedback_rate
        self.target_distance = 0.75
        self.search_start_yaw
        self.last_person_stamp
        self.lock
        '''

    def execute(self, goal):
        """Run the action for a received goal"""

    def search_for_person(self):
        """Rotate until a person is detected or a full turn is completed"""

    def approach_person(self):
        """Move towards the detected person"""

    def publish_feedback(self, estimate):
        """Report distance and bearing at least twice per second"""

    def check_preemption(self):
        """Detect cancellation and stop"""

    def finish_success(self, estimate):
        """Return the provided successful result"""

    def finish_failure(self):
        """Stop and report failure"""

    def finish_preempted(self):
        """Stop and mark the action preempted"""

