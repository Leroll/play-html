"""The First Watch. Contrapposto, sword and wind-swept mantle modelled in local metres."""

from math import cos, sin, pi, radians, tau, sqrt, atan2
from random import Random
from pathlib import Path
from mathutils import Vector as V, Matrix
import numpy as np
from atelier import SET, M, Mesh, indexed_mesh, shader, connect, lerp
from harbor import MONUMENT, BRIDGE, TREES, STATUE, HERO_HEIGHT, E, N, Z, anchor, attach, frame, rgb
from pilgrim import spline, ring

C = "Marble"
L = "Marble  /  polished"
D = "Marble  /  shade"
T = "Alabaster"
Q = "Pale vein"
HANDS = V((0, 0.479, 0))


def materials():
    for name, a, b, k in [
        (C, "c19e82", "f6e6d6", 0.762),
        (L, "d1b49b", "fff2da", 0.567),
        (D, "ad8e7b", "dec5ae", 0.713),
        (Q, "bf9a79", "eaccaa", 0.524),
        (T, "e9c083", "ffe7b2", 0.427),
    ]:
        g, ps = shader(name, rgb(b), k)
        p = g.vm("SCALE", g.geom(), 0.084)
        chisel = g.vm("MULTIPLY", p, (1.8, 1.38, 4.2))
        n = g.noise(chisel, 1.46, 4, 0.524, 0.346)
        fine = g.noise(p, 39.0, 3.0, 0.583, 0.128)
        ore = g.mix(rgb(a), rgb(b), g.ramp01(n, 0.259, 0.748))
        ao = g.node("ShaderNodeAmbientOcclusion", {"Distance": 2.177}, samples=4).outputs["AO"]
        block = g.noise(g.vm("MULTIPLY", p, (1.4, 1.0, 0.87)), 8.0, 2.684, 0.473, 0.187)
        vein = g.math("ABSOLUTE", g.add(g.mul(n, 0.734), g.add(g.mul(block, 0.266), -0.58)))
        groove = g.mul(g.ramp01(vein, 0.025, 0.004), g.ramp01(block, 0.49, 0.68))
        ore = g.mix(ore, g.vm("MULTIPLY", ore, (0.69, 0.544, 0.445)), g.mul(groove, 0.433))
        col = g.mix(g.vm("MULTIPLY", ore, (0.604, 0.481, 0.494)), ore, ao)
        connect(g.nt, ps.inputs["Base Color"], col)
        chink = g.noise(g.vm("MULTIPLY", p, (16.12, 21.0, 3.63)), 9.3, 2.11, 0.46, 0.29)
        strike = g.bump(g.add(g.mul(groove, -0.218), block), 0.211, 0.23)
        strike = g.bump(chink, 0.178, 0.026, strike)
        connect(g.nt, ps.inputs["Normal"], g.bump(fine, 0.232, 0.036, strike))
        connect(g.nt, ps.inputs["Emission Color"], ore)
        ps.inputs["Emission Strength"].default_value = 0.019
        M[name].cycles.emission_sampling = "NONE"
        g.finish(ps.outputs[0])


def stairs(m, a, b, breadth, label="Cream", rails=True):
    d = V(b) - V(a)
    count = max(1, round(abs(d.z) / 0.174))
    ang = atan2(d.y, d.x)
    edge = V((-sin(ang), cos(ang), 0))
    for i in range(count):
        p = V(a) + d * (i + 0.5) / count
        z = p.z + 0.5 * d.z / count
        p.z = (z - 2.33) / 2
        m.box(p, (d.xy.length / count + 0.011, breadth, z + 2.33), label, ang)
    if rails:
        for s in (-1, 1):
            pts = []
            for i in [0, 1]:
                p = V(a) + d * i + edge * (breadth * 0.5 + 0.192) * s
                pts.append(
                    [
                        tuple(p + t * edge + Z * h)
                        for t, h in [(-0.248, -0.527), (0.248, -0.527), (0.248, 0.89), (-0.248, 0.89)]
                    ]
                )
                m.box(p + Z * 0.43, (0.774, 0.866, 1.255), "Lime", ang)
                m.box(p + Z * 1.03, (1.024, 1.038, 0.166), "Moulding", ang)
            m.grid(pts, "Stone", False, True, cap=True)
            m.rod(
                V(a) + edge * (breadth * 0.5 + 0.192) * s + Z * 0.89,
                V(b) + edge * (breadth * 0.5 + 0.192) * s + Z * 0.89,
                0.383,
                "Cream",
                4,
            )


def precinct():
    m = Mesh("Tide stair  /  the causeway", BRIDGE)
    # The bridge terminates at a level forecourt. The foreshore stair reaches the same level.
    z = 16.215
    m.box((51.02, 185.78, (z - 4.91) / 2), (13.1, 10.336, z + 4.91), "Stone", radians(-2.5))
    m.box((51.02, 185.78, z - 0.201), (13.119, 10.464, 0.403), "Terrace", radians(-2.5))
    # The concave corner fits around the upper flight. Continuing this wall as
    # a rectangle would cover the steps halfway up from the landing.
    ring = [
        (43.65, 159.38),
        (50.239, 163.034),
        (53.391, 157.368),
        (61.86, 157.368),
        (61.86, 173.25),
        (51.95, 176.61),
        (51.95, 185.21),
        (43.65, 185.21),
    ]
    for lo, hi, material in [
        (-3.774, z - 0.509, "Stone"),
        (z - 0.523, z - 0.288, "Cream"),
        (z - 0.301, z, "Terrace"),
    ]:
        m.grid([[(x, y, h) for x, y in ring] for h in (lo, hi)], material, False, True, cap=True)

    def parapet(a, b):
        x, y = a
        dx, dy = b[0] - x, b[1] - y
        length = sqrt(dx * dx + dy * dy)
        angle = atan2(dy, dx)
        for dh, h, w, key in [(0.428, 0.921, 0.472, "Lime"), (0.918, 0.164, 0.618, "Cream")]:
            m.box((x + dx * 0.5, y + dy * 0.5, z + dh), (length + 0.143, w, h), key, angle)

    parapet((43.82, 159.676), (43.82, 182.211))
    parapet((43.82, 159.676), (50.239, 163.034))
    parapet((53.391, 157.54), (61.65, 157.54))
    parapet((61.65, 157.54), (61.65, 166.84))
    for x, y in [(43.82, 159.676), (61.65, 157.54)]:
        m.box((x, y, z + 0.506), (0.751, 0.751, 1.068), "Lime")
        m.box((x, y, z + 1.064), (0.886, 0.886, 0.166), "Moulding")
    # Two flights are separated by a landing, leaving the steps legible from across the bay.
    a = V((32.36, 149.12, 1.071))
    b = V((40.133, 153.54, 7.658))
    m.box((37.88, 151.7, -1.129), (16.95, 14.58, 4.42), "Stone", radians(-6))
    m.box((37.88, 151.7, 0.99), (17.112, 14.78, 0.23), "Moulding", radians(-6))
    stairs(m, a, b, 6.14)
    m.box((41.452, 154.348, 2.971), (3.267, 7.5, 9.388), "Lime", radians(29.61))
    stairs(m, (42.78, 155.16, 7.657), (51.812, 160.214, z), 6.14)
    for s in (-1, 1):
        parapet_mid = V((41.47, 154.31, 8.053)) + V((-0.49, 0.871, 0)) * s * 3.26
        m.box(parapet_mid, (3.18, 0.456, 0.938), "Stone", radians(30.11))
        m.box(parapet_mid + Z * 0.516, (3.18, 0.579, 0.17), "Cream", radians(30.11))
    stairs(m, (57.24, 161.272, z), (57.24, 170.86, STATUE.z), 5.666)
    m.commit(0.056)
    m = Mesh("Stepped plinth  /  the precinct", MONUMENT, frame(STATUE))
    bands = [
        (-25.33, 18.33, "Buff"),
        (-13.48, 18.02, "Stone"),
        (-8.21, 17.82, "Stone"),
        (-7.69, 18.08, "Cream"),
        (-7.14, 18.18, "Terrace"),
        (-7.11, 15.687, "Stone"),
        (-6.92, 15.72, "Cream"),
        (-5.19, 15.016, "Lime"),
        (-4.82, 14.93, "Cream"),
        (-4.79, 14.31, "Cream"),
        (-4.48, 14.36, "Stone"),
        (-2.36, 13.722, "Lime"),
        (-2.297, 12.978, "Stone"),
        (-2.082, 13.068, "Cream"),
        (-0.533, 12.872, "Lime"),
        (-0.316, 13.051, "Lime"),
        (-0.043, 13.076, "Moulding"),
        (0, 12.915, "Terrace"),
    ]

    def boundary(j, h, r, a):
        x, y = r * cos(a), r * sin(a)
        if j > 4:
            x = max(-12.48, x)
            y = max(-9.64, y)
        return (x, y, h)

    m.grid(
        [[boundary(j, h, r, a * tau / 104) for a in range(104)] for j, (h, r, _) in enumerate(bands)],
        lambda i, j: bands[j + 1][2],
        False,
        True,
        cap=True,
    )
    # Barely visible radial joints group the stone into courses.
    for lower, upper in [(6, 7), (10, 11), (13, 14)]:
        for i in range(32):
            a = tau * (i + (lower % 2) * 0.5) / 32
            p, q = [boundary(j, bands[j][0], bands[j][1], a) for j in (lower, upper)]
            m.rod(p, q, 0.028, "Buff", 5)
    m.commit(0.044)
    for x, y, z, t in [
        (45, 164.1, 16.547, 4.39),
        (53.0, 158.0, 10.22, 5.97),
        (66, 161.0, 11.4, 6.17),
        (68.6, 161.3, 11.4, 5.42),
        (72.34, 169.0, 14.35, 5.1),
        (77, 167, 13.5, 6.46),
        (73.11, 184.96, 14.74, 7.68),
        (71.1, 193, 14.7, 5.26),
        (58.0, 196.0, 15.0, 5.81),
        (55.4, 195.3, 14.3, 4.02),
    ]:
        TREES.append((x, y, z - 0.66, t, "spire"))


def pose(points, step):
    return spline([V(p) for p in points], step)


def crest(m, coords, thickness, depth, mat, q=V((0, 0, 1)), trace=False):
    # Tapered locks and stone mantle folds. The section follows the tangent, not the view.
    nodes = [V(p) for p in coords]
    count = (len(nodes) - 1) * 6
    rows = []
    for i in range(count + 1):
        t = i / count
        c = spline(nodes, t)
        tangent = (spline(nodes, min(1, t + 0.001)) - spline(nodes, max(0, t - 0.001))).normalized()
        y = tangent.cross(q).normalized()
        x = y.cross(tangent).normalized()
        a = max(0.0001, spline(thickness, t))
        b = max(0.0001, spline(depth, t))
        row = []
        for j in range(16):
            u = j * tau / 16
            edge = 1.0 + 0.044 * cos(u * 5 + t * 0.71)
            row.append(tuple(c + (cos(u) * x * a + sin(u) * y * b) * edge))
        rows.append(row)
    m.grid(rows, mat, True, True, cap=True)
    if trace:
        m.line(
            [row[1] for row in rows[2:-4]],
            [max(0.00021, 0.091 * spline(thickness, (i + 2) / count)) for i in range(count - 5)],
            L,
            7,
        )


def portrait(root):
    # The CC0 planar study is a starting topology. Refine the silhouette and expression in local space.
    head = attach(
        anchor("First watch  /  gaze", MONUMENT, (0, 0.082, 1.78), radians(SET.get("look", -10.25))), root
    )
    head.rotation_euler.x = radians(SET.get("chin", 6.4))
    with np.load(Path(__file__).resolve().parents[1] / "raw" / "planar.npz") as db:
        p, f = db["p"].copy(), db["f"].copy()
    x, y, z = p.T.copy()
    x, y = -x, 0.0365 - y

    def lobe(a, b, c, rx, ry, rz):
        return np.exp(-(((abs(x) - a) / rx) ** 2) - ((y - b) / ry) ** 2 - ((z - c) / rz) ** 2)

    chin = lobe(0, 0.078, -0.078, 0.038, 0.045, 0.03)
    jaw = lobe(0.046, 0.048, -0.063, 0.029, 0.044, 0.027)
    brow = lobe(0.026, 0.084, 0.026, 0.031, 0.027, 0.015)
    cheek = lobe(0.045, 0.084, -0.005, 0.023, 0.024, 0.021)
    eye = lobe(0.032, 0.09, 0.011, 0.021, 0.028, 0.012)
    p[:, 0] = x * (1.028 + 0.161 * jaw + 0.106 * chin + 0.044 * cheek)
    p[:, 1] = y + 0.011 * chin + 0.0095 * brow + 0.0033 * cheek - 0.0049 * eye
    p[:, 2] = (
        z * 1.012 - 0.0023 * jaw - 0.0047 * chin - 0.0073 * brow * np.exp(-((x / 0.031) ** 2)) + 0.0031 * eye
    )
    p *= 1.05
    ob = indexed_mesh("Aren  /  sculpted face", MONUMENT, p.tolist(), f.tolist(), [C], smoothed=True)
    ob["source"] = "Adapted from Head - Planar · Paul Kotelevets · CC0, Blender Human Base Meshes 1.4.1"
    attach(ob, head)
    m = Mesh("Aren  /  neck and sternomastoids", MONUMENT)
    ring(
        m,
        [
            (1.512, 0.169, 0.127, 0, 0.016),
            (1.588, 0.111, 0.088, 0, 0.044),
            (1.654, 0.083, 0.083, 0, 0.06),
            (1.737, 0.078, 0.084, 0, 0.063),
            (1.778, 0.068, 0.075, 0, 0.052),
        ],
        C,
        48,
    )
    for s in [-1, 1]:
        m.line(
            [
                (s * 0.061, 0.079, 1.765),
                (s * 0.068, 0.091, 1.711),
                (s * 0.05, 0.104, 1.626),
                (s * 0.025, 0.104, 1.581),
            ],
            [0.003, 0.008, 0.007, 0.001],
            L,
            13,
        )
    attach(m.commit(), root)
    if SET.get("hair", 1):
        locks(head)


def locks(parent):
    m = Mesh("Carved locks  /  wind from the west", MONUMENT)
    m.ellipsoid((0, -0.009, 0.106), (0.078, 0.092, 0.051), C, 36, 18)
    m.ellipsoid((0, -0.067, 0.064), (0.083, 0.067, 0.086), C, 32, 18)
    m.ellipsoid((0, -0.093, -0.001), (0.083, 0.052, 0.087), C, 32, 18)
    rng = Random(772)

    def tuft(path, r, w, height, axis=Z, key=C):
        short = [p * 0.001 for p in map(V, path)]
        radii = [i * 0.001 for i in r]
        crest(m, short, [i * w for i in radii], [i * height for i in radii], key, axis)

    for s in (-1, 1):
        # Part the stone above the temples; layers lift as they clear the ears.
        flows = [
            [
                (0, 61, 131),
                (12, 81, 144),
                (34, 69, 150),
                (55, 26, 145),
                (58, -29, 124),
                (53, -80, 129),
                (47, -137, 108),
                (41, -166, 122),
            ],
            [
                (3, 78, 115),
                (19, 91, 135),
                (48, 67, 128),
                (63, 29, 119),
                (65, -24, 115),
                (66, -78, 96),
                (69, -127, 104),
                (79, -163, 128),
            ],
            [
                (11, 79, 104),
                (29, 87, 112),
                (57, 71, 107),
                (73, 38, 111),
                (77, -9, 93),
                (82, -49, 89),
                (80, -102, 68),
                (85, -161, 77),
                (78, -197, 90),
            ],
            [
                (27, 73, 86),
                (46, 74, 89),
                (63, 56, 87),
                (76, 29, 81),
                (83, -17, 86),
                (91, -69, 61),
                (90, -109, 67),
                (85, -157, 46),
                (92, -181, 56),
            ],
            [
                (49, 60, 77),
                (63, 53, 66),
                (76, 31, 59),
                (83, 2, 58),
                (82, -23, 62),
                (86, -48, 42),
                (92, -88, 35),
                (84, -151, 53),
                (80, -201, 27),
            ],
            [(45, 53, 55), (62, 49, 53), (72, 41, 39), (74, 14, 28), (75, 5, 14), (68, 11, -9)],
            [
                (58, -27, 44),
                (69, -44, 29),
                (77, -63, 24),
                (89, -87, 5),
                (96, -124, 19),
                (87, -155, 23),
                (84, -179, 8),
                (78, -194, 19),
            ],
            [
                (66, -28, 11),
                (69, -52, -1),
                (80, -74, 0),
                (85, -94, -8),
                (82, -125, -22),
                (88, -156, -13),
                (83, -182, -15),
                (89, -191, -2),
            ],
            [
                (53, -24, -18),
                (63, -45, -22),
                (71, -68, -25),
                (79, -88, -44),
                (83, -112, -42),
                (77, -147, -30),
                (81, -181, -45),
                (74, -207, -37),
            ],
            [(52, -28, -44), (62, -49, -47), (72, -80, -68), (76, -112, -59), (68, -146, -72), (67, -156, -64)],
        ]
        for i, line in enumerate(flows):
            path = [(s * x, y + i * 0.1, z + 0.48 * rng.uniform(-8, 8) + 2 * s) for x, y, z in line]
            r = [1.0, 12.7, 15.6, 17.2, 16.7, 16.0, 13.0, 7.9, 0.28]
            if i == 5:
                r = [2.0, 12.0, 10.0, 8.0, 5.0, 0.18]
            if i == 9:
                r = [1.0, 13.0, 14.0, 16.0, 9.0, 0.22]
            if len(line) == 8:
                r = r[:5] + r[-3:]
            tuft(path, r, 1.04, 1.11, V((s * 0.49, 0, 1)), C)
            # A thin, raised chisel path follows parts of each larger sweep.
            if i != 5:
                q = [
                    (
                        x + s * (0.37 if i <= 1 else 0.894) * size,
                        y + size * 0.24,
                        z + size * (0.91 if i < 3 else 0.38),
                    )
                    for (x, y, z), size in zip(path, r)
                ]
                tuft(q, [k * 0.232 for k in r], 1.04, 1.29, V((s * 0.64, 0, 1)), L)
        # Solid eyebrow ridges and lower eyelid keep the blank carved eyes dignified in a long shot.
        tuft(
            [
                (4 * s, 92, 23),
                (15 * s, 102, 24),
                (32 * s, 97, 30),
                (45 * s, 90, 31),
                (54 * s, 78, 27),
                (61 * s, 64, 20),
            ],
            [0.22, 4.1, 4.7, 3.51, 2.44, 0.17],
            1,
            1.81,
            Z,
            C,
        )
        # Neck tapers into the collar, stone hair over the nape.
        for i in range(6):
            x = (i + 0.58) * s * 11.31
            p = 0.157 - abs(x) * 0.000441
            path = [
                (x * 0.866, 51.0, p * 1000 - 27),
                (x * 0.963, 14, p * 1000 - 12),
                (x, -48, p * 1000 - 4),
                (x * 1.15, -103, p * 1000 - 28),
                (x * 1.099, -138, p * 1000 - 46),
                (x * 1.234, -162, p * 1000 - 36),
                (x * 1.26, -184, p * 1000 - 42),
                (x * 1.19, -191, p * 1000 - 34),
            ]
            tuft(path, [1.0, 18.0, 20.0, 21.0, 14.0, 11.0, 5.0, 0.16], 1.0, 1.0)
            for j in range(3):
                h = 78 - j * 53 + rng.uniform(-9, 14) + 11 * cos(x * 0.092 + j * 2 * s)
                path = [
                    (x * 0.86, -91, h + 39),
                    (x, -117, h + 9),
                    (x * 1.196, -139, h - 14),
                    (x * 1.26, -156, h - 6),
                    (x * 1.17 - 5, -180 + rng.uniform(-22, 21), h - 17),
                    (x * 1.085 - 16, -205 + rng.uniform(-17, 21), h - 32),
                    (x - 26, -231 + rng.uniform(-25, 31), h + rng.uniform(-54, -15)),
                ]
                tuft(path, [1.0, 26.0, 26.0, 24.0, 17.0, 9.0, 0.26], 1.23, 0.84, E)
    tuft(
        [(1, 54, 123), (-3, 91, 129), (-8, 101, 108), (-6, 98, 94), (-16, 92, 78)],
        [3.0, 15.0, 12.0, 6.0, 0.2],
        1.0,
        1.0,
        E,
    )
    tuft(
        [(0, 54, 136), (9, 83, 144), (6, 95, 130), (17, 96, 111), (36, 83, 105)],
        [2.0, 12.0, 13.0, 9.0, 0.1],
        1.0,
        1.0,
        E,
    )
    attach(m.commit(), parent)


def build():
    materials()
    precinct()
    root = anchor("Aren  /  first guardian", MONUMENT, STATUE, radians(SET.get("stance", 116)))
    root.scale = (SET.get("hero_scale", HERO_HEIGHT),) * 3
    portrait(root)
    greaves(root)
    cuirass(root)
    arms(root)
    sword(root)
    mantle(root)


def greaves(root):
    for s in (-1, 1):
        m = Mesh("Sabatons  /  " + ("leading" if s > 0 else "braced"), MONUMENT)
        ankle = V((s * (0.261 if s < 0 else 0.247), -0.133 if s < 0 else 0.144, 0.13))
        knee = V((s * (0.209 if s < 0 else 0.189), -0.016 if s < 0 else 0.143, 0.551))
        hip = V((s * 0.113, 0, 0.984))
        turn = radians(-44.5 if s < 0 else 23.4)
        d = Matrix.Rotation(turn, 3, "Z")
        # Broad planted sabatons and distinct, rolled instep guards.
        origin = ankle - Z * 0.13
        shoe = Mesh("Sabatons  /  " + str(s), MONUMENT, frame(origin, turn))
        ring(
            shoe,
            [
                (0, 0.09, 0.166, 0, 0.065),
                (0.015, 0.092, 0.172, 0, 0.065),
                (0.035, 0.092, 0.168, 0, 0.066),
                (0.062, 0.09, 0.161, 0, 0.064),
                (0.091, 0.078, 0.126, 0, 0.026),
                (0.123, 0.072, 0.092, 0, 0.003),
                (0.145, 0.068, 0.084, 0, 0),
                (0.207, 0.066, 0.067, 0, 0),
            ],
            C,
            40,
            ex=0.802,
        )
        ring(shoe, [(-0.004, 0.093, 0.171, 0, 0.065), (0.019, 0.093, 0.172, 0, 0.065)], L, 40, ex=0.779)
        for u, x, h, w in [
            (0.121, 0.086, 0.149, 0.047),
            (0.066, 0.081, 0.105, 0.051),
            (0.017, 0.079, 0.052, 0.056),
        ]:
            rows = []
            for j in range(7):
                v = j / 6
                row = []
                for i in range(19):
                    a = (0.5 - i / 18) * pi
                    row.append(
                        (
                            sin(a) * x,
                            h + v * w + 0.013 * cos(a),
                            0.038 - 0.012 * v + (0.048 + (0.129 - u) * 0.419) * cos(a),
                        )
                    )
                rows.append(row)
            shoe.grid(rows, L, True)
            shoe.line(rows[-1], 0.0033, Q, 8)
        attach(shoe.commit(), root)

        def leg(t):
            return ankle.lerp(knee, t) if t < 1 else knee.lerp(hip, t - 1)

        def around(t, w, v, segments=64, crest=0, slant=0):
            row = []
            for i in range(segments):
                a = i * tau / segments
                p = leg(t)
                front = max(0, sin(a))
                tilt = slant * (front**3 - 0.28)
                row.append(tuple(p + d @ V((w * cos(a), v * sin(a) + crest * front**12, -tilt))))
            return row

        shape = [
            (-0.055, 0.072, 0.084, 0.005, 0),
            (0.127, 0.062, 0.071, 0.009, 0),
            (0.285, 0.061, 0.073, 0.017, 0),
            (0.521, 0.084, 0.1, 0.019, 0),
            (0.675, 0.096, 0.108, 0.019, 0),
            (0.819, 0.083, 0.091, 0.019, 0.035),
            (0.947, 0.078, 0.071, 0.014, 0.028),
            (1.063, 0.092, 0.092, 0, 0.024),
            (1.24, 0.113, 0.113, 0.005, 0),
            (1.57, 0.124, 0.137, 0.014, 0),
            (1.86, 0.126, 0.138, 0.004, 0),
            (2.14, 0.121, 0.139, 0.008, 0),
        ]
        m.grid([around(t, w, v, crest=r, slant=h) for t, w, v, r, h in shape], C, True, True, cap=True)
        for level, w, v, length, slope, k in [
            (0.008, 0.077, 0.088, 0.154, 0.023, Q),
            (0.745, 0.096, 0.113, 0.161, -0.056, L),
            (0.957, 0.091, 0.094, 0.106, 0.037, Q),
            (1.13, 0.116, 0.132, 0.24, -0.033, C),
            (1.474, 0.135, 0.149, 0.347, -0.065, L),
            (1.72, 0.15, 0.162, 0.287, -0.061, C),
        ]:
            rows = []
            for t0, scale in [(0, 0.904), (0.047, 1.0), (0.121, 1.019), (0.88, 0.923), (1.0, 0.929)]:
                rows.append(around(level + length * t0, w * scale, v * scale, crest=0.011, slant=slope))
            m.grid(rows, k, True, True, cap=True)
            m.line(rows[1], 0.006, L, 9, True)
        shell = []
        for r, y in [(0.03, 0.161), (0.69, 0.139), (0.93, 0.119), (1.0, 0.093), (0.998, 0.065), (0.86, 0.031)]:
            row = []
            for j in range(32):
                a = tau * j / 32
                width = 0.105 * (1 - 0.166 * abs(sin(a)))
                point = knee + d @ V((r * width * cos(a), y - 0.038 * (r * cos(a)) ** 2, 0.133 * r * sin(a)))
                row.append(tuple(point))
            shell.append(row)
        m.grid(shell, C, True, True, cap=True)
        m.line(shell[3], 0.005, L, 9, True)

        def point(x, y, z):
            return knee + d @ V((x, y, z))

        cc = point(0, 0.176, 0)
        profile = [
            point(0, 0.124, 0.114),
            point(0.077, 0.108, 0.029),
            point(0.046, 0.132, -0.041),
            point(0, 0.121, -0.099),
            point(-0.046, 0.132, -0.041),
            point(-0.077, 0.108, 0.029),
        ]
        for j, a in enumerate(profile):
            m.poly([a, profile[(j + 1) % 6], cc], L if j % 3 else C)
        attach(m.commit(), root)


def cuirass(root):
    m = Mesh("Hero  /  embossed cuirass", MONUMENT)

    def profile(z, w, d, dy, peak=0, drop=0):
        row = []
        for j in range(72):
            a = tau * j / 72
            face = max(0, sin(a))
            depth = d * sin(a) + dy + peak * face**9
            lift = -drop * face**7
            row.append((w * cos(a), depth, z + lift))
        return row

    def shell(rows, key):
        m.grid([profile(*v) for v in rows], key, True, True, cap=True)

    shell(
        [
            (0.771, 0.169, 0.138, 0),
            (0.884, 0.222, 0.154, 0),
            (0.986, 0.207, 0.14, 0.003),
            (1.06, 0.18, 0.139, 0.002),
            (1.147, 0.168, 0.132, 0.005),
            (1.312, 0.197, 0.148, 0.012),
            (1.427, 0.247, 0.155, 0.018),
            (1.489, 0.252, 0.152, 0.011),
            (1.556, 0.216, 0.141, 0.022),
            (1.602, 0.112, 0.114, 0.036),
        ],
        C,
    )
    shell(
        [
            (1.156, 0.177, 0.137, 0.013, 0.019, 0.041),
            (1.189, 0.188, 0.143, 0.011, 0.028, 0.043),
            (1.279, 0.209, 0.151, 0.015, 0.029, 0.038),
            (1.388, 0.245, 0.171, 0.014, 0.032, 0.036),
            (1.461, 0.25, 0.168, 0.016, 0.033, 0.035),
            (1.533, 0.232, 0.154, 0.016, 0.022, 0.017),
            (1.571, 0.171, 0.143, 0.012, 0.011, 0.011),
        ],
        L,
    )
    for i in range(3):
        w = 0.224 - 0.018 * i
        d = 0.173 - 0.009 * i
        z = 1.009 + 0.068 * i
        shell(
            [
                (z, w - 0.023, d - 0.021, 0, 0.026, 0.064),
                (z + 0.013, w, d, 0, 0.026, 0.063),
                (z + 0.025, w, d, 0, 0.025, 0.064),
                (z + 0.078, w - 0.014, d - 0.011, 0.005, 0.028, 0.05),
            ],
            L if i % 2 else C,
        )
        m.line(profile(z + 0.017, w, d, 0, 0.026, 0.064), 0.0046, Q, 8, True)
    for s in (-1, 1):
        pts = [
            (s * x, y, z)
            for x, y, z in [
                (0, 0.208, 1.325),
                (0.046, 0.19, 1.356),
                (0.107, 0.169, 1.384),
                (0.158, 0.146, 1.389),
                (0.204, 0.115, 1.417),
            ]
        ]
        m.line(pts, [0.002, 0.005, 0.005, 0.004, 0.001], C, 7)
    m.line(
        [(0, 0.176, 1.119), (0, 0.196, 1.239), (0, 0.212, 1.351), (0, 0.217, 1.43), (0, 0.19, 1.532)],
        [0.002, 0.007, 0.008, 0.007, 0.002],
        C,
        9,
    )
    for s in (-1, 1):
        # Lapped hip guards.
        for j in range(2):
            z = 0.789 + 0.096 * j
            rows = []
            for u, r in [(0, 0.942), (0.06, 1.024), (0.16, 1.014), (1.0, 0.882)]:
                row = []
                for i in range(33):
                    a = (i / 32.0 - 0.5) * pi * 0.809
                    x = 0.255 - 0.012 * j
                    row.append((s * x * cos(a) * r, 0.187 * sin(a), z + 0.147 * u - 0.069 * sin(a) ** 2))
                rows.append(row)
            m.grid(rows, L if j == 0 else C, True, False, s < 0, False)
            m.line(rows[1], 0.006, L, 9)

    # One continuous hanging tabard with an asymmetric, carved border.
    def cloth(u, t):
        bottom = 0.448 + 0.222 * abs(u) ** 1.83 + 0.036 * u
        z = lerp(1.085, bottom, t)
        w = 0.142 + 0.036 * sin(pi * t) - 0.058 * t**4
        x = w * u + 0.044 * t
        y = 0.156 + 0.078 * sin(t * 1.776) + 0.029 * t + 0.018 * sin(7 * u + 4 * t) * t**0.5
        return V((x, y - 0.053 * u * u, z))

    m.grid([[cloth(j / 38.0 - 1, i / 38) for j in range(77)] for i in range(39)], C, True)
    for s in (-1, 1):
        m.line([cloth(s, i / 48) for i in range(49)], 0.012, L, 9)
    m.line([cloth(j / 42 - 1, 1.0) for j in range(85)], 0.011, L, 10)
    attach(m.commit(), root)


def vambrace(m, a, b, shape, ref, mat):
    # Stations along a limb, with an angular break facing the outside.
    ax = (b - a).normalized()
    dv = ax.cross(ref).normalized()
    du = dv.cross(ax).normalized()
    rows = []
    for desc in shape:
        t, r = desc[:2]
        oval = desc[2] if len(desc) > 2 else 1.0
        tilt = desc[3] if len(desc) > 3 else 0
        row = []
        for j in range(32):
            angle = tau * j / 32
            c = cos(angle)
            row.append(a.lerp(b, t + tilt * c) + r * (du * c + oval * dv * sin(angle)))
        rows.append(row)
    m.grid(rows, mat, True, True, cap=True)


def arms(root):
    for s in (-1, 1):
        m = Mesh("Gauntlet  /  " + ("upper" if s < 0 else "lower"), MONUMENT)
        shoulder = V((s * 0.222, 0.028, 1.479))
        elbow = V((s * 0.309, 0.18, 1.249 if s < 0 else 1.211))
        wrist = HANDS + V((s * 0.107, -0.059, 1.265 if s < 0 else 1.181))
        vambrace(m, shoulder, elbow, [(0, 0.094), (0.29, 0.103), (0.62, 0.091), (0.966, 0.071)], N, C)
        m.ellipsoid(elbow, (0.09, 0.094, 0.093), C, 32, 17)
        m.ellipsoid(wrist, (0.065, 0.064, 0.063), C, 30, 15)
        m.ellipsoid(shoulder, (0.113, 0.127, 0.118), C, 33, 17)
        for j in range(3):
            f = j * 0.214
            r = 0.13 - j * 0.011
            vambrace(
                m,
                shoulder,
                elbow,
                [
                    (f - 0.071, r * 0.804),
                    (f + 0.182, r * 0.957, 1.0, 0.024),
                    (f + 0.222, r * 0.993, 1.0, 0.028),
                    (f + 0.248, r * 1.006, 1.0, 0.03),
                    (f + 0.264, r * 0.877, 1, 0.031),
                ],
                E * s,
                C if j == 1 else L,
            )
        vambrace(
            m,
            elbow,
            wrist,
            [
                (-0.091, 0.069),
                (0.074, 0.095),
                (0.24, 0.094),
                (0.38, 0.079, 0.974),
                (0.624, 0.071, 0.877),
                (0.949, 0.067, 0.823),
                (1.03, 0.061, 0.789),
            ],
            Z,
            C,
        )
        vambrace(
            m,
            elbow,
            wrist,
            [
                (-0.12, 0.048),
                (-0.046, 0.095, 1.0),
                (0.034, 0.099),
                (0.223, 0.101, 1.0, 0.07),
                (0.251, 0.099, 1.0, 0.066),
            ],
            N,
            L,
        )
        vambrace(
            m,
            elbow,
            wrist,
            [
                (0.255, 0.088),
                (0.276, 0.098, 1.0, -0.07),
                (0.31, 0.099, 1.0, -0.07),
                (0.329, 0.089, 1.0, -0.07),
                (0.623, 0.075, 0.93),
                (0.912, 0.063, 0.89),
            ],
            Z,
            C,
        )
        vambrace(
            m,
            elbow,
            wrist,
            [
                (0.344, 0.087),
                (0.369, 0.092, 1.0, -0.04),
                (0.399, 0.092, 1.0, -0.042),
                (0.422, 0.088, 1.0, -0.044),
            ],
            Z,
            L,
        )
        vambrace(
            m,
            elbow,
            wrist,
            [(0.871, 0.067, 0.86), (0.89, 0.071, 0.88), (0.94, 0.069, 0.892), (0.954, 0.067, 0.85)],
            Z,
            L,
        )
        # Interlocked hands rest on the pommel. Four tapered fingers curl down onto the hilt.
        high = s < 0
        base = HANDS + Z * (1.267 if high else 1.18)
        palm = base + V((s * 0.033, -0.012, 0.016))
        path = [wrist + E * s * 0.014, wrist, palm - E * 0.014 * s, palm + N * 0.009 - E * 0.036 * s]
        m.line(path, [0.053, 0.053, 0.061, 0.057], C, 21)
        m.ellipsoid(palm, (0.08, 0.064, 0.051), C, 32, 17)
        if high:
            m.ellipsoid(base + V((-0.016, 0.012, 0.027)), (0.074, 0.067, 0.042), C, 31, 19)
        for j in range(4):
            x = 0.054 - 0.035 * j
            length = 0.004 * (j - 1) ** 2
            if high:

                def loc(u, y, z):
                    return base + V((u + x - 0.016, y - 0.26 * x - length, z - 0.0051 * j))

                nodes = [
                    loc(-0.037, -0.033, 0.026),
                    loc(-0.016, 0.007, 0.041),
                    loc(0.004, 0.045, 0.042),
                    loc(0.016, 0.073, 0.024),
                    loc(0.019, 0.085, -0.002),
                    loc(0.017, 0.085, -0.028 + length * 0.4),
                    loc(0.011, 0.076, -0.05 + length * 0.73),
                    loc(0.006, 0.066, -0.059 + length),
                ]
            else:

                def loc(u, y, z):
                    return base + V((u + x + 0.005, y + 0.159 * x - length, z - 0.0028 * j))

                nodes = [
                    loc(0.052, -0.039, 0.014),
                    loc(0.027, 0.006, 0.034),
                    loc(0.006, 0.046, 0.027),
                    loc(-0.008, 0.068, 0.009),
                    loc(-0.011, 0.072, -0.016),
                    loc(-0.009, 0.065, -0.034),
                    loc(-0.006, 0.049, -0.048 + length * 0.72),
                    loc(-0.003, 0.034, -0.056 + length),
                ]
            control = [0.021, 0.021, 0.0194, 0.0174, 0.0166, 0.016, 0.0148, 0.0124]
            samples = 28
            m.line(
                [spline(nodes, i / samples) for i in range(samples + 1)],
                [spline(control, i / samples) for i in range(samples + 1)],
                L,
                15,
            )
            m.ellipsoid(nodes[-1], (0.013, 0.0142, 0.0158), C, 14, 8)
            for k in (3, 5):
                m.ellipsoid(nodes[k], (0.0173, 0.0179, 0.0174), L, 14, 8)
        if high:
            thumb = [
                palm - E * 0.045,
                base + V((-0.081, 0.001, 0.006)),
                base + V((-0.084, 0.013, -0.019)),
                base + V((-0.081, 0.027, -0.04)),
                base + V((-0.071, 0.035, -0.054)),
            ]
        else:
            thumb = [
                palm + E * 0.045,
                base + V((0.086, 0.005, 0.004)),
                base + V((0.077, 0.024, -0.018)),
                base + V((0.057, 0.032, -0.032)),
                base + V((0.038, 0.042, -0.041)),
            ]
        m.line(
            [spline(thumb, i / 18) for i in range(19)], [lerp(0.027, 0.016, i / 18) for i in range(19)], C, 14
        )
        m.ellipsoid(thumb[-1], (0.016, 0.017, 0.019), C, 14, 8)
        attach(m.commit(), root)


def sword(root):
    m = Mesh("Sword  /  quiet water", MONUMENT, frame(HANDS, radians(39)))
    blade = []
    for z, r, h in [
        (-0.006, 0.018, 0.011),
        (0.124, 0.052, 0.022),
        (0.215, 0.055, 0.023),
        (0.762, 0.058, 0.028),
        (0.968, 0.061, 0.028),
    ]:
        blade.append(
            [
                (r * x, h * y, z)
                for x, y in [
                    (0, -1),
                    (0.677, -0.761),
                    (1, 0),
                    (0.677, 0.761),
                    (0, 1),
                    (-0.677, 0.761),
                    (-1, 0),
                    (-0.677, -0.761),
                ]
            ]
        )
    m.grid(blade, lambda i, j: C if i in (0, 3, 4, 7) else L, False, True, cap=True)
    for y in (-1, 1):
        m.line(
            [
                (x, y * d, z)
                for x, d, z in [
                    (-0.064, 0.016, 0.956),
                    (-0.037, 0.029, 0.901),
                    (0, 0.037, 0.837),
                    (0.037, 0.029, 0.901),
                    (0.064, 0.016, 0.956),
                ]
            ],
            [0.009, 0.005, 0.003, 0.005, 0.009],
            Q,
            10,
        )
    guard = []
    for i in range(49):
        u = i / 24 - 1
        z = 0.955 - 0.034 * u**2
        h = 0.024 + 0.009 * abs(u) ** 7
        guard.append(
            [
                (0.182 * u, 0.041 * y, z + h * w)
                for y, w in [
                    (-1, -0.731),
                    (-0.766, -1),
                    (0.78, -1),
                    (1, -0.711),
                    (1, 0.696),
                    (0.801, 1),
                    (-0.8, 1),
                    (-1, 0.651),
                ]
            ]
        )
    m.grid(guard, L, False, True, cap=True)
    m.lathe(
        0,
        0,
        [(0.966, 0.056), (0.99, 0.042), (1.021, 0.032), (1.17, 0.034), (1.256, 0.051), (1.287, 0.023)],
        C,
        36,
    )
    for j in range(8):
        m.cyl((0, 0, 1.028 + j * 0.017), 0.036, 0.008, Q, 29)
    attach(m.commit(0.0024), root)


def mantle(root):
    m = Mesh("Paludamentum  /  shoulder folds", MONUMENT)
    for s in (-1, 1):
        for j in range(3):
            path = [
                (s * 0.041, 0.177, 1.551),
                (0.15 * s, 0.162, 1.593 - j * 0.042),
                (0.258 * s, 0.121, 1.585 - 0.063 * j),
                (0.312 * s, 0.011, 1.552 - 0.059 * j),
                (0.261 * s, -0.101, 1.538 - 0.03 * j),
                (0.161 * s, -0.142, 1.517 - 0.041 * j),
                (0, -0.17, 1.51 - 0.042 * j),
            ]
            crest(
                m,
                path,
                [0.021, 0.035, 0.041, 0.062, 0.064, 0.054, 0.05],
                [0.029, 0.057, 0.064, 0.091, 0.066, 0.065, 0.061],
                L if j == 0 else C,
                Z,
            )
        m.rod((s * 0.11, 0.152, 1.542), (s * 0.11, 0.22, 1.542), 0.063, Q, 44)
        m.rod((s * 0.11, 0.201, 1.542), (s * 0.11, 0.234, 1.542), 0.053, L, 44, 0.046)
        m.ellipsoid((s * 0.11, 0.234, 1.542), (0.04, 0.012, 0.04), C, 28, 14)
    m.line(
        [
            (
                0.106 * cos(i * tau / 42),
                0.05 + 0.114 * sin(i * tau / 42),
                1.578 + 0.031 * cos(i * tau / 42 - 0.16),
            )
            for i in range(42)
        ],
        0.043,
        L,
        15,
        True,
    )
    for s in [-1, 1]:
        # A relief on the two cloak pins echoes the wind rose carried by the courier and the ship.
        for i in range(16):

            def spoke(j):
                a = pi * j / 8
                r = [0.038, 0.008, 0.026, 0.008][j % 4]
                return (s * 0.11 + r * cos(a), 0.243, 1.542 + r * sin(a))

            m.poly([spoke(i), spoke(i + 1), (s * 0.11, 0.257, 1.542)], T if i % 2 else L)
        m.line(
            [
                (0.11 * s + 0.041 * cos(tau * i / 32), 0.239, 1.542 + 0.041 * sin(tau * i / 32))
                for i in range(32)
            ],
            0.003,
            T,
            8,
            True,
        )
    attach(m.commit(), root)
    m = Mesh("Paludamentum  /  sail of stone", MONUMENT)
    controls = [
        [
            (-0.278, 0.017, 1.51),
            (-0.183, -0.101, 1.53),
            (-0.011, -0.154, 1.534),
            (0.158, -0.119, 1.53),
            (0.253, 0.041, 1.53),
        ],
        [
            (-0.276, -0.052, 1.359),
            (-0.191, -0.173, 1.303),
            (0.01, -0.233, 1.298),
            (0.222, -0.159, 1.303),
            (0.249, -0.062, 1.384),
        ],
        [
            (-0.293, -0.156, 1.193),
            (-0.204, -0.288, 1.119),
            (0.001, -0.354, 1.108),
            (0.21, -0.181, 1.123),
            (0.237, -0.037, 1.202),
        ],
        [
            (-0.409, -0.278, 1.026),
            (-0.275, -0.494, 0.966),
            (0.035, -0.534, 0.878),
            (0.283, -0.255, 0.925),
            (0.312, -0.044, 0.965),
        ],
        [
            (-0.501, -0.373, 0.893),
            (-0.324, -0.659, 0.748),
            (0.021, -0.714, 0.667),
            (0.273, -0.382, 0.723),
            (0.387, -0.093, 0.732),
        ],
        [
            (-0.517, -0.426, 0.756),
            (-0.332, -0.695, 0.592),
            (0.041, -0.746, 0.438),
            (0.306, -0.396, 0.492),
            (0.436, -0.164, 0.513),
        ],
        [
            (-0.466, -0.423, 0.629),
            (-0.25, -0.622, 0.386),
            (0.008, -0.612, 0.179),
            (0.345, -0.347, 0.311),
            (0.458, -0.165, 0.381),
        ],
        [
            (-0.398, -0.427, 0.565),
            (-0.222, -0.529, 0.219),
            (-0.016, -0.361, 0.026),
            (0.274, -0.303, 0.204),
            (0.383, -0.152, 0.332),
        ],
    ]
    controls = [[V(v) for v in r] for r in controls]

    def point(u, t):
        a = (u + 1) * 0.5
        c = spline([spline(q, a) for q in controls], t)
        r = sin(12.56 * u + 3.12 * t - 0.68) + 0.346 * cos(26 * u + 4.21 * t)
        f = (0.023 + 0.088 * t) * r
        c.x += f * (0.97 * u - 0.171)
        c.y -= f * (1.0 - 0.44 * u * u)
        c.z += 0.047 * sin(u * 11.0 - t * 4.9) * t**2
        return c

    m.grid([[point(j / 60 - 1, i / 97) for j in range(121)] for i in range(98)], C, True, False, True)
    ob = attach(m.commit(), root)
    mod = ob.modifiers.new("Stone thickness", "SOLIDIFY")
    mod.thickness = 0.064
    mod.offset = 0
    m = Mesh("Paludamentum  /  rolled edge", MONUMENT)
    for s in (-1, 1):
        m.line([point(s, i / 100) for i in range(101)], 0.035, L, 12)
    m.line([point(j / 72 - 1, 1) for j in range(145)], 0.034, L, 12)
    attach(m.commit(), root)
