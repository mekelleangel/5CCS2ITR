
from fractions import Fraction
import math
import numbers


class NumTypeError(TypeError):
    def __init__(self, bad_value):
        self.bad_value = bad_value
        super().__init__(
            f"Cannot cast non-numeral {bad_value!r} of type {type(bad_value).__name__} as NumType"
        )


class NumType(float):
    def __new__(cls, n):
        """
        Custom datatype to use internally in AxisRange, so I can ensure always working
        with numerals
        """
        if type(n) is cls:
            return n
        
        if isinstance(n, bool):
            raise NumTypeError(n)
        
        if isinstance(n, numbers.Real):
            val = float(n)

        elif isinstance(n, str):
            cleaned = n.strip().replace(",", "")
            if not cleaned:
                raise NumTypeError(n)
            # Try standard float/int strings first (handles "42", "-2.5", "inf", "-0.0")
            try:
                val = float(cleaned)
            except ValueError:
                # Fall back to fractions like "1/2" or "-3/4"
                try:
                    val = float(Fraction(cleaned))
                except (ValueError, ZeroDivisionError) as e:
                    raise NumTypeError(n) from e

        else:
            raise NumTypeError(n)
        
        if math.isnan(val):
            raise NumTypeError(n)

        return super().__new__(cls, val)


    @classmethod
    def or_none(cls, n):
        if n is None:
            return None
        if type(n) is cls:
            return n
        return cls(n)