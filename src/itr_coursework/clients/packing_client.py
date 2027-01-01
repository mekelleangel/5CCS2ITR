
class PackingClient:
    def __init__(self):
        self.meet_proxy = 0
        self.collect_proxy = 0
        self.find_owner_proxy = 0

    def meet(self, image_stamp):
        """Call /packing/meet using a fresh person image timestamp"""

    def collect(self, object_name, image_stamp):
        """Call /packing/collect while stationary with the object visible"""

    def find_owner(self):
        """Call /find_owner to get owner's saved position from memory"""