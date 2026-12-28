"""Prints the leg angles of the running dog for public/style.css.

A foot on the ground must move back exactly as fast as the dog moves forward, or it seems to slide.
This is not possible to guess, so the angles of both leg parts are worked out from the path of the
foot. Run it again after a change to a stride, to the length of the legs, or to the keyframes "bounce"
and "pitch". Lengths are in units of the dog, times are parts of one leap. The dog takes off at 0 and
lands at 0.35.
"""
from math import acos, atan2, cos, degrees, hypot, pi, radians, sin

STRIDES = {"wide": 68.7, "phone": 48.2}  # Length of a leap, --stride divided by --size
UPPER, LOWER = 13, 12.5  # Lengths of the leg parts, down to the middle of the paw
JOINT_Y, PAW_Y = 55, 77.4  # Hip or shoulder, and the paw on the ground
PIVOT_X, PIVOT_Y = -2, 52  # The body tilts around this point.
TAKE_OFF, LANDING = 0, 0.35


def body(time):
    """How far the body is moved up or down, and how much it is tilted."""
    return -1.2 - 4 * cos(2 * pi * (time - 0.17)), -7 * cos(2 * pi * (time + 0.06))


def angles(time, joint_x, forward, height, knee):
    """Angles of both leg parts for a foot. The knee points forward (1) or back (-1)."""
    rise, tilt = body(time)
    x, y, tilt = joint_x + forward - PIVOT_X, PAW_Y - height - rise - PIVOT_Y, radians(tilt)
    x, y = x * cos(tilt) + y * sin(tilt) + PIVOT_X - joint_x, y * cos(tilt) - x * sin(tilt) + PIVOT_Y - JOINT_Y
    length = min(hypot(x, y), (UPPER + LOWER) * 0.999)
    top = acos((UPPER**2 + length**2 - LOWER**2) / (2 * UPPER * length))
    bend = pi - acos((UPPER**2 + LOWER**2 - length**2) / (2 * UPPER * LOWER))
    return degrees(atan2(-x, y) - knee * top), degrees(knee * bend)


def on_ground(start, end, stride):
    """From half the way in front of the joint to half the way behind it."""
    way = (end - start) * stride
    return [(start + (end - start) * i / 4, way * (0.5 - i / 4), 0) for i in range(5)]


def legs(stride):
    """Time, how far the foot is in front of its joint, height above the ground."""
    k = stride / 72
    front = on_ground(0.35, 0.60, stride) + [
        (0.70, -13 * k, 5), (0.82, -7 * k, 11), (0.95, 4 * k, 12), (1.08, 12 * k, 10), (1.20, 16 * k, 6), (1.28, 14 * k, 2.5)]
    hind = on_ground(0.68, 1.00, stride) + [
        (1.09, -18 * k, 4), (1.19, -20 * k, 8), (1.30, -16 * k, 11), (1.42, -6 * k, 12), (1.52, 5 * k, 9), (1.61, 12 * k, 4)]
    for name, joint_x, knee, path in ("front", 11, -1, front), ("hind", -30, 1, hind):
        yield name, sorted((time % 1, *angles(time % 1, joint_x, forward, height, knee)) for time, forward, height in path)


def at(keys, time, part):
    """An angle between two keyframes."""
    around = [(keys[-1][0] - 1, *keys[-1][1:]), *keys, (keys[0][0] + 1, *keys[0][1:])]
    for a, b in zip(around, around[1:]):
        if a[0] <= time <= b[0]:
            return a[part] + (b[part] - a[part]) * (time - a[0]) / (b[0] - a[0])


for layout, stride in STRIDES.items():
    print(f"\n/* {layout}: {stride} */")
    for name, keys in legs(stride):
        for part, label in (1, "upper"), (2, "lower"):
            frames = [(time, angle[part - 1]) for time, *angle in keys if 0 < time < 1]
            frames = [(0, at(keys, 0, part)), *frames, (1, at(keys, 1, part))]
            print(f"@keyframes {layout}-{name}-{label} {{ " + " ".join(
                f"{time * 100:.0f}% {{ transform: rotate({angle:.0f}deg); }}" for time, angle in frames) + " }")
            print(f"  take-off {at(keys, TAKE_OFF, part):.0f}deg, landing {at(keys, LANDING, part):.0f}deg, "
                  f"still picture {at(keys, 0.17, part):.0f}deg")
print("\nBody at take-off and landing (up or down, tilt):", *(f"{m:.1f} {t:.1f}" for m, t in (body(TAKE_OFF), body(LANDING))))
