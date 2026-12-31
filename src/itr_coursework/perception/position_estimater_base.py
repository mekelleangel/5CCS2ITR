"""
An abstract class to provide a common interface for estimating the person's distance and bearing
"""
import threading
from abc import ABC, abstractmethod

from datatypes import PositionEstimate

class BasePositionEstimater(ABC):
    def __init__(self):
        self.lock = threading.Lock()
        self.latest_estimate: PositionEstimate | None = None

    @abstractmethod
    def get_position(self):
        """Abstract method returning a person estimate or None"""

    def is_fresh(self, max_age):
        """Check whether the estimate is recent enough"""

    def clear(self):
        """Discard stale estimates"""