"""Checks the running dog in public/style.css, for the wide layout and for phones.

A paw on the ground must move back exactly as fast as the dog moves forward, or it seems to slide. And
the leaps have to fit the way between the Mac and the house. Lengths are in units of the dog, times are
parts of one leap.
"""
import re
import sys
from math import cos, pi, radians, sin
from pathlib import Path

CSS = (Path(__file__).parent.parent / "public" / "style.css").read_text()
UPPER, LOWER = 5, 12.5  # Lengths of the leg parts, down to the middle of the paw
JOINT_Y, PAW_Y = 59.9, 77.4  # Where a leg turns, and the paw on the ground
PIVOT_X, PIVOT_Y = -2, 52  # The body tilts around this point.
LEAPS = {"wide": 3.35, "phone": 2.35}
LEGS = {"front": (11, 0.40, 0.60), "hind": (-30, 0.70, 1.00)}  # Joint, and when the paw is on the ground
SLIDE, HEIGHT, WAY = 3, 4, 1  # How much is not visible


def places(layout):
    block = [b for b in re.findall(r"\.scene \{([^}]*--stride[^}]*)\}", CSS)][layout == "phone"]
    values = {name: float(value) for name, value in re.findall(r"--([\w-]+): ([\d.]+)(?:px|s)?;", block)}
    return {"gone": float(re.search(r"--gone: ([\d.]+)px", CSS)[1]), **values}


def angle(layout, leg, part, time):
    rule = re.search(rf"@keyframes {layout}-{leg}-{part} \{{(.*)\}}", CSS)[1]
    keys = [(float(t) / 100, float(a)) for t, a in re.findall(r"([\d.]+)% \{ transform: rotate\((-?[\d.]+)deg\)", rule)]
    for (t1, a1), (t2, a2) in zip(keys, keys[1:]):
        if t1 <= time <= t2:
            return radians(a1 + (a2 - a1) * (time - t1) / (t2 - t1))


def paw(layout, leg, joint_x, stride, time):
    """Where the paw is along the way, and how high above the ground."""
    top = angle(layout, leg, "upper", time)
    low = top + angle(layout, leg, "lower", time)
    x = joint_x - UPPER * sin(top) - LOWER * sin(low) - PIVOT_X
    y = JOINT_Y + UPPER * cos(top) + LOWER * cos(low) - PIVOT_Y
    rise, tilt = -1.2 - 4 * cos(2 * pi * (time - 0.17)), radians(-7 * cos(2 * pi * (time + 0.06)))
    return x * cos(tilt) - y * sin(tilt) + PIVOT_X + stride * time, PAW_Y - (x * sin(tilt) + y * cos(tilt) + PIVOT_Y + rise)


fine = True
for layout, leaps in LEAPS.items():
    p = places(layout)
    way, needed = abs(p["house"] - p["mac"]), p["size"] * (p["gone"] + p["stride"] * (leaps + 0.285))
    print(f"{layout}: the way is {way:.0f}, the leaps need {needed:.0f}")
    fine &= abs(way - needed) <= WAY
    for leg, (joint_x, start, end) in LEGS.items():
        steps = [paw(layout, leg, joint_x, p["stride"], start + (end - start) * i / 20) for i in range(21)]
        slide = max(x for x, _ in steps) - min(x for x, _ in steps)
        height = max(abs(y) for _, y in steps)
        print(f"  {leg} paw: slides {slide:.1f}, is up to {height:.1f} away from the ground")
        fine &= slide <= SLIDE and height <= HEIGHT
sys.exit(None if fine else "The dog slides, or its leaps don't fit the way.")
