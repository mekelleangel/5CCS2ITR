
from fractions import Fraction
import math
import numbers


class NumType(float):
    def __new__(cls, n):
        """
        Custom datatype to use internally in AxisRange, so I can ensure always working
        with numerals
        """

        if isinstance(n, bool):
            raise NumTypeError(n)

        if isinstance(n, numbers.Real):
            if math.isnan(n):
                raise NumTypeError(n)
            return super().__new__(cls, float(n))

        if isinstance(n, str):
            cleaned = n.strip().replace(",", "")
            if not cleaned:
                raise NumTypeError(n)

            # Try standard float/int strings first (handles "42", "-2.5", "inf", "-0.0")
            try:
                val = float(cleaned)
                if math.isnan(val):
                    raise NumTypeError(n)
                return super().__new__(cls, float(val))
            except ValueError:
                pass

            # Fall back to fractions like "1/2" or "-3/4"
            try:
                return super().__new__(cls, float(Fraction(cleaned)))
            except (ValueError, ZeroDivisionError):
                raise NumTypeError(n)

        raise NumTypeError(n)


class NumTypeError(TypeError):
    def __init__(self, bad_value):
        self.bad_value = bad_value
        super().__init__(
            f"Cannot cast non-numeral '{bad_value!r}' of type {type(bad_value).__name__} as NumType"
        )


def numtype_or_none(n):
    if n is None:
        return None
    return NumType(n)