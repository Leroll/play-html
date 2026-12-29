"""A cut, folded wool cape. The clasp, edge piping and inlaid compass move with the hem."""

from math import sin, cos, tau, pi, exp
import numpy as np
from mathutils import Vector as V
from atelier import Mesh, SET, lerp
from harbor import ANCHORS, MAN, attach, star, pigment


def drape(u, t):
    # Cross section of the cloth from the windward edge to the leeward shoulder.
    x = (
        0.389 * (u - 0.5) * (1.0 - t)
        + t * (-1.385 + 1.143 * u)
        + 0.139 * sin(t * pi) * (u - 0.731)
        + 0.055 * sin(t * pi * 1.423) * sin(u * 4.318)
    )
    y = -0.061 - 0.112 * sin(pi * u) - (0.583 + 0.152 * sin(pi * u)) * t**0.77 - 0.079 * sin(t * pi)
    z = 1.481 - 0.061 * sin(pi * u) * (1.0 - t)
    z = lerp(z, 0.503 + 0.297 * (1 - u) ** 3 + 0.043 * sin(2.59 * tau * u - 0.262), t)
    # The air lifts the leading edge and throws a broad diagonal fold into the red field.
    d = sin(t * pi)
    z += (
        0.101 * d * (1 - u) ** 2 + 0.031 * t * sin(5 * u + 4.648 * t) - 0.064 * sin(pi * t * 2) * (1.0 - u) ** 2
    )
    x += 0.044 * t**2.94 * cos(2.7 * tau * u + 0.682)
    phase = u * tau * 2.492 - 1.685 * t + 0.625 * sin(pi * t * 1.151 + 0.627)
    wave = sin(phase) + 0.174 * sin(2 * phase - 0.246)
    amp = (0.016 + 0.094 * t**1.17) * (0.958 + 0.129 * cos(4 * u - 3 * t))
    patch = exp(-(((u - 0.546) / 0.267) ** 4) - ((t - 0.562) / 0.258) ** 4)
    y += amp * (1.0 - patch * 0.82) * wave + 0.021 * t * sin(19 * u - 3 * t) - 0.069 * t**2
    z += 0.026 * t * wave * (1.0 - patch * 0.778)
    y += 0.084 * t**3 * cos(pi * u)
    return V((x * SET.get("billow", 1), y, z))


def build():
    root = ANCHORS["Courier"]
    pigment(
        "Royal wool",
        "971027",
        "c91b29",
        2.88,
        0.766,
        0.008,
        silk=0.076,
        glow=0.092,
        trans=0.096,
        bump=0.00074,
        grain=112,
    )
    pigment("Hem piping", "a92b22", "dc602c", 3.023, 0.541, 0.331, silk=0.112, glow=0.138)
    m = Mesh("Cloak  /  field of red", MAN)
    steps = 124
    m.grid(
        [[drape(j / steps, i / 90) for j in range(steps + 1)] for i in range(91)],
        "Royal wool",
        True,
        False,
        True,
    )
    ob = attach(m.commit(), root)
    mod = ob.modifiers.new("Turned cloth", "SOLIDIFY")
    mod.thickness = 0.006
    mod.offset = 0
    m = Mesh("Cloak  /  bias cut and piping", MAN)
    for u in (0, 1):
        m.line([drape(u, i / 144) for i in range(145)], 0.0052, "Hem piping", 10)
    m.line([drape(j / 169, 1) for j in range(170)], 0.0052, "Hem piping", 10)
    # Invert the mean tangent in the x/z plane, so the star doesn't shear into a diamond.
    u, t = 0.546, 0.562

    def xz(p):
        return np.array([p.x, p.z])

    center = xz(drape(u, t))
    inv = np.linalg.inv(
        np.stack(
            (
                (xz(drape(u + 0.04, t)) - xz(drape(u - 0.04, t))) / 0.08,
                (xz(drape(u, t + 0.04)) - xz(drape(u, t - 0.04))) / 0.08,
            ),
            axis=1,
        )
    )
    for s in (-1, 1):

        def on_fabric(dx, dz):
            dest = center + [dx, dz]
            h, v = (u, t) + inv @ [dx, dz]
            for _ in range(6):
                h, v = (h, v) + inv @ (dest - xz(drape(h, v)))
            pos = drape(h, v)
            normal = (drape(h + 0.001, v) - pos).cross(drape(h, v + 0.001) - pos).normalized()
            return pos + 0.006 * s * normal

        star(m, on_fabric, 0.164, 0.185, "Thread", "Saffron", -0.192)
    attach(m.commit(), root)
