"""The courier. Anatomical landmarks in metres, facing local +Y. No camera-facing parts."""

from math import pi, tau, radians, cos, sin, copysign
from mathutils import Vector as V, Matrix
from atelier import Mesh, SET, lerp, smooth
from harbor import MAN, WALKER, E, N, Z, anchor, attach, star, frame, pigment


def palette():
    for name, lo, hi, rough, metal in [
        ("Blued steel", "182338", "384558", 0.337, 0.61),
        ("Enamel", "11243b", "263953", 0.268, 0.565),
        ("Pewter", "687c90", "b9c3c9", 0.32, 0.503),
        ("Pearl", "c8c9c4", "f0e0c0", 0.309, 0.422),
        ("Cuff", "4c2925", "6d4432", 0.526, 0.04),
        ("Shoe leather", "2a1b1e", "422728", 0.539, 0.01),
        ("Buff leather", "8e4125", "af5d32", 0.488, 0.06),
        ("Gauntlet", "492325", "62312a", 0.565, 0.011),
        ("Strap", "482326", "743927", 0.478, 0.015),
        ("Indent", "090d1a", "171323", 0.91, 0.12),
        ("Mail", "252b3b", "3c4052", 0.721, 0.169),
        ("Felt", "151f2f", "27293c", 0.87, 0.02),
        ("Indigo", "17283d", "254157", 0.78, 0.02),
        ("Old gold", "c28136", "f1bf6c", 0.347, 0.636),
        ("Thread", "dfa33d", "ffd067", 0.53, 0.347),
    ]:
        pigment(name, lo, hi, 12.17, rough, metal, bump=0.00057, grain=88.0, glow=0.052 if metal else 0.028)
    for name, lo, hi in [
        ("Vermilion", "a20a20", "cd1725"),
        ("Wine", "670b22", "ba1425"),
        ("Rose", "ce1f20", "f34327"),
        ("Saffron", "dd8222", "ffcb52"),
    ]:
        pigment(name, lo, hi, 4.122, 0.637, 0.02, silk=0.098, glow=0.108, trans=0.118, bump=0.00091, grain=76.0)


def spline(nodes, value):
    f = max(0.0, min(1.0, value)) * (len(nodes) - 1)
    j = min(int(f), len(nodes) - 2)
    t = f - j
    p, a, b, q = nodes[max(0, j - 1)], nodes[j], nodes[j + 1], nodes[min(len(nodes) - 1, j + 2)]
    return a + ((b - p) + ((p * 2 - a * 5 + b * 4 - q) + (-p + a * 3 - b * 3 + q) * t) * t) * (0.5 * t)


def ring(m, seq, mat, n=28, sign=1, ex=1.0, rough=0, sub=3, cap=True):
    # Sequence of z, half width, half depth, and centre. Fit soft folds between stations.
    def point(t, a):
        z, u, v, x, y = [spline(row, t) for row in zip(*seq)]

        def power(q):
            return copysign(abs(q) ** ex, q)

        wobble = 1 + rough * (sin(a * 5 + 6 * t) + 0.51 * cos(a * 8 + 4 * t))
        return (sign * x + u * power(cos(a)) * wobble, y + v * power(sin(a)) * wobble, z)

    steps = (len(seq) - 1) * sub
    m.grid(
        [[point(i / steps, j * tau / n) for j in range(n)] for i in range(steps + 1)], mat, True, True, cap=cap
    )


def boot(m, s):
    def shoe(z, w, d, dy=0):
        return (z, w, d, 0, dy)

    def profile(t):
        return [(z, u * t, v * t, x, y) for z, u, v, x, y in sole]

    sole = [
        shoe(0.001, 0.058, 0.145, 0.051),
        shoe(0.014, 0.066, 0.155, 0.052),
        shoe(0.028, 0.066, 0.155, 0.052),
        shoe(0.034, 0.064, 0.154, 0.052),
    ]
    ring(m, profile(1.0), "Indent", 32, ex=0.666)
    ring(m, [shoe(0.025, 0.065, 0.154, 0.052), shoe(0.039, 0.067, 0.157, 0.052)], "Cuff", 32, ex=0.66)
    ring(
        m,
        [
            shoe(0.037, 0.063, 0.152, 0.052),
            shoe(0.055, 0.065, 0.153, 0.052),
            shoe(0.083, 0.064, 0.14, 0.041),
            shoe(0.095, 0.06, 0.127, 0.031),
            shoe(0.123, 0.058, 0.091, 0.013),
            shoe(0.143, 0.054, 0.073),
            shoe(0.154, 0.057, 0.071),
            shoe(0.172, 0.053, 0.062),
            shoe(0.22, 0.053, 0.065, -0.003),
            shoe(0.295, 0.069, 0.079, -0.006),
            shoe(0.349, 0.078, 0.084, -0.006),
        ],
        "Shoe leather",
        32,
        ex=0.797,
        rough=0.008,
    )
    ring(
        m,
        [
            shoe(0.322, 0.082, 0.092, -0.008),
            shoe(0.331, 0.082, 0.092, -0.008),
            shoe(0.398, 0.086, 0.091, -0.009),
            shoe(0.411, 0.087, 0.093, -0.009),
            shoe(0.417, 0.079, 0.085, -0.009),
            shoe(0.401, 0.076, 0.079, -0.009),
        ],
        "Cuff",
        32,
        ex=0.825,
    )
    ring(
        m, [shoe(0.399, 0.087, 0.093, -0.009), shoe(0.408, 0.088, 0.094, -0.009)], "Buff leather", 32, ex=0.825
    )
    ring(
        m,
        [shoe(0.117, 0.06, 0.102, 0.016), shoe(0.124, 0.064, 0.101, 0.015), shoe(0.144, 0.06, 0.084, 0.01)],
        "Cuff",
        32,
        ex=0.784,
    )
    m.box((s * 0.063, 0.026, 0.131), (0.01, 0.052, 0.033), "Old gold")
    m.box((s * 0.069, 0.026, 0.131), (0.003, 0.034, 0.018), "Cuff")
    m.rod((0, -0.098, 0.062), (0, -0.09, 0.106), 0.009, "Strap", 10)
    for y, z in [(0.094, 0.112), (0.12, 0.103), (0.145, 0.092)]:
        m.rod((-0.041, y, z - 0.018), (0.041, y, z - 0.018), 0.005, "Cuff", 8)


def legs(root):
    m = Mesh("Riding breeches  /  knees and gaiters", MAN)
    for s in (-1, 1):
        y = -0.087 if s < 0 else 0.061
        x = 0.18 if s < 0 else 0.147
        a = radians(15 if s < 0 else -24)
        part = Mesh("Riding boot  /  " + ("R" if s > 0 else "L"), MAN, frame((s * x, y, 0), a))
        boot(part, s)
        attach(part.commit(0.0017), root)
        knee = y * 0.57 + 0.034
        seq = [
            (0.302, 0.061, 0.067, x, y),
            (0.389, 0.073, 0.075, x - 0.006, y),
            (0.429, 0.074, 0.078, x - 0.008, y + 0.007),
            (0.461, 0.07, 0.068, x - 0.012, y + 0.026),
            (0.474, 0.074, 0.082, x - 0.016, knee - 0.015),
            (0.514, 0.079, 0.081, x - 0.021, knee),
            (0.554, 0.074, 0.083, x - 0.024, knee),
            (0.621, 0.078, 0.094, x - 0.029, knee - 0.016),
            (0.716, 0.088, 0.107, x - 0.028, 0.013 + y * 0.5),
            (0.787, 0.096, 0.123, 0.099, 0.026 + y * 0.47),
            (0.899, 0.098, 0.127, 0.085, 0.018 + y * 0.36),
            (0.976, 0.084, 0.109, 0.081, 0.011),
        ]
        ring(m, seq, "Felt", 28, s, rough=0.022)
        m.ellipsoid((s * (x - 0.019), knee + 0.052, 0.51), (0.07, 0.043, 0.076), "Blued steel", 22, 12)
        m.ellipsoid((s * (x - 0.019), knee + 0.047, 0.515), (0.076, 0.038, 0.081), "Shoe leather", 22, 12)
        for t in [-1, 1]:
            z = 0.51 + t * 0.053
            m.lathe(
                s * (x - 0.023), knee - 0.009, [(z - 0.01, 0.079, 0.082), (z + 0.01, 0.078, 0.082)], "Strap", 26
            )
            m.ellipsoid((s * (x + 0.05), knee + 0.027, z), (0.007, 0.009, 0.009), "Old gold")
    attach(m.commit(), root)


def coat(root):
    m = Mesh("Surcoat  /  double vent and padded jack", MAN)
    seq = [
        (0.746, 0.221, 0.157, 0, 0.009),
        (0.79, 0.212, 0.151, 0, 0.007),
        (0.913, 0.199, 0.139, 0, 0.009),
        (1.043, 0.154, 0.114, 0, 0.012),
        (1.127, 0.151, 0.105, 0, 0.013),
        (1.29, 0.175, 0.128, 0, 0.004),
        (1.382, 0.208, 0.134, 0, 0.012),
        (1.453, 0.21, 0.107, 0, 0.015),
        (1.5, 0.124, 0.085, 0, 0.016),
    ]
    ring(m, seq, "Indigo", 48, rough=0.014)
    for s in [-1, 1]:
        for panel in [-1, 1]:

            def skirt(u, t, off=0.0):
                a = (0.188 * (1 - t) ** 2 + 0.008) + u * (pi / 2 + 0.095 - 0.153 * (1 - t) ** 2)
                fold = sin(pi * t)
                x = lerp(0.237, 0.165, t) + 0.011 * fold + 0.007 * cos(a * 8 + 2 * t) + off
                y = lerp(0.204, 0.123, t) + 0.006 * cos(a * 7 + 3 * t) + off
                z = lerp(0.699 + 0.066 * (1 - u) ** 3 + (0.022 if panel == 1 else -0.013), 1.059, t)
                return V((s * sin(a) * x, 0.011 + panel * cos(a) * y, z))

            m.grid(
                [[skirt(j / 23, i / 16) for j in range(24)] for i in range(17)],
                "Indigo" if panel == 1 else "Mail",
                True,
                False,
                s == panel,
            )
            m.grid([[skirt(j / 23, i, 0.002) for j in range(24)] for i in (0.019, 0.041)], "Cuff")
            m.grid([[skirt(i, j / 16, 0.002) for i in (0.0, 0.024)] for j in range(17)], "Cuff")
    # A convex breastplate and overlapping faulds.
    m.lathe(
        0,
        0,
        [
            (1.026, 0.154, 0.118, 0, 0.017),
            (1.16, 0.176, 0.125, 0, 0.011),
            (1.251, 0.187, 0.142, 0, 0.014),
            (1.344, 0.208, 0.161, 0, 0.021),
            (1.405, 0.219, 0.14, 0, 0.015),
            (1.438, 0.213, 0.114, 0, 0.006),
            (1.481, 0.153, 0.101, 0, 0.013),
        ],
        "Blued steel",
        48,
    )
    for j in range(2):
        z = 1.055 + j * 0.068
        m.lathe(
            0, 0.015, [(z, 0.176, 0.139), (z + 0.013, 0.177, 0.141), (z + 0.087, 0.175, 0.126)], "Enamel", 44
        )
        m.lathe(0, 0.015, [(z + 0.011, 0.177, 0.141), (z + 0.016, 0.177, 0.141)], "Old gold", 44)
    for s in (-1, 1):
        pts = [
            (s * x, y, z)
            for x, y, z in [
                (0, 0.161, 1.236),
                (0.051, 0.171, 1.302),
                (0.123, 0.151, 1.365),
                (0.182, 0.089, 1.403),
            ]
        ]
        m.line(pts, [0.003, 0.004, 0.005, 0.003], "Old gold", 9)
    m.ellipsoid((0, 0.178, 1.346), (0.047, 0.008, 0.056), "Enamel", 20, 9)
    star(m, lambda u, v: V((u, 0.189, 1.35 + v)), 0.033, 0.053, "Gilt", "Old gold")
    # Thick curved leather belt and brass buckle.
    m.lathe(
        0,
        0.012,
        [(0.982, 0.184, 0.147), (1.008, 0.183, 0.146), (1.062, 0.172, 0.139), (1.074, 0.169, 0.134)],
        "Strap",
        44,
    )
    m.box((0, 0.162, 1.027), (0.101, 0.017, 0.078), "Old gold")
    m.box((0, 0.173, 1.027), (0.08, 0.008, 0.056), "Cuff")
    m.rod((-0.039, 0.18, 1.029), (0.006, 0.18, 1.029), 0.005, "Brass", 8)
    for s in (-1, 1):
        for t in (0.48, 0.96, 1.32):
            m.ellipsoid((s * 0.18 * sin(t), 0.013 + 0.144 * cos(t), 1.028), (0.009,) * 3, "Old gold", 9, 6)
    m.box((-0.189, 0.042, 0.94), (0.069, 0.126, 0.109), "Cuff", radians(10))
    m.box((-0.197, 0.044, 0.958), (0.073, 0.137, 0.062), "Buff leather", radians(10))
    m.ellipsoid((-0.229, 0.053, 0.949), (0.01, 0.012, 0.012), "Brass")
    m.lathe(0, 0.022, [(1.42, 0.101, 0.097), (1.574, 0.087, 0.093), (1.683, 0.107, 0.104)], "Indent", 36)
    attach(m.commit(0.0018), root)


def arm(root, s):
    tag = "starboard" if s == 1 else "port"
    m = Mesh("Vambrace  /  " + tag, MAN)
    shoulder = V((s * 0.214, 0.011, 1.406))
    elbow = V((s * (0.286 if s == 1 else 0.275), -0.042, 1.11))
    wrist = V((s * (0.312 if s == 1 else 0.281), 0.054 if s == 1 else 0.097, 0.87))

    def band(a, b, t, h, w, w1, mat):
        f = (b - a).normalized()
        c = a.lerp(b, t)
        m.rod(c - h * 0.5 * f, c + h * 0.5 * f, w, mat, 28, w1)

    for a, b, r, u in [(shoulder, elbow, 0.082, 0.06), (elbow, wrist, 0.062, 0.039)]:
        m.rod(a, b, r, "Felt", 28, u)
        m.ellipsoid(b, (u, u * 1.03, u * 1.15), "Felt", 24, 13)
    for i in range(3):
        band(shoulder, elbow, 0.748 + 0.093 * i, 0.046, 0.071 - i * 0.002, 0.065 - i * 0.002, "Mail")
    band(elbow, wrist, 0.386, 0.169, 0.066, 0.05, "Gauntlet")
    band(elbow, wrist, 0.215, 0.032, 0.072, 0.066, "Buff leather")
    band(elbow, wrist, 0.827, 0.093, 0.054, 0.042, "Shoe leather")
    band(elbow, wrist, 0.745, 0.018, 0.055, 0.054, "Old gold")
    band(elbow, wrist, 0.966, 0.031, 0.045, 0.046, "Cuff")
    m.ellipsoid(elbow + E * s * 0.049 - N * 0.013, (0.027, 0.061, 0.062), "Blued steel", 20, 11)
    m.ellipsoid(elbow + E * s * 0.069 - N * 0.012, (0.009, 0.024, 0.026), "Old gold")

    # A two-piece shell, the rolled lower edge follows the arm.
    def plate(x, y, z, u, v, h, drop, main):
        def dome(a, t, k=0):
            p = (0.012 + 0.988 * t) * (pi * 0.561)
            return V(
                (
                    x + (u + k) * cos(a) * sin(p),
                    y + (v + k) * sin(a) * sin(p),
                    z + h * cos(p) - s * drop * cos(a) * sin(p),
                )
            )

        m.grid(
            [[dome(i * tau / 40, j / 24) for i in range(40)] for j in range(24, -1, -1)],
            main,
            True,
            True,
            cap=True,
        )
        m.line([dome(i * tau / 48, 0.964, 0.003) for i in range(48)], 0.0065, "Old gold", 9, True)
        m.line([dome(i * tau / 48, 1, 0.001) for i in range(48)], 0.0043, "Enamel", 8, True)

    plate(s * 0.239, 0.002, 1.342, 0.099, 0.128, 0.075, 0.021, "Pewter")
    plate(s * 0.226, 0.004, 1.395, 0.116, 0.139, 0.12, 0.029, "Pearl")
    m.ellipsoid((s * 0.331, 0.014, 1.413), (0.009, 0.016, 0.017), "Brass")
    # Natural relaxed curl of four fingers, with the thumb opposing.
    p = wrist + V((s * 0.009, 0.004, -0.044))
    m.ellipsoid(p, (0.038, 0.05, 0.065), "Gauntlet", 20, 11)
    m.ellipsoid(p + E * s * 0.023, (0.019, 0.047, 0.047), "Cuff", 16, 10)
    for j in range(4):
        y = 0.031 - 0.02 * j
        tip = 0.103 + (0.011 if j == 1 else (-0.019 if j == 3 else 0.0))
        points = [
            (0.011, y, -0.024),
            (0.014, y + 0.003, -0.056),
            (0.001, y + 0.002, -tip * 0.86),
            (-0.023, y - 0.004, -tip),
        ]
        path = [p + V((x * s, b, z)) for x, b, z in points]
        m.line(path, [0.014, 0.012, 0.011, 0.008], "Gauntlet", 10)
        m.ellipsoid(path[-1], (0.008, 0.009, 0.01), "Gauntlet", 10, 6)
    thumb = [
        p + V((x * s, y, z))
        for x, y, z in [
            (0, 0.032, 0.018),
            (-0.017, 0.047, -0.011),
            (-0.027, 0.046, -0.041),
            (-0.032, 0.032, -0.064),
        ]
    ]
    m.line(thumb, [0.023, 0.019, 0.015, 0.011], "Cuff", 11)
    m.ellipsoid(thumb[-1], (0.011, 0.011, 0.013), "Cuff")
    attach(m.commit(), root)


def scabbard(root):
    mat = frame((0.221, 0.067, 0.966), radians(12)) @ Matrix.Rotation(radians(-34), 4, "X")
    m = Mesh("Tide blade  /  at rest", MAN, mat)
    m.lathe(
        0,
        0,
        [(-0.822, 0.013, 0.019), (-0.762, 0.018, 0.031), (-0.375, 0.021, 0.036), (-0.011, 0.022, 0.038)],
        "Cuff",
        24,
    )
    m.lathe(
        0,
        0,
        [(-0.848, 0.004, 0.006), (-0.835, 0.015, 0.017), (-0.793, 0.018, 0.028), (-0.761, 0.022, 0.034)],
        "Old gold",
        24,
    )
    for z, h in [(-0.677, 0.012), (-0.218, 0.029), (-0.122, 0.019), (-0.038, 0.043)]:
        m.lathe(0, 0, [(z - h / 2, 0.023, 0.039), (z + h / 2, 0.023, 0.04)], "Brass", 28)
    m.line(
        [
            (0.0, y, z)
            for y, z in [
                (-0.124, 0.039),
                (-0.091, 0.011),
                (-0.047, 0.0),
                (0, 0.002),
                (0.05, -0.002),
                (0.095, -0.009),
                (0.12, -0.033),
            ]
        ],
        [0.009, 0.01, 0.014, 0.019, 0.013, 0.009, 0.011],
        "Old gold",
        14,
    )
    m.cyl((0, 0, 0.103), 0.017, 0.208, "Shoe leather", 22)
    for i in range(8):
        m.cyl((0, 0, 0.031 + i * 0.022), 0.0189, 0.009, "Buff leather", 18)
    m.lathe(
        0, 0, [(0.19, 0.018), (0.21, 0.028), (0.231, 0.031), (0.253, 0.017), (0.259, 0.009)], "Old gold", 20
    )
    m.ellipsoid((0.027, 0, 0.225), (0.006, 0.012, 0.012), "Enamel")
    attach(m.commit(0.0012), root)
    m = Mesh("Hangers", MAN)
    for start, z in [((0.15, 0.103, 1.036), -0.118), ((0.135, -0.089, 1.023), -0.218)]:
        m.rod(start, mat @ V((0.012, 0, z)), 0.013, "Buff leather", 9)
        m.ellipsoid(start, (0.017, 0.016, 0.016), "Brass")
    attach(m.commit(), root)


def helmet(root):
    helm = attach(anchor("Gaze", MAN, (0, 0.026, 1.559), radians(SET.get("turn", -13))), root)
    helm.rotation_euler.x = radians(2.43)
    m = Mesh("Helm  /  blued dome", MAN)
    shell = [
        (-0.017, 0.105, 0.115, 0, -0.011),
        (0.001, 0.112, 0.131, 0, -0.011),
        (0.034, 0.124, 0.138, 0, -0.003),
        (0.1, 0.129, 0.145, 0, -0.007),
        (0.156, 0.133, 0.149, 0, -0.006),
        (0.206, 0.125, 0.138, 0, -0.007),
        (0.248, 0.103, 0.116, 0, -0.009),
        (0.278, 0.071, 0.082, 0, -0.009),
        (0.298, 0.033, 0.041, 0, -0.009),
        (0.303, 0.005, 0.006, 0, -0.009),
    ]
    ring(m, shell, "Enamel", 64, sub=5)

    # A flared rear and bands continuing around the dome.
    def aft(a, t):
        b = pi + a
        r = lerp(0.139, 0.131, t)
        return V(
            (sin(b) * r, cos(b) * (0.174 - 0.036 * t) - 0.003, lerp(0.011 + 0.015 * sin(a) ** 2, 0.126, t))
        )

    m.grid(
        [[aft((j / 32 - 1) * 1.81, i / 18) for j in range(65)] for i in range(19)],
        "Blued steel",
        True,
        False,
        True,
    )
    m.line([aft((j / 32 - 1) * 1.81, 0) for j in range(65)], 0.006, "Old gold", 9)
    m.line([aft((j / 32 - 1) * 1.81, 0.94) for j in range(65)], 0.0031, "Indent", 8)
    ridge = [
        (0, -0.177, 0.014),
        (0, -0.164, 0.078),
        (0, -0.156, 0.146),
        (0, -0.147, 0.201),
        (0, -0.119, 0.256),
        (0, -0.074, 0.296),
        (0, -0.017, 0.31),
        (0, 0.049, 0.296),
        (0, 0.113, 0.24),
        (0, 0.142, 0.194),
    ]
    path = [spline([V(k) for k in ridge], i / 56) for i in range(57)]
    m.line(path, 0.012, "Old gold", 14)
    m.line([p + E * 0.008 for p in path], 0.0058, "Gilt", 9)
    m.lathe(
        0,
        -0.032,
        [(0.297, 0.035), (0.308, 0.039), (0.312, 0.026), (0.331, 0.024), (0.336, 0.032), (0.349, 0.023)],
        "Brass",
        25,
    )
    m.ellipsoid((0, -0.032, 0.337), (0.031, 0.031, 0.021), "Old gold", 24, 12)
    attach(m.commit(), helm)
    m = Mesh("Visor  /  hollow sight", MAN)

    def surface(a, z, rad=0):
        c = cos(a)
        p = max(c, 0)
        x = sin(a) * (0.146 - 0.015 * smooth(0.12, 0, z) - 0.009 * smooth(0.18, 0.245, z) + rad)
        y = (
            c * (0.169 - 0.012 * smooth(0.105, 0, z) + rad)
            + 0.037 * p**12 * (1.0 - 0.814 * smooth(0.142, 0.212, z))
            - 0.01
        )
        return V((x, y, z + 0.02 * p**3 - 0.013 * sin(a) ** 2))

    # A dark inner bowl is visible through the air gap between visor and eye shade.
    m.grid(
        [[surface((j / 40 - 1) * 1.362, z, -0.019) for j in range(81)] for z in (0.096, 0.175)],
        "Indent",
        True,
        False,
        True,
    )
    for c, z0, z1 in [(0, 0.019, 0.125), (1, 0.152, 0.219)]:

        def ring_at(a, t, d=0):
            lo = lerp(z0, 0.135, abs(a / 1.624) ** 5)
            hi = lerp(z1, 0.157, abs(a / 1.624) ** 6)
            return surface(a, lerp(lo, hi, t), d)

        m.grid(
            [[ring_at((j / 44 - 1) * 1.624, i / 18) for j in range(89)] for i in range(19)],
            "Pewter" if c == 0 else "Pearl",
            True,
            False,
            True,
        )
        for k in (0, 1):
            m.line(
                [ring_at((j / 44 - 1) * 1.624, k, 0.002) for j in range(89)],
                0.005 if k != c else 0.0072,
                "Old gold",
                11,
            )
        m.line([ring_at(0, i / 17, 0.002) for i in range(18)], 0.005, "Gilt", 11)
    for s in (-1, 1):
        for x, end, r, mat in [
            (0.116, 0.147, 0.043, "Indent"),
            (0.141, 0.151, 0.045, "Old gold"),
            (0.148, 0.159, 0.036, "Gilt"),
            (0.156, 0.162, 0.026, "Brass"),
            (0.162, 0.166, 0.013, "Old gold"),
        ]:
            m.rod((s * x, 0.004, 0.139), (s * end, 0.004, 0.139), r, mat, 32, r * 0.953)
        for j in range(5):
            f = s * (0.26 + 0.114 * j)
            m.line(
                [surface(f + 0.036 * s * t, 0.04 + 0.054 * t, 0.003) for t in (0, 0.18, 0.42, 0.75, 1)],
                0.005,
                "Indent",
                8,
            )
    attach(m.commit(), helm)
    feather(helm)


def feather(parent):
    m = Mesh("Plume  /  seven ribbons", MAN)
    start = V((0, -0.032, 0.339))
    drift = V((-0.65, -0.76, 0)).normalized()
    across = V((-drift.y, drift.x, 0))
    for j, (length, height, band, spread, end, mat) in enumerate(
        [
            (0.659, 0.129, 0.115, 0.01, -0.136, "Vermilion"),
            (0.592, 0.168, 0.054, 0.022, -0.084, "Rose"),
            (0.629, 0.064, 0.07, 0.012, -0.178, "Wine"),
            (0.566, 0.142, 0.061, 0.046, -0.136, "Vermilion"),
            (0.691, 0.117, 0.053, -0.049, -0.088, "Wine"),
            (0.444, 0.187, 0.032, -0.019, 0.041, "Rose"),
            (0.545, 0.134, 0.043, -0.068, -0.131, "Vermilion"),
        ]
    ):
        rows = []
        alt = [
            0.004,
            height * 0.654,
            height,
            height * 0.946,
            lerp(height, end, 0.405),
            lerp(height, end, 0.828),
            end - 0.026,
            end,
        ]
        for i in range(61):
            t = i / 60.0
            z = spline(alt, t) + 0.014 * sin(t * pi * 2.446 + j * 0.083) * t
            along = length * (0.99 * t + 0.01 * t * t)
            center = (
                start
                + drift * along
                + Z * z
                + across * (spread * sin(pi * t * 0.7) + 0.044 * sin(t * 4.46) * t)
            )
            r = band * (0.008 + 0.948 * (sin(pi * t) ** 0.926) * (1.24 - 0.61 * t) + 0.197 * max(0.0, 1.0 - t))
            rows.append(
                [
                    tuple(
                        center
                        + (
                            Z * (cos(k * tau / 18) + 0.073 * cos(k * tau / 9))
                            + across * 0.714 * sin(k * tau / 18)
                        )
                        * r
                    )
                    for k in range(18)
                ]
            )
        m.grid(rows, mat, True, True, cap=True)
    for k, (width, step, drop) in enumerate(
        [(0.013, 0.872, 0.029), (0.008, 0.844, 0.061), (0.007, 0.758, 0.087)]
    ):
        # Shallow fluting at the root of the plume.
        path = []
        radii = []
        for i in range(36):
            u = i / 35
            t = (u * 0.711 + 0.111) * step
            z = spline([0.012, 0.093, 0.153, 0.153, 0.087, -0.083, -0.143, -0.115], t) + drop * sin(pi * u)
            path.append(start + drift * t * 0.687 + Z * z + across * (-0.038 - 0.021 * u))
            radii.append(0.0005 + width * sin(pi * u))
        m.line(path, radii, "Rose", 10)
    attach(m.commit(), parent)


def scarf(root):
    m = Mesh("Folded hood", MAN)
    for idx, (a, b, h, mat) in enumerate(
        [(0.192, 0.16, 1.458, "Wine"), (0.174, 0.156, 1.485, "Vermilion"), (0.152, 0.13, 1.521, "Wine")]
    ):
        rows = []
        for j in range(66):
            t = tau * j / 65.0
            drop = 0.11 + idx * 0.018
            z = (
                h
                + (0.019 * cos(t - 0.51 * idx) + 0.012 * sin(3 * t + idx))
                - 0.046 * max(0, sin(t)) ** 2
                - drop * max(0, -sin(t)) ** 3
            )
            y = b * sin(t)
            if sin(t) < 0:
                y += 0.033 * sin(t)
            rows.append(
                [
                    (
                        (a + 0.028 * cos(k * tau / 13)) * cos(t),
                        y + 0.028 * cos(k * tau / 13) * sin(t),
                        z + 0.041 * sin(k * tau / 13),
                    )
                    for k in range(13)
                ]
            )
        m.grid(rows, mat, True, True, True)
    for s in (-1, 1):
        m.ellipsoid((s * 0.164, 0.11, 1.481), (0.032, 0.018, 0.032), "Old gold", 20, 13)
        m.ellipsoid((s * 0.164, 0.125, 1.481), (0.023, 0.009, 0.023), "Brass", 20, 13)
    attach(m.commit(), root)


def build():
    palette()
    root = anchor("Courier", MAN, WALKER, radians(SET.get("bearing", -8)))
    legs(root)
    coat(root)
    for s in (-1, 1):
        arm(root, s)
    scabbard(root)
    helmet(root)
    scarf(root)
