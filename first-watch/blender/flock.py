"""Three gliding gulls. The elbow, wrist and primary feathers define the silhouette."""

from math import cos, sin, pi, tau, radians
from mathutils import Vector as V
from atelier import Mesh
from harbor import SKY, pigment, anchor, attach
from pilgrim import spline


def body(root, i):
    m = Mesh("Gull  /  ivory body", SKY)
    shape = [
        (-0.236, 0.022, 0.023, 0.009),
        (-0.163, 0.054, 0.053, -0.007),
        (-0.061, 0.077, 0.077, -0.019),
        (0.027, 0.076, 0.081, -0.017),
        (0.113, 0.066, 0.073, -0.007),
        (0.174, 0.051, 0.054, 0.026),
        (0.208, 0.051, 0.047, 0.061),
        (0.251, 0.039, 0.039, 0.065),
        (0.271, 0.016, 0.016, 0.068),
    ]
    rows = []
    for j in range(33):
        y, r, d, z = [spline(s, j / 32) for s in zip(*shape)]
        rows.append([(cos(k * tau / 24) * r, y, z + sin(k * tau / 24) * d) for k in range(24)])
    m.grid(rows, "Chalk", True, True, True, True)
    for s in (-1, 1):
        m.ellipsoid((s * 0.043, 0.23, 0.082), (0.0068, 0.0087, 0.0088), "Ink")
        m.rod((s * 0.024, -0.103, -0.034), (s * 0.02, -0.223, -0.037), 0.007, "Ochre", 8)
    m.rod((0, 0.256, 0.065), (0, 0.347, 0.061), 0.021, "Bill", 10, 0.006)
    m.rod((0, 0.338, 0.065), (0, 0.351, 0.048), 0.009, "Bill", 8, 0.003)
    m.grid(
        [
            [(s * 0.052, -0.172, 0.015) for s in (-1, 0, 1)],
            [(s * 0.099, -0.327 + 0.036 * abs(s), 0.007) for s in (-1, 0, 1)],
        ],
        "Chalk",
    )
    attach(m.commit(), root)
    for s in [-1, 1]:
        m = Mesh("Gull  /  primaries", SKY)
        points = [
            (0.042, 0.029, 0.017, 0.122),
            (0.142, 0.012, 0.088, 0.117),
            (0.279, 0.029, 0.178, 0.109),
            (0.407, 0.069, 0.218, 0.094),
            (0.517, 0.076, 0.204, 0.081),
            (0.626, 0.029, 0.165, 0.062),
            (0.723, -0.046, 0.121, 0.036),
            (0.809, -0.118, 0.065, 0.002),
        ]

        def wing(t, a):
            x, y, z, d = [spline(row, t) for row in zip(*points)]
            return V((s * x, y + d * cos(a) * 1.142, z + 0.142 * d * sin(a) - 0.069 * d * cos(a) ** 2))

        rows = [[wing(j / 52, k * tau / 18) for k in range(18)] for j in range(53)]

        def band(a, b):
            if b >= 39 and b < 50:
                return "Quill"
            if b >= 49:
                return "Chalk"
            if 11 <= a <= 15:
                return "Dove"
            return "Chalk"

        m.grid(rows, band, True, True, s < 0, True)
        for k in range(7):
            p = wing(0.508 + k * 0.058, pi)
            q = wing(0.543 + k * 0.058, pi)
            m.poly(
                [p, q, q + V((s * 0.073, -0.049, -0.026)), p + V((s * 0.038, -0.041, -0.016))],
                "Quill" if k >= 4 else "Chalk",
            )
        ob = attach(m.commit(), root)
        ob.rotation_euler.y = s * radians([3, 5, -3][i])
        mod = ob.modifiers.new("Feather edge", "SOLIDIFY")
        mod.thickness = 0.004


def build():
    pigment("Chalk", "f5c492", "fff6d9", 12.0, 0.62, glow=0.394, trans=0.122)
    pigment("Dove", "797788", "a0a4b2", 5, 0.773, glow=0.117)
    pigment("Quill", "282436", rough=0.817)
    pigment("Bill", "e49524", rough=0.57)
    for j, (x, y, z, bank, yaw, h) in enumerate(
        [
            (2.91, 43.83, 16.46, 27, -24, 1.203),
            (7.24, 63.93, 19.31, 17, -7, 1.083),
            (10.96, 75.14, 19.639, -12, 14, 1.048),
        ]
    ):
        p = anchor("Trade wind " + str(j + 1), SKY, (x, y, z), radians(yaw))
        p.rotation_euler.y = radians(bank)
        p.scale = (h,) * 3
        body(p, j)
