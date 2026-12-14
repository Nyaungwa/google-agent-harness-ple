"""Unit-safe calculator. Dropped unit conversions are a known failure mode."""
import pint

_ureg = pint.UnitRegistry()


def evaluate(expr: str) -> str:
    """Examples: '12 ft to m', '5 kN / (2 m**2) to kPa', '3 * 4 inch to cm'."""
    if " to " in expr:
        lhs, target = expr.rsplit(" to ", 1)
        q = _ureg.Quantity(_ureg.parse_expression(lhs)).to(target.strip())
    else:
        q = _ureg.Quantity(_ureg.parse_expression(expr))
    return f"{q:~.6gP}"
