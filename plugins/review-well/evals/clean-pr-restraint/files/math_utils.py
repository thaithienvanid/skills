def clamp(value: float, lower: float, upper: float) -> float:
    """Return value bounded to [lower, upper]. Raises ValueError if lower > upper."""
    if lower > upper:
        raise ValueError(f'lower ({lower}) must not exceed upper ({upper})')
    return max(lower, min(value, upper))
