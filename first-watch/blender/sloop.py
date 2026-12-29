"""A small trading cutter. Hull stations, spars and running rigging in boat space."""

from math import pi, sin, cos, radians
from mathutils import Vector as V
from atelier import Mesh, SET, lerp
from harbor import E, N, Z, HULL, SHIP, anchor, attach, pigment, star


def width(t):
    return 0.072 + 1.928 * max(0.0, 1 - t * t) ** 0.687 * (1.0 - 0.23 * t) + 0.976 * max(0.0, -t) ** 9


def high(t):
    return 1.236 + 0.935 * max(t, 0) ** 2.42 + 0.544 * max(-t, 0) ** 2.58


def section(t, a, z, side=1):
    return V((width(t) * a * side, 5.23 * t, z))


def hull(root):
    wood = Mesh("Strakes  /  elm on oak", SHIP)
    deck = Mesh("Teak  /  deck and transom", SHIP)
    gunwale = Mesh("Rails  /  brass belaying pins", SHIP)
    stations = [i / 36 - 1 for i in range(73)]
    mats = [
        "Tar",
        "Tar",
        "Tar",
        "Midnight",
        "Chestnut",
        "Saddle",
        "Chestnut",
        "Pine oil",
        "Chestnut",
        "Saddle",
        "Tar",
        "Chestnut",
        "Pine oil",
        "Chestnut",
        "Saddle",
        "Tar",
    ]

    def bottom(t):
        return -0.862 + 0.743 * t * t

    def loft(t):
        z = high(t)
        return [
            (0, bottom(t)),
            (0.18, bottom(t) + 0.03),
            (0.51, lerp(bottom(t), -0.041, 0.5)),
            (0.827, -0.018),
            (0.878, 0.12),
            (0.943, 0.316),
            (0.972, 0.521),
            (0.976, 0.546),
            (0.998, 0.797),
            (1.0, 0.854),
            (1.0, z - 0.113),
            (0.972, z + 0.024),
            (0.871, z + 0.061),
            (0.813, z - 0.20),
            (0.77, 0.71),
            (0, 0.67),
        ]

    # Side planking has a turned-in bulwark, a closed stem and transom.
    for s in (-1, 1):
        rows = [[section(t, u, z, s) for u, z in loft(t)] for t in stations]
        wood.grid(rows, lambda i, j: mats[i], True, False, s > 0)
        for i in (0, -1):
            wood.poly(rows[i] if (s < 0) == (i < 0) else list(reversed(rows[i])), "Chestnut")
        for a, z, r, mat in [
            (1.008, -0.092, 0.058, "Tar"),
            (0.962, -0.196, 0.043, "Brass"),
            (0.999, -0.41, 0.026, "Pine oil"),
            (0.923, 0.067, 0.082, "Gunwale"),
        ]:
            gunwale.line([section(t, a, high(t) + z, s) for t in stations], r, mat, 10)
        for t in [i * 0.095 for i in range(-10, 11)]:
            a = section(t, 1.007, high(t), s)
            b = section(t, 0.998, max(0.4, high(t) - 0.563), s)
            gunwale.rod(b, a, 0.047, "Saddle", 7, 0.081)
            gunwale.ellipsoid(a - Z * 0.188 + E * 0.022 * s, (0.076, 0.068, 0.06), "Brass", 7, 5)
        for t in [-0.96, -0.777, -0.574, -0.352, -0.29, -0.21, 0, 0.22, 0.54, 0.74, 0.929]:
            a = section(t, 0.89, high(t), s)
            gunwale.rod(a - Z * 0.386, a + Z * 0.248, 0.069, "Chestnut", 9, 0.079)
            gunwale.ellipsoid(a + Z * 0.248, (0.097,) * 3, "Gunwale", 8, 6)
        for i in range(9):
            u = i * 0.092

            def plank(t, b, h):
                return section(t, u + b * 0.089, 0.879 + t * t * 0.121 + h, s)

            deck.grid(
                [[plank(t, b, h) for b, h in [(0, 0), (1, 0), (1, -0.132), (0, -0.132)]] for t in stations],
                ["Teak", "Pine oil", "Teak"][i % 3],
                False,
                True,
                flip=s < 0,
                cap=True,
            )
        for t, sgn in [(-0.735, -1), (0.772, 1)]:
            for z in (0, 0.057):
                deck.line([section(t + s2 * 0.02, 0.9, high(t) + z, s) for s2 in [-1, 1]], 0.04, "Brass")
        gunwale.line([section(t, 0.918, high(t) + 0.23, s) for t in stations[:25]], 0.04, "Timber", 8)
    for z0, z1, mat in [(0.026, 0.071, "Tar"), (0.114, 0.16, "Brass"), (0.21, 0.32, "Chestnut")]:
        wood.grid([[section(-1.001, a, z) for a in [-1, 1]] for z in (high(-1) - z0, high(-1) - z1)], mat)
    for end in [-1, 1]:
        t = end
        gunwale.rod(
            section(t, 0.94, high(t) + 0.049, -1), section(t, 0.94, high(t) + 0.049), 0.086, "Gunwale", 10
        )
    wood.box((0, -5.196, 1.206), (1.844, 0.123, 0.991), "Chestnut")
    stern = [(0, -5.23, -0.169), (0, -5.161, 0.892), (0, -5.294, 1.39), (0, -5.475, 2.13)]
    wood.line(stern, [0.093, 0.153, 0.155, 0.143], "Saddle", 10)
    wood.box((0, -5.448, 0.492), (0.15, 0.52, 1.42), "Chestnut")
    gunwale.rod((0, -5.48, 2.13), (0, -3.91, 1.888), 0.109, "Pine oil", 10, 0.068)
    gunwale.ellipsoid((0, -5.475, 2.137), (0.151,) * 3, "Brass")
    gunwale.line(
        [(0, 4.44, -0.39), (0, 5.12, 0.11), (0, 5.26, 0.9), (0, 5.45, 1.877), (0, 5.64, 2.63)],
        [0.1, 0.15, 0.13, 0.124, 0.109],
        "Gunwale",
        10,
    )
    gunwale.line(
        [(0, -5.23, -0.128), (0, -3.8, -0.73), (0, 0, -0.946), (0, 3.8, -0.65), (0, 5, 0.112)], 0.103, "Tar", 10
    )
    for t in [-0.786, -0.52, 0.28, 0.62]:
        deck.box((0, t * 5.23, 1.115 + t * t * 0.234), (1.77 * width(t), 0.354, 0.11), "Teak")
        for s in [-1, 1]:
            deck.box((s * width(t) * 0.55, t * 5.23, 1.02), (0.12, 0.34, 0.452), "Chestnut")
    for i in range(9):
        t = -0.939 + i * 0.036
        deck.box((0, t * 5.23, 1.298), (1.76 * width(t), 0.181, 0.09), "Teak")
    for x, y, z in [(-0.56, -2.18, 0.918), (0.39, -2.07, 0.918), (0.362, 2.13, 0.95), (-0.43, 2.32, 0.96)]:
        deck.lathe(
            x,
            y,
            [(z, 0.269), (z + 0.08, 0.311), (z + 0.35, 0.341), (z + 0.636, 0.31), (z + 0.714, 0.284)],
            "Pine oil",
            12,
            False,
        )
        for dz, r in [(0.138, 0.327), (0.559, 0.328), (0.703, 0.296)]:
            deck.cyl((x, y, z + dz), r, 0.047, "Iron", 12, sm=False)
    attach(wood.commit(), root)
    attach(deck.commit(0.012), root)
    attach(gunwale.commit(), root)


def cord(m, p, q, thickness=0.022, dip=0.106, mat="Hawser"):
    m.line(
        [V(p).lerp(V(q), i / 15) - Z * (dip * 4.0 * (i / 15) * (1 - i / 15)) for i in range(16)],
        thickness,
        mat,
        7,
    )


def rig(root):
    m = Mesh("Mast  /  crosstree and stays", SHIP)
    staff = V((0, 0.451, 0))
    m.lathe(
        0,
        0.451,
        [
            (0.812, 0.197),
            (0.923, 0.248),
            (1.22, 0.224),
            (1.349, 0.171),
            (9.518, 0.095),
            (11.753, 0.062),
            (11.919, 0.042),
        ],
        "Saddle",
        16,
    )
    for z, r, h in [
        (1.19, 0.253, 0.126),
        (1.56, 0.183, 0.053),
        (7.99, 0.138, 0.171),
        (9.331, 0.131, 0.15),
        (10.58, 0.133, 0.225),
        (11.66, 0.094, 0.173),
    ]:
        m.cyl(staff + Z * z, r, h, "Brass", 14)
    m.ellipsoid(staff + Z * 11.836, (0.109, 0.109, 0.181), "Gilt")
    m.rod((0, 4.23, 1.987), (0, 6.584, 2.918), 0.121, "Pine oil", 10, 0.081)
    m.ellipsoid((0, 6.58, 2.919), (0.09,) * 3, "Brass")
    cord(m, (0, 6.567, 2.919), staff + Z * 10.67, 0.026, 0.127)
    cord(m, (0, 6.567, 2.919), (0, 5.269, 0.79), 0.034, 0.134)
    cord(m, (0, -4.966, 1.73), staff + Z * 10.697, 0.025, 0.147)
    for side in [-1, 1]:
        for t in [-0.29, -0.172]:
            a = section(t, 0.96, high(t) + 0.13, side)
            cord(m, a, staff + Z * (9.23 + t), 0.022, 0.113)
            m.ellipsoid(a + Z * 0.231 - E * side * 0.05, (0.079, 0.063, 0.127), "Hawser")
        # Lavishly oiled spare oars tied alongside.
        for h in (0, 0.128):
            m.rod(
                section(-0.574, 1.112, 1.244 + h, side), section(0.511, 1.131, 1.08 + h, side), 0.049, "Oak", 8
            )
    attach(m.commit(), root)
    pennant = Mesh("Swallowtail  /  pennant", SHIP)

    def fly(t, f):
        d = t * (2.58 - 0.718 * (1 - abs(f)) * t**2)
        return staff + V(
            (
                -d * 0.879,
                0.491 * d + 0.138 * sin(3.7 * d),
                11.271 + f * 0.272 * (1 - 0.274 * t) + 0.087 * sin(4 * d) - 0.151 * t,
            )
        )

    pennant.grid([[fly(j / 34, i / 6 - 1) for j in range(35)] for i in range(13)], "Red")
    attach(pennant.commit(), root)
    spar = Mesh("Yard  /  leech lines", SHIP)
    a = radians(SET.get("yard", -40))
    u, v = V((cos(a), sin(a), 0)), V((-sin(a), cos(a), 0))

    def yard(x):
        return staff + 0.25 * v + x * u + Z * (9.51 + 0.212 * x)

    spar.rod(yard(-4.274), yard(4.274), 0.099, "Oak", 12)
    spar.rod(yard(-4.117), yard(4.117), 0.079, "Pine oil", 12)
    for s in [-1, 1]:
        spar.ellipsoid(yard(4.247 * s), (0.126,) * 3, "Brass")
        cord(spar, yard(3.66 * s), staff + Z * 10.608, 0.021, 0.049)
        cord(spar, yard(4.124 * s), section(-0.672 * s, 0.916, high(-0.672 * s), s), 0.019, 0.503)

    def cloth(x, z, d=0):
        # x crosses the yard (-1..1), z goes up the sail (0..1). The swollen centre
        # stays ahead of the mast. Seams and device follow both principal curvatures.
        bend = sin(z * pi)
        scale = 3.699 * (1.0 - 0.123 * bend) + 0.326 * (1.0 - z)
        side = x * scale - 0.687 * bend - 0.192 * (1 - z)
        f = (
            0.27
            + (1.0 - x * x * 0.565) * 1.367 * bend
            + 0.038 * sin(21 * x + z * 0.83) * bend
            + 0.129 * (1.0 - z)
        )
        h = lerp(2.086 + 0.693 * (1.0 - x * x), 9.476 + x * 0.777, z)
        return staff + side * u + (f + d) * v + h * Z

    for s in [-1, 1]:
        a0 = cloth(s, 0)
        cord(spar, a0, section(-0.846 * s, 0.91, high(-0.846 * s), s), 0.036, 0.076)
        spar.ellipsoid(a0, (0.092, 0.091, 0.111), "Brass")
    sail = Mesh("Swelling canvas  /  star of return", SHIP)
    sail.grid([[cloth(j / 54 - 1, i / 64) for j in range(109)] for i in range(65)], "Canvas")
    for s in [-1, 1]:
        sail.line([cloth(s, i / 64) for i in range(65)], 0.041, "Luff", 7)
    for z in (0, 1):
        sail.line([cloth(j / 48 - 1, z) for j in range(97)], 0.04, "Luff", 7)
    for i in range(-4, 5):
        x = i * 0.207
        sail.line([cloth(x, j / 40) for j in range(41)], 0.012, "Flax", 6)
        spar.rod(cloth(x, 0.987), yard(3.688 * x) + Z * 0.081, 0.039, "Hawser", 7)
    for f in [-1, 1]:
        star(sail, lambda x, y: cloth(x, 0.475 + y, f * 0.029), 0.564, 0.308, "Pennon", "Scarlet", -0.125)
    attach(spar.commit(), root)
    attach(sail.commit(), root)


def build():
    root = anchor("Northbound", SHIP, HULL, radians(SET.get("course", 15.5)))
    for k, a, b in [
        ("Tar", "251c24", "463036"),
        ("Midnight", "202e38", "334854"),
        ("Chestnut", "482526", "69362a"),
        ("Saddle", "6f3925", "95462d"),
        ("Pine oil", "99532e", "c0793d"),
        ("Teak", "af723e", "dc9a54"),
        ("Gunwale", "b16736", "efac54"),
        ("Hawser", "634533", "927755"),
        ("Luff", "cf914b", "e6a257"),
        ("Flax", "d09351", "eab576"),
    ]:
        pigment(k, a, b, 1.37, rough=0.547, bump=0.012, grain=6.87)
    pigment(
        "Canvas", "ffdc95", "fff4ce", 1.08, 0.681, silk=0.057, glow=0.349, trans=0.368, bump=0.018, grain=2.6
    )
    pigment("Pennon", "a62219", "cc4525", 0.924, glow=0.145, trans=0.196)
    pigment("Scarlet", "851b1f", "b83123", 1.06, glow=0.089, trans=0.137)
    hull(root)
    rig(root)
    sailor(root)


def sailor(root):
    m = Mesh("Pilot  /  the far watch", SHIP)
    c = V((0.427, -3.925, 1.345))
    m.lathe(
        c.x,
        c.y,
        [
            (c.z + z, r)
            for z, r in [(0.72, 0.218), (0.96, 0.178), (1.219, 0.198), (1.323, 0.21), (1.382, 0.117)]
        ],
        "Green door",
        13,
    )
    m.cyl(c + Z * 0.915, 0.198, 0.087, "Chestnut", 14)
    m.ellipsoid(c + Z * 1.492, (0.12, 0.119, 0.171), "Wood light")
    m.ellipsoid(c + Z * 1.584 - N * 0.048, (0.135, 0.134, 0.12), "Timber")
    m.cyl(c + Z * 1.393, 0.139, 0.101, "Red", 15)
    m.lathe(
        c.x,
        c.y,
        [
            (c.z + z, r)
            for z, r in [(1.562, 0.27), (1.588, 0.282), (1.617, 0.142), (1.737, 0.122), (1.75, 0.081)]
        ],
        "Canvas",
        18,
    )
    m.cyl(c + Z * 1.626, 0.148, 0.045, "Red clay", 14)
    for s in (-1, 1):
        e = c + E * 0.109 * s
        foot = e + E * 0.046 * s + N * 0.084 * s + Z * 0.051
        m.ellipsoid(foot + N * 0.049, (0.075, 0.152, 0.068), "Tar")
        m.line([foot, foot + Z * 0.368 + N * 0.067, e + Z * 0.794], [0.055, 0.106, 0.129], "Ink", 8)
        elbow = e + E * 0.177 * s + Z * 0.948 + N * 0.053
        wrist = e + E * 0.097 * s + Z * 0.88 + N * 0.29 if s > 0 else V((0, -3.993, 1.919))
        m.line(
            [e + E * 0.057 * s + Z * 1.289, elbow, elbow.lerp(wrist, 0.24)],
            [0.095, 0.082, 0.091],
            "Sunbleach",
            10,
        )
        m.rod(elbow, wrist, 0.063, "Wood light", 10, 0.049)
        m.ellipsoid(wrist, (0.057, 0.059, 0.093), "Wood light")
    attach(m.commit(), root)
