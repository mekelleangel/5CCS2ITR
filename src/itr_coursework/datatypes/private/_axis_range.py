
from dataclasses import dataclass
from ._numtype import NumTypeError, NumType

class AxisRange:

    @dataclass
    class _Range:
        bounds: "AxisRange"

        def __str__(self):
            return f"{self.bounds.lower}...{self.bounds.upper}"
        
        def __contains__(self, v):
            try:
                value = NumType(v)
            except NumTypeError:
                return False
            return self.bounds.lower <= value <= self.bounds.upper



    def __init__(self, lower = None, upper = None):
        self._set_bounds(lower, upper)

    def __repr__(self):
        return f"AxisRange(lower={self.lower!r}, upper={self.upper!r})"

    def __str__(self):
        return f"{self.lower} and {self.upper}"

    def _set_bounds(self, l, u):
        lower, upper = NumType.or_none(l), NumType.or_none(u)
        if lower is None or upper is None:
            self._lower, self._upper = lower, upper
        else:
            self._lower, self._upper = min(lower, upper), max(lower, upper)
        
    @property
    def _guarded(self):
        return self.lower is not None and self.upper is not None

    @property
    def lower(self): return self._lower

    @property
    def upper(self): return self._upper

    @lower.setter
    def lower(self, n):
        self._set_bounds(n, self._upper)

    @upper.setter
    def upper(self, n):
        self._set_bounds(self._lower, n)
        
    @property
    def range(self):
        if self._guarded:
            return self._Range(self)
        return False
        
    @property
    def midpoint(self):
        if not self._guarded:
            return None
        return NumType(self.lower + 0.5 * (self.upper - self.lower))