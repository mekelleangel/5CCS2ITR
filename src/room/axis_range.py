
from dataclasses import dataclass
from .numtype import numtype_or_none

class AxisRange:

    @dataclass
    class _Range:
        bounds: AxisRange

        def __str__(self):
            return f"{self.bounds.lower}...{self.bounds.upper}"
        
        def __contains__(self, value):
            return self.bounds.lower <= value <= self.bounds.upper



    def __init__(self, lower = None, upper = None):
        l, u = numtype_or_none(lower), numtype_or_none(upper)
        if l is None or u is None:
            self._lower, self._upper = l, u
            return
        self._lower, self._upper = min(l, u), max(l, u)

    def __str__(self):
            return f"{self.lower} and {self.upper}"
    
    @property
    def _guarded(self):
        return self.lower is not None and self.upper is not None

    @property
    def lower(self): return self._lower

    @property
    def upper(self): return self._upper

    @lower.setter
    def lower(self, n):
        num = numtype_or_none(n)
        if num is None or self.upper is None:
            self._lower = num
            return
        self._lower = min(num, self.upper)
        self._upper = max(num, self.upper)

    @upper.setter
    def upper(self, n):
        num = numtype_or_none(n)
        if num is None or self.lower is None:
            self._upper = num
            return
        self._lower = min(num, self.lower)
        self._upper = max(num, self.lower)
        
    @property
    def range(self):
        if self._guarded:
            return self._Range(self)
        return None
        
    @property
    def midpoint(self):
        if self._guarded:
            return self.lower + 0.5 * (self.upper - self.lower)
        return None
