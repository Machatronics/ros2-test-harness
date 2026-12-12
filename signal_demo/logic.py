"""Pure command logic, no ROS imports."""


def scale_command(value, center=0.0, half_range=1.0, gain=1.5, deadzone=0.05, limit=1.0):
    """Return a command from value: normalise, apply deadzone, gain and saturation."""
    err = (value - center) / half_range
    if abs(err) < deadzone:
        return 0.0
    return max(-limit, min(limit, gain * err))
