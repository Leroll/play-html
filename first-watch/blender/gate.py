"""A shallow, continuous pedestrian viaduct between the city and the statue precinct."""

from math import pi, cos, sin
from mathutils import Vector as V
from atelier import Mesh, lerp, SET
from harbor import GATE, GATE_ANGLE, BRIDGE, SURF, anchor, attach, frame, star

BORE = SET.get("span", 19.44)
HALF = 3.18
PIERS = BORE + 1.98


def street(x):
    u = abs(x)
    if u < 26:
        return 22.562 - 2.91 * (u / 26) ** 2
    if x > 0:
        return 19.652 - min(u - 26, 11.58) * 0.302
    if u < 33:
        f = (u - 26) / 7
        return 19.652 - 1.54 * f + 1.934 * f * f
    if u < 46:
        return 20.046 + (u - 33) * 0.286
    return 23.764 + min(1.0, (u - 46) / 10.4) * 4.978


def arch(root, cx, rx, base, rise, n):
    m = Mesh("Arch  /  " + str(round(cx, 1)), BRIDGE)

    def vault(a, b, inner, outer, depth, key, steps, full=False, offset=0):
        rows = []
        for j in range(steps + 1):
            t = lerp(a, b, j / steps)
            p = cos(t)
            q = sin(t)
            origin = cx + (rx + inner) * p
            x = origin if full else cx + (rx + outer) * p
            z = street(x) - 0.226 if full else base + (rise + outer) * q
            h = base + (rise + inner) * q
            rows.append(
                [
                    (origin, offset - depth, h),
                    (x, offset - depth, z),
                    (x, offset + depth, z),
                    (origin, offset + depth, h),
                ]
            )
        m.grid(rows, key, False, True, cap=True)

    vault(0, pi, 0, 0, HALF, "Lime", 128, True)
    big = rx > 10
    thick = 1.088 if big else 0.587
    # The arch ring appears on both facades and continues along the intrados.
    for j in range(n):
        vault(
            j * pi / n + 0.0004,
            (j + 1) * pi / n - 0.0004,
            -0.049,
            thick,
            HALF + 0.101,
            ("Cream", "Moulding", "Lime", "Cream", "Lime")[j % 5],
            6,
        )
    vault(0, pi, -0.132, 0.129, HALF + 0.185, "Moulding", 132)
    vault(0, pi, thick - 0.11, thick + 0.131, HALF + 0.163, "Stone", 132)
    for f in (-1, 1):
        vault(0, pi, -0.09, 0.025, 0.23, "Stone", 105, offset=2.434 * f)
    attach(m.commit(0.04), root)


def pier(m, x, w, h, large):
    depth = HALF * 2 + 0.012
    m.box((x, 0, h * 0.5 - 0.69), (w + 0.023, depth, h + 1.32), "Lime")
    for z, dx, dy, b, key in [
        (0.13, 1.152, 2.56, 1.749, "Stone"),
        (0.97, 1.46, 2.91, 0.233, "Moulding"),
        (1.94, 0.725, 1.786, 1.828, "Cream"),
        (2.861, 1.061, 2.133, 0.348, "Moulding"),
    ]:
        m.box((x, 0, z), (w + dx, depth + dy, b), key)
    for f in (-1, 1):
        if large:
            m.box((x, 3.353 * f, 10.62), (w - 0.48, 0.49, 15.324), "Cream")
        else:
            m.box((x, 3.161 * f, h * 0.5), (w - 0.36, 0.287, h - 0.55), "Cream")
    if large:
        for z, dx, dy, b, key in [
            (h + 0.25, 0.16, 0.087, 1.766, "Cream"),
            (h + 1.177, 0.58, 0.45, 0.235, "Stone"),
            (h + 1.51, -0.076, 0.0, 0.464, "Cream"),
            (h + 1.782, 0.535, 0.49, 0.181, "Moulding"),
        ]:
            for f in (-1, 1):
                m.box((x, f * 3.0, z), (w + dx, 1.262 + dy, b), key)
    pt = frame(GATE, GATE_ANGLE) @ V((x, 0, 0))
    SURF.append((pt.x, pt.y, w * 0.487 + 0.621, 4.616))


def colors(root):
    for s in (-1, 1):
        for f in (-1, 1):
            m = Mesh("Compass banner  /  " + ("north" if f > 0 else "south"), BRIDGE)
            cx = PIERS * s
            z = street(cx) - 0.378
            y = 4.03 * f
            m.rod((cx - 1.99, y, z), (cx + 1.99, y, z), 0.071, "Dark bronze", 12)
            for side in (-1, 1):
                m.ellipsoid((cx + side * 2.037, y, z), (0.116,) * 3, "Gilt")
                m.rod((cx + side * 1.858, f * 3.125, z), (cx + side * 1.858, y, z), 0.058, "Dark bronze", 9)

            def xy(u, t, d=0):
                dx = u - (0.094 + 0.093 * sin(t * 6 + 1.02 * s)) * t * t
                dz = -8.328 * t - 1.468 * (1 - abs(u) / 1.633) * t**7
                dy = 0.094 * sin(4.0 * u + t * 2) + 0.196 * sin(7 * t + s + u * 0.4) * t + 0.194 * t
                return (cx + dx, y + f * (dy + d), z + dz)

            m.grid(
                [[xy(j * 3.26 / 40 - 1.63, i / 65) for j in range(41)] for i in range(66)],
                "Red",
                True,
                False,
                f < 0,
            )
            star(m, lambda u, v: xy(u, 0.45 - v * 0.116, 0.023), 1.22, 1.608)
            for h in (-1, 1):
                m.grid([[xy(h * u, j / 65, 0.023) for u in (1.42, 1.498)] for j in range(66)], "Brass")
            attach(m.commit(), root)


def build():
    root = anchor("The crossing", BRIDGE, GATE, GATE_ANGLE)
    arch(root, 0, BORE, 3.06, 17.425, 43)
    m = Mesh("Springers  /  stepped cutwaters", BRIDGE)
    ends = []
    for s in [-1, 1]:
        x = BORE
        radii = [5.981, 5.374, 5.036] if s < 0 else [4.14]
        if BORE < 22.5:
            radii = (
                [5.27, 4.886, 4.33, (68.19 - BORE - 3.96 - 3 * 2.133 - 1.844) * 0.5 - 5.27 - 4.886 - 4.33]
                if s < 0
                else [
                    (39.424 - BORE - 3.96 - 2.133 - 1.844) * 0.273,
                    (39.424 - BORE - 3.96 - 2.133 - 1.844) * 0.227,
                ]
            )
        for j, r in enumerate(radii):
            w = 3.96 if not j else 2.133
            mid = (x + w * 0.5) * s
            pier(m, mid, w, street(mid) - 0.409, j == 0)
            pos = (x + w + r) * s
            top = street(pos) - 2.46
            arch(root, pos, r, top - r, r, 15)
            x += 2 * r + w
        pier(m, s * (x + 0.922), 1.844, street(x * s) - 0.119, False)
        ends.append((x + 1.844) * s)
    attach(m.commit(0.078), root)
    m = Mesh("Pedestrian deck  /  coping", BRIDGE)
    for dz, h, w, mat, ys in [
        (-0.476, 0.79, 6.54, "Stone", [0]),
        (-0.118, 0.255, 6.692, "Moulding", [0]),
        (0.029, 0.074, 5.922, "Terrace", [0]),
        (0.463, 0.948, 0.531, "Lime", [-2.9, 2.9]),
        (0.985, 0.129, 0.627, "Cream", [-2.9, 2.9]),
    ]:
        for y in ys:
            rows = []
            for i in range(181):
                x = lerp(ends[0], ends[1], i / 180.0)
                z = street(x) + dz
                rows.append(
                    [
                        (x, y + dy, z + dh)
                        for dy, dh in [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
                    ]
                )
            m.grid(rows, mat, False, True, cap=True)
    attach(m.commit(0.038), root)
    colors(root)
    crossing(root)


def crossing(root):
    from town import hipped

    # A roofed gate at the castle end, open down the axis of the bridge.
    m = Mesh("West gate  /  the last stair", BRIDGE)
    for i in range(28):
        m.box((-46.186 - 10.4 * i / 28, 0, 23.42 + (i + 1) * 4.978 / 28), (0.374, 5.586, 0.847), "Cream")
    for s in (-1, 1):
        m.box((-46.686, s * 3.027, 25.124), (3.382, 1.287, 3.996), "Cream")
        m.box((-46.686, s * 3.027, 24.1), (3.553, 1.412, 0.686), "Stone")
        m.box((-46.686, s * 3.027, 26.806), (3.556, 1.513, 0.247), "Moulding")
    rows = []
    for i in range(51):
        a = i * pi / 50
        y = 2.384 * cos(a)
        z = 27.115 + 2.384 * sin(a)
        rows.append([(-48.377, y, z), (-48.377, y, 30.11), (-44.995, y, 30.11), (-44.995, y, z)])
    m.grid(rows, "Lime", False, True, cap=True)
    for s in [-1, 1]:
        m.box((-46.686, s * 3.027, 28.549), (3.382, 1.287, 3.19), "Cream")
    m.box((-46.686, 0, 30.242), (3.72, 7.62, 0.335), "Moulding")
    attach(m.commit(0.041), root)
    m = Mesh("West gate  /  canopy", BRIDGE, frame((-46.686, 0, 0), pi / 2))
    hipped(m, 7.961, 4.112, 30.562, 1.378, "Sienna", 0.641, True)
    attach(m.commit(0.036), root)
