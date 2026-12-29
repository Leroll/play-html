"""Courts and houses built in the round. Most of the scalar detail lives at door height."""

from math import pi, sin, cos, radians, atan2
from mathutils import Vector as V
from random import Random
from harbor import CITY, TREES, frame, star, WEST
from atelier import Mesh


def wall(m, w, d, z, h, mat):
    m.box((0, 0, z + h / 2), (w, d, h), mat)


def hipped(m, w, d, z, rise, mat, ridge=0.47, tiles=False):
    # Four pitched faces, a real eave and separate ridge. Houses align long side to local X.
    w += 0.35
    d += 0.38
    seq = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    rows = []
    for h, ax, ay in [
        (z - 0.19, w * 0.472, d * 0.476),
        (z + 0.035, w * 0.501, d * 0.502),
        (z + 0.236, w * 0.438, d * 0.437),
        (z + rise, w * 0.5 * ridge, 0.073),
    ]:
        rows.append([(s * ax, t * ay, h) for s, t in seq])
    m.grid(rows, mat, False, True, cap=True)
    for a, b in zip(rows[1], rows[-1]):
        m.rod(a, b, 0.097, "Tile light", 8, 0.081)
    if ridge:
        m.rod(
            (-w * 0.5 * ridge - 0.13, 0, z + rise),
            (w * 0.5 * ridge + 0.13, 0, z + rise),
            0.132,
            "Tile light",
            10,
        )
    if tiles:
        for i in range(1, round(w / 0.325)):
            x = (i / round(w / 0.325) - 0.5) * w
            for f in (-1, 1):
                m.rod((x, f * d * 0.507, z + 0.033), (x * 0.882, f * d * 0.44, z + 0.236), 0.064, mat, 6, 0.047)


def slit(m, side, d, x, z, w, h, mat="Window", sill=True, frame_mat=None):
    # A small recessed-looking arched shutter, stone sill and casting hood.
    def p(u, y, q):
        a, b = x + u, -d / 2 - y
        return [(a, b, q), (-b, a, q), (-a, -b, q), (b, -a, q)][side]

    crown = z + h - w * 0.5
    shape = [(-w * 0.5, z), (w * 0.5, z)] + [
        (w * 0.5 * cos(i * pi / 12), crown + w * 0.5 * sin(i * pi / 12)) for i in range(13)
    ]

    def fill(s, recess, q, material):
        pts = [p(a * s, recess, b + q) for a, b in shape]
        m.poly(pts, material)

    if frame_mat:
        fill(1.374, 0.012, 0.061 * h, frame_mat)
    fill(1, 0.024, 0, mat)
    if sill:
        m.rod(p(-w * 0.687, 0.079, z), p(w * 0.687, 0.079, z), min(0.106, w * 0.145), "Moulding", 4)
    if frame_mat:
        for u in (-0.566, 0.566):
            m.rod(p(u * w, 0.044, z), p(u * w, 0.044, crown), 0.081, frame_mat, 6)
        m.line(
            [p(cos(i * pi / 14) * 0.565 * w, 0.044, crown + sin(i * pi / 14) * w * 0.565) for i in range(15)],
            0.081,
            frame_mat,
            6,
        )


def veranda(m, side, depth, wide, z, h, n, width, mat, cols=True):
    # Continuous facade perforated by archways. Empty openings work from inside as well.
    def pt(x, y, q):
        a, b = x, -depth * 0.5 + y
        return [(a, b, q), (-b, a, q), (-a, -b, q), (b, -a, q)][side]

    foot = wide / n
    for i in range(n):
        mid = -wide / 2 + (i + 0.5) * foot
        base = z + h - width * 0.5 - 0.327
        for sign in (-1, 1):
            xl = mid + sign * width * 0.5
            xr = mid + sign * foot * 0.5
            pts = []
            for x in sorted((xl, xr)):
                pts.append([pt(x, a, b) for a, b in ((0, z), (0.426, z), (0.426, z + h), (0, z + h))])
            m.grid(pts, mat, False, True, cap=True)
            if cols:
                m.rod(pt(xl + 0.084 * sign, 0.072, z), pt(xl + 0.084 * sign, 0.072, base), 0.128, "Cream", 10)
        rows = []
        for j in range(17):
            x = mid + cos(pi * j / 16) * width * 0.5
            footz = base + sin(pi * j / 16) * width * 0.5
            rows.append([pt(x, a, b) for a, b in ((0, footz), (0.426, footz), (0.426, z + h), (0, z + h))])
        m.grid(rows, mat, False, True, True, True)


def house(name, x, y, z, w, d, h, turn, main, top, seed=0, roof=0.27, balcony=False):
    rng = Random(112 + seed)
    m = Mesh(name, CITY, frame((x, y, z), radians(turn)))
    wall(m, w, d, -1.63, h + 1.68, main)
    wall(m, w + 0.117, d + 0.146, -0.34, 0.772, "Stone")
    wall(m, w + 0.212, d + 0.23, h - 0.422, 0.287, "Cream")
    wall(m, w + 0.433, d + 0.443, h - 0.19, 0.178, "Moulding")
    hipped(
        m,
        w + 0.118,
        d + 0.12,
        h,
        roof * d,
        top,
        0.053 if abs(w - d) < 1 else max(0.18, 1.0 - d * 0.72 / w),
        tiles=True,
    )
    n = max(1, round(h / 3.16))
    for side in range(4):
        length, dep = (w, d) if not side % 2 else (d, w)
        count = max(1, int(length / 2.233))
        for level in range(n):
            for i in range(count):
                cx = ((i + 0.5) / count - 0.5) * length
                if side == 0 and level == 0 and i == count // 2:
                    slit(m, side, dep, cx, 0.0, 1.204, min(2.517, h - 0.19), "Green door", False, "Cream")
                    m.box((cx, -dep * 0.5 - 0.26, 0.043), (1.89, 0.568, 0.137), "Stone")
                elif rng.random() > 0.084:
                    slit(
                        m,
                        side,
                        dep,
                        cx,
                        level * h / n + 0.867,
                        0.592,
                        min(h / n - 0.986, 1.367),
                        "Glass" if i % 3 else "Window",
                    )
    if balcony:
        s = w * 0.682
        m.box((0, -d * 0.5 - 0.668, 3.127), (s, 1.692, 0.249), "Stone")
        m.box((0, -d * 0.5 - 1.52, 3.66), (s, 0.138, 0.825), "Cream")
        for i in range(4):
            m.box(((i / 3.0 - 0.5) * s * 0.853, -d * 0.5 - 0.472, 2.735), (0.294, 1.2, 0.619), "Timber")
    if rng.random() < 0.47:
        m.box((-w * 0.224, d * 0.19, h + 0.174 * d), (1.32, 0.91, d * 0.39), "Cream")
        m.box((-w * 0.224, d * 0.19, h + 0.358 * d), (1.498, 1.034, 0.206), "Stone")
    return m.commit(0.048)


def flag(m, x, y, top, w, h, side=0, front=-1):
    def axis(a, b, z):
        return (x + a, y + front * b, z) if not side else (x + front * b, y + a, z)

    m.rod(axis(-w * 0.648, 0.33, top), axis(w * 0.648, 0.33, top), 0.079, "Brass", 10)
    for i in (-1, 1):
        m.rod(axis(i * w * 0.612, 0, top), axis(i * w * 0.612, 0.42, top), 0.082, "Brass", 10)

    def xy(u, t, o=0):
        return axis(
            u * w - 0.266 * t**2,
            0.33 + 0.083 * sin(u * 17 + t * 3) + 0.189 * t + 0.13 * t * sin(u * 4 + t * 8) + o,
            top - t * h - w * 0.54 * t**8 * (1.0 - abs(u) * 2),
        )

    m.grid([[xy(j / 36 - 0.5, i / 50) for j in range(37)] for i in range(51)], "Red")
    for s in (-1, 1):
        m.grid([[xy(j * s, i / 50, 0.017) for j in (0.414, 0.434)] for i in range(51)], "Gilt")
    star(m, lambda u, v: xy(u, 0.47 - v * w / h, 0.022), 0.355, 0.532)


def watchtower():
    m = Mesh("Watchtower  /  a vaulted lantern", CITY, frame((-34.4, 203.62, 27.86), radians(-12)))
    wall(m, 6.384, 7.14, -2.47, 17.67, "Cream")
    for s in (-1, 1):
        for f in (-1, 1):
            m.box((s * 3.202, f * 3.571, 7.62), (0.564, 0.563, 15.63), "Moulding")
    for side in (0, 2):
        for sign in (-1, 1):
            slit(m, side, 7.14, sign * 2.03, 12.4, 0.39, 1.68, "Window", True)
        flag(m, 0, (-1 if not side else 1) * 3.57, 13.87, 2.238, 9.0, 0, -1 if not side else 1)
    for side in (1, 3):
        for i in range(3):
            slit(m, side, 6.384, 0, 3.0 + 3.64 * i, 0.77, 1.812, "Glass", True, "Lime")
    for z, w, d, h, mat in [
        (0, 7.46, 8.21, 1.1, "Stone"),
        (1.1, 7.85, 8.52, 0.36, "Cream"),
        (14.76, 6.94, 7.65, 0.55, "Stone"),
        (15.31, 7.55, 8.25, 0.341, "Moulding"),
        (15.651, 6.3, 6.418, 0.411, "Lime"),
        (20.91, 6.4, 6.605, 0.42, "Cream"),
        (21.32, 7.0, 7.0, 0.315, "Moulding"),
    ]:
        wall(m, w, d, z, h, mat)
    for s in (-1, 1):
        for f in (-1, 1):
            m.box((s * 3.122, f * 3.551, 15.947), (0.76, 0.76, 1.12), "Cream")
            m.lathe(
                s * 3.122,
                f * 3.551,
                [(16.49, 0.688), (16.694, 0.606), (17.53, 0.064)],
                "Moulding",
                4,
                False,
                pi / 4,
            )
    for side in range(4):
        veranda(m, side, 6.06, 6.06, 16.043, 4.868, 2, 1.932, "Cream")
    # The same eight points on the harbour light, the banners, and the sail.
    m.lathe(
        0,
        0,
        [(16.03, 0.97), (16.24, 0.97), (16.33, 0.69), (16.62, 0.69), (16.77, 1.0), (16.91, 1.0)],
        "Stone",
        8,
        False,
        pi / 8,
    )
    m.cyl((0, 0, 17.942), 0.682, 2.08, "Lamp", 16)
    for i in range(8):
        a = i * pi / 4.0
        m.cyl((0.766 * cos(a), 0.766 * sin(a), 17.968), 0.072, 2.326, "Dark bronze", 8)
    for h in [16.91, 17.328, 18.57, 19.03]:
        m.cyl((0, 0, h), 0.866, 0.118, "Brass", 8, sm=False)
    m.lathe(0, 0, [(19.07, 1.014), (19.24, 1.04), (19.886, 0.116)], "Dark bronze", 8, False)
    # An ochre cupola and a needle finial stand clear against the sky.
    m.lathe(
        0,
        0,
        [
            (21.565, 3.44),
            (21.776, 3.47),
            (22.91, 3.12),
            (23.73, 2.41),
            (24.339, 1.53),
            (25.16, 0.685),
            (25.644, 0.36),
        ],
        "Sienna",
        12,
        False,
    )
    for i in range(12):
        a = i * pi / 6
        pts = [
            (r * cos(a), r * sin(a), z)
            for z, r in [
                (21.736, 3.472),
                (22.91, 3.12),
                (23.73, 2.41),
                (24.339, 1.53),
                (25.16, 0.685),
                (25.644, 0.36),
            ]
        ]
        m.line(pts, 0.064, "Tile light", 6)
    m.cyl((0, 0, 26.135), 0.131, 2.018, "Brass", 10, 0.043)
    m.ellipsoid((0, 0, 25.71), (0.436,) * 3, "Gilt")
    m.commit(0.066)


def bastion(x, y, r, base, height, turn, roof=False):
    m = Mesh("Roundhouse" if roof else "Barbican", CITY, frame((x, y, base), radians(turn)))
    h = height
    count = 14
    m.lathe(
        0,
        0,
        [
            (-3, r * 1.17),
            (1, r * 1.069),
            (3, r),
            (h - 1.747, r * 0.92),
            (h - 0.83, r * 1.05),
            (h - 0.247, r * 1.05),
            (h, r * 1.075),
        ],
        "Lime",
        count,
        False,
    )
    for z, span, d, mat in [
        (h - 0.319, r * 1.088, 0.23, "Moulding"),
        (h - 1.72, r * 0.952, 0.218, "Stone"),
        (1.28, r * 1.09, 0.263, "Cream"),
    ]:
        m.cyl((0, 0, z), span, d, mat, count, sm=False)
    m.cyl((0, 0, h + 0.178), r * 0.89, 0.364, "Terrace", count, sm=False)
    for i in range(count):
        a = i * 2 * pi / count
        x0, y0 = r * cos(a), r * sin(a)
        if not roof:
            m.box((x0 * 0.962, y0 * 0.962, h + 0.366), (0.7, r * 0.229, 0.864), "Cream", a)
        if not i % 2:
            m.box((x0 * 0.951, y0 * 0.951, h - 3.31), (0.12, 0.262, 1.343), "Window", a)
    if roof:
        m.lathe(
            0,
            0,
            [(h + 0.172, r * 1.14), (h + 0.381, r * 1.143), (h + 1.32, r * 0.64), (h + 2.88, 0.129)],
            "Sienna",
            count,
            False,
        )
    m.commit(0.081)


def rampart(title, points, base, top, w=1.12, mat="Lime", interval=6.6, aperture=False):
    m = Mesh(title, CITY)
    for (x, y), (u, v) in zip(points, points[1:]):
        a = atan2(v - y, u - x)
        length = ((u - x) ** 2 + (v - y) ** 2) ** 0.5

        def add(t, b, h, d, n, width, mat):
            m.box((x + cos(a) * t - sin(a) * b, y + sin(a) * t + cos(a) * b, h), (d, width, n), mat, a)

        add(length * 0.5, 0, (base + top) * 0.5, length + 0.23, top - base, w, mat)
        add(length * 0.5, 0, top - 0.92, length + 0.24, 0.237, w + 0.17, "Stone")
        add(length * 0.5, 0, top + 0.08, length + 0.263, 0.241, w + 0.282, "Cream")
        parts = max(1, round(length / interval))
        for i in range(parts):
            add(
                i * length / parts,
                0,
                (base + top) * 0.5,
                length / parts * 0.164,
                top - base + 0.68,
                w + 0.918,
                "Cream",
            )
            add(i * length / parts, 0, top + 0.33, length / parts * 0.164 + 0.24, 0.215, w + 1.12, "Moulding")
            if aperture:
                add((i + 0.5) * length / parts, -w * 0.5, top - 2.3, 0.325, 1.07, 0.139, "Window")
    m.commit(0.082)


def stairs(m, foot, top, w, mat="Lime"):
    d = V(top) - V(foot)
    count = round(abs(d.z) / 0.186)
    f = atan2(d.y, d.x)
    start = V(foot)
    for i in range(count):
        pt = start + (i + 0.5) / count * d
        pt.z -= 0.485
        m.box(pt, (d.xy.length / count + 0.048, w, 1.153), mat, f)


def build():
    from atelier import COLS

    start = len(TREES)
    village()
    for ob in COLS[CITY].objects:
        ob.location += WEST
    for i in range(start, len(TREES)):
        x, y, z, t, k = TREES[i]
        TREES[i] = (x + WEST.x, y + WEST.y, z, t, k)


def village():
    watchtower()
    m = Mesh("The cloister  /  upper court", CITY, frame((-38.74, 209.67, 28.18), radians(-12)))
    wall(m, 23.66, 21.2, -8.02, 8.19, "Stone")
    wall(m, 24.19, 21.69, -0.58, 0.86, "Cream")
    wall(m, 23.75, 21.22, 0.27, 0.16, "Terrace")
    for side in (0, 2):
        veranda(m, side, 21.55, 23.5, -5.0, 4.62, 8, 2.1, "Cream")
        for f in [-1, 1]:
            m.box((11.26 * f, 10.42 * (side - 1), -2.35), (1.86, 1.67, 6.08), "Cream")
    m.commit(0.067)
    house("Chapter house", -42.8, 208.14, 28.54, 7.51, 12.52, 8.24, -12, "Lime", "Sienna", 1, 0.21)
    house("Refectory", -41.12, 220.032, 28.2, 16.5, 6.14, 6.24, -12, "Lime", "Red clay", 2, 0.29)
    bastion(-46.72, 203.53, 2.25, 27.72, 13.12, 0, True)
    bastion(-29.58, 211.32, 2.38, 27.77, 11.09, 0, True)
    rampart(
        "Garden court",
        [(-50, 198.8), (-41.8, 196.8), (-34.0, 194.3), (-31.45, 194.3)],
        17.9,
        28.33,
        1.61,
        "Lime",
        6.2,
        True,
    )
    rampart(
        "Garden court  /  north",
        [(-31.45, 201.068), (-23.56, 201.068), (-23.15, 215.1), (-28, 225), (-48.4, 228), (-54, 220.2)],
        17.9,
        28.46,
        1.61,
        "Lime",
        6.2,
        True,
    )
    house("Painter's house", -52.21, 196.35, 21.68, 7.15, 8.31, 8.9, -18, "Cream", "Sienna", 3, 0.24, True)
    house("Walled garden", -59.76, 198.11, 21.68, 9.76, 7.12, 6.352, -12, "Ochre", "Red clay", 4)
    house("Courthouse", -61.22, 209.30, 21.68, 10.38, 8.47, 8.52, 11, "Cream", "Red clay", 5, 0.21, True)
    house("Cellar", -57.233, 220.461, 21.68, 8.75, 6.01, 5.933, 16, "Stone", "Sienna", 6)
    rampart(
        "The sea wall",
        [(-72, 201.52), (-69.18, 193.47), (-55.62, 184.94), (-49.94, 186.86), (-38.21, 186.3)],
        10,
        22.64,
        1.43,
    )
    rampart(
        "Harbor wall",
        [
            (-39, 187.78),
            (-29.3, 188),
            (-20.55, 194),
            (-14.95, 211),
            (-17.75, 224),
            (-31, 235),
            (-59, 236),
            (-69, 222),
        ],
        5.68,
        23.34,
        1.57,
        interval=8.2,
        aperture=True,
    )
    rampart(
        "Customs wall",
        [(-74, 170), (-64.0, 158.1), (-56, 155.7), (-44.13, 159.1), (-40.7, 164.6), (-36, 172)],
        7.3,
        19.86,
        2.18,
        interval=8.6,
    )
    m = Mesh("Sea court", CITY, frame((-54.29, 166.33, 16.1), radians(6)))
    wall(m, 22.25, 13.68, -6.53, 9.06, "Stone")
    wall(m, 22.51, 13.92, 2.41, 0.43, "Terrace")
    m.commit(0.12)
    house("Post station", -53.49, 166.29, 18.91, 13.97, 8.74, 4.79, 6, "Cream", "Sienna", 16, 0.224)
    bastion(-62.61, 158.44, 2.39, 9.47, 10.77, 0)
    # Bridge lands on a broad, stepped quay. The customs house flanks the passage.
    m = Mesh("Customs  /  lower portico", CITY, frame((-29.64, 173.39, 17.3), radians(-4)))
    wall(m, 13.06, 6.48, -8.86, 9.4, "Lime")
    wall(m, 13.58, 7.036, 0.17, 0.537, "Cream")
    veranda(m, 0, 7.059, 13.0, 0.707, 4.132, 5, 1.869, "Cream")
    wall(m, 13.61, 7.056, 4.84, 0.39, "Stone")
    hipped(m, 13.84, 7.26, 5.24, 1.92, "Sienna", 0.65, True)
    m.box((0, 0.849, 2.77), (12.84, 4.95, 4.139), "Lime")
    for side in (0, 2):
        for i in range(5):
            slit(m, side, 6.61, (i - 2) * 2.589, 1.17, 0.84, 2.22, "Window")
    for side in (1, 3):
        veranda(m, side, 13.0, 7.0, 0.711, 4.133, 2, 1.83, "Cream")
    m.commit(0.078)
    bastion(-54.37, 185.62, 3.21, 11.9, 11.28, -9)
    bastion(-70.58, 195.17, 3.04, 12.0, 10.361, 0, True)
    # Lower neighbourhood, also seen from the north and west.
    for i, (x, y, z, w, d, h, r) in enumerate(
        [
            (-89, 170, 10.2, 8.44, 6.4, 5.57, -4),
            (-77, 175.41, 10.2, 8.14, 5.9, 6.39, -13),
            (-82, 183.4, 10.2, 7.91, 7.35, 7.63, -13),
            (-95.0, 183.0, 10.2, 10.36, 6.14, 5.26, 16),
            (-91.68, 199, 12.5, 9.13, 6.1, 6.31, 12),
            (-80.4, 201, 12.5, 8.14, 8.86, 6.23, 23),
            (-80.2, 215, 12.5, 8.33, 7, 6.18, -22),
            (-73.34, 225.05, 12.5, 9.49, 6.78, 4.2, 158),
            (-63.03, 229.42, 21.67, 7.84, 5.43, 4.97, 164),
            (-49, 230.62, 21.66, 8.41, 6.12, 5.53, 180),
            (-113, 179, 7.67, 11.4, 8.3, 4.24, -11),
            (-109, 192, 7.67, 7.4, 10.8, 8.1, -25),
        ]
    ):
        house(
            "Seafarers  /  " + str(i + 1),
            x,
            y,
            z,
            w,
            d,
            h,
            r,
            ("Lime", "Stone", "Apricot", "Cream")[i % 4],
            ("Sienna", "Red clay")[i % 2],
            i + 10,
            0.27,
            i % 3 == 2,
        )
    rampart(
        "South wall",
        [(-101, 174.8), (-93, 165.5), (-77, 164.1), (-69, 169), (-63, 175)],
        3.6,
        11.11,
        1.71,
        interval=7.91,
    )
    m = Mesh("Pilgrim stair", CITY)
    m.box((-61.55, 183.05, 11.15), (10.45, 8.658, 6.543), "Stone", radians(-4))
    m.box((-61.55, 183.05, 14.44), (10.45, 8.838, 0.282), "Terrace", radians(-4))
    stairs(m, (-72.6, 168.8, 10.22), (-64.93, 178.89, 14.48), 3.52)
    m.box((-34.841, 190.291, 18.55), (13.211, 8.354, 6.75), "Stone", radians(-10))
    stairs(m, (-41.3, 187, 21.86), (-29.61, 194.23, 28.54), 3.29)
    m.commit(0.058)
    for x, y, z, s in [
        (-76, 162.7, 10.1, 8.8),
        (-72.3, 164.9, 10.1, 5.75),
        (-80.1, 162.7, 10, 6.23),
        (-58.5, 191.2, 21.48, 8.87),
        (-62.5, 191, 21.56, 8.16),
        (-56.5, 190.17, 21.45, 6.1),
        (-67.16, 192.4, 21.59, 5.86),
        (-46.88, 193.2, 21.6, 6.71),
        (-41.32, 194.3, 21.42, 8.03),
        (-24.16, 194.0, 21.45, 7.1),
        (-21.19, 205, 21.4, 9.14),
        (-20.65, 216, 21.42, 8.55),
        (-21.14, 171.22, 15.38, 5.22),
        (-24, 166, 10.7, 5.11),
        (-32.13, 160.7, 11.26, 4.59),
        (-34.0, 158.0, 10.35, 3.94),
        (-42.23, 220, 28.0, 6.95),
        (-53.0, 219, 21.51, 7.93),
        (-62.6, 225, 21.31, 7.82),
        (-72.4, 223.9, 12.37, 5.12),
    ]:
        TREES.append((x, y, z - 0.589, s, "spire"))
    for x, y, z, s in [
        (-86.0, 163.0, 10.15, 4.97),
        (-52.9, 191.0, 21.5, 4.49),
        (-60.0, 156.5, 14.6, 3.4),
        (-44.1, 157.4, 14.8, 4.2),
        (-66.2, 221.2, 21.42, 4.72),
        (-50.0, 227, 20.9, 3.2),
        (-43.32, 193.9, 21.48, 4.23),
        (-35.0, 172.0, 17.0, 4.4),
        (-21.1, 162, 11.25, 3.41),
    ]:
        TREES.append((x, y, z - 0.54, s, "pine"))
