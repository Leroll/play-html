"""Interlocked, water-cut ledges and a chain of distant headlands, closed on every bearing."""

from math import pi, tau, sin, cos, copysign
from random import Random
from atelier import M, Mesh, shader, connect, lerp, SET, smooth
from harbor import LAND, POINT, SURF, TREES, pigment, rgb, WEST, frame


def limestone():
    for i, (shade, mid, cap) in enumerate(
        [
            ("765469", "b48063", "e8b182"),
            ("644c61", "bb7e60", "e6ab77"),
            ("714e58", "be8060", "efb478"),
            ("7e5762", "c9906b", "f4bc83"),
            ("785563", "a9725e", "d29974"),
            ("815954", "b37f64", "ebb884"),
        ]
    ):
        g, ps = shader("Tufa " + str(i), rgb(mid), 0.85)
        p = g.geom()
        x, y, z = g.node("ShaderNodeSeparateXYZ", {0: p}).outputs
        fig = g.noise(g.vm("MULTIPLY", p, (1.9, 1, 0.355)), 0.66, 3, 0.48, 0.42)
        strata = g.noise(g.vm("MULTIPLY", p, (0.46, 0.58, 3.24)), 0.49, 2, 0.43, 0.15)
        mottled = g.add(g.mul(fig, 0.733), g.mul(strata, 0.27))
        h = g.add(z, g.mul(mottled, 5.2))
        b = g.ramp01(h, 1.91, 9.4)
        color = g.mix(rgb(shade), rgb(mid), b)
        v = g.ramp01(g.add(g.mul(h, 0.033), mottled), 0.492, 1.43)
        color = g.mix(color, rgb(cap), v)
        dark = g.ramp01(g.add(z, g.mul(fig, 0.79)), 1.26, 0.25)
        color = g.mix(color, rgb("2e4851"), g.mul(dark, 0.768))
        connect(g.nt, ps.inputs["Base Color"], color)
        connect(g.nt, ps.inputs["Roughness"], g.mix(0.84, 0.282, dark))
        # Broad cut planes survive under softer edge normals. A few vertical clefts
        # follow the sediment and break the otherwise uninterrupted faces.
        space = g.vm("MULTIPLY", p, (1.12, 1.08, 0.299))
        scatter = g.vm("ADD", space, g.vm("SCALE", (0.984, 1.91, 0.659), fig))
        dist = g.node(
            "ShaderNodeTexVoronoi",
            {"Vector": scatter, "Scale": 0.532, "Randomness": 0.93},
            feature="DISTANCE_TO_EDGE",
        ).outputs["Distance"]
        cracks = g.mul(g.ramp01(dist, 0.043, 0.003), g.ramp01(strata, 0.364, 0.578))
        white = g.mul(g.ramp01(fig, 0.537, 0.714), g.ramp01(strata, 0.398, 0.587))
        color = g.mix(color, rgb("674c49"), g.mul(cracks, 0.22))
        color = g.mix(color, rgb("ffddb9"), g.mul(white, 0.368))
        connect(g.nt, ps.inputs["Base Color"], color)
        normal = g.node("ShaderNodeNewGeometry").outputs
        smooth = g.mix(normal["True Normal"], normal["Normal"], SET.get("softness", 0.52))
        n = g.noise(space, 1.228, 3, 0.512, 0.137)
        bump = g.bump(g.add(n, g.mul(cracks, -0.678)), 0.312, 0.321, smooth)
        connect(g.nt, ps.inputs["Normal"], bump)
        g.finish(ps.outputs[0])
    for name, a, b in [
        ("Herb", "797635", "bab15b"),
        ("Sedge", "a18d46", "c4ad5b"),
        ("Heather bank", "545d2f", "798338"),
    ]:
        pigment(name, a, b, 0.65, rough=0.944)


def stone(m, rng, x, y, b, h, rx, ry, mat=None, lean=None, angle=0, crown=False, n=9, roundness=1):
    if mat is None:
        mat = "Tufa " + str(rng.randint(0, 5))
    u, v = cos(angle), sin(angle)
    if lean is None:
        lean = (rx * rng.uniform(-0.44, 0.44), ry * rng.uniform(-0.368, 0.361))
    sx, sy = lean

    def local(dx, dy):
        return u * dx - v * dy, v * dx + u * dy

    start = rng.random() * tau
    exponent = rng.uniform(0.635, 0.951)
    chop = [rng.uniform(0.82, 1.18) for _ in range(n)]
    corners = [start + (j + rng.uniform(-0.185, 0.185)) * tau / n for j in range(n)]

    def soften(a):
        return copysign(abs(a) ** exponent, a)

    ring = [local(soften(cos(a)) * r * rx, soften(sin(a)) * r * ry) for a, r in zip(corners, chop)]
    wx, wy = rng.uniform(-0.222, 0.223), rng.uniform(-0.204, 0.205)
    # Closer ledges are worn almost flat. Keep the order of the random draws
    # stable across detail levels and separate from the island generators.
    wear = 0.388 if m.col == POINT else 0.79 if mat.startswith("Horizon") else 1.0
    edge = rng.uniform(0.61, 0.84)
    grid = []
    skew = rng.uniform(-0.16, 0.131)
    for t, size, jitter in [
        (0, 0.889, 0.033),
        (0.22, 1, 0.062),
        (edge, 0.898, 0.071),
        (0.925, 0.704, 0.052),
        (1, 0.436, 0.029),
    ]:
        row = []
        for a, (dx, dy) in zip(corners, ring):
            scale = size + rng.uniform(-0.106, 0.106)
            ox = x + dx * scale + sx * t + skew * t * (1.0 - t) * rx
            oy = y + dy * scale + sy * t
            lift = (wx * cos(a) + wy * sin(a)) * size * (0.1 + 0.9 * t)
            z = b + h * (t + wear * (rng.uniform(-jitter, jitter) + lift))
            row.append((ox, oy, z))
        grid.append(row)
    m.grid(grid, mat, mat.startswith("Tufa") or mat.startswith("Horizon"), True, cap=True)
    if crown:
        grass = rng.choice(["Herb", "Sedge", "Heather bank"])
        roof = []
        for j, t in enumerate((0.80, 0.955, 1.026, 1.04)):
            row = []
            for i, (dx, dy) in enumerate(ring):
                q = grid[min(4, j + 2)][i]
                r = (0.664, 0.746, 0.503, 0.16)[j]
                z = q[2] + (0.043, 0.109, 0.087, 0.146)[j]
                if j == 3:
                    z = b + h + 0.147
                row.append((x + sx * t + dx * r, y + sy * t + dy * r, z))
            roof.append(row)
        m.grid(roof, grass, True, True, cap=True)
    if b < 0.3 and b + h > 0:
        t = -b / h
        SURF.append((x + sx * t, y + sy * t, rx * 0.966 + 0.172, ry * 0.966 + 0.19))
    return (x + sx, y + sy, b + h)


def mesa(m, rng, x, y, h, rx, ry, grass=True, posts=28, level=-2.55, phase=0, trees=1.0):
    # A continuous core sits below the village. Split columns overlap the apron.
    base = []
    for z, r in [(level - 1, 1.07), (lerp(level, h, 0.42), 0.97), (h - 0.68, 0.874), (h, 0.792)]:
        base.append([(x + rx * r * cos(i * tau / 42), y + ry * r * sin(i * tau / 42), z) for i in range(42)])
    m.grid(base, lambda i, j: "Herb" if j == 3 and grass else "Tufa 2", False, True, cap=True)
    for i in range(posts):
        f = (i + rng.uniform(-0.238, 0.238)) * tau / posts + phase
        u, v = cos(f), sin(f)
        breadth = rng.uniform(1.13, 1.63) * pi * max(rx, ry) / posts
        radial = rng.uniform(0.84, 1.25) * min(rx, ry) * 0.262
        ztop = h + rng.uniform(-1.21, 0.42)
        zbase = level - rng.uniform(1.5, 5.4)
        a0 = 0.91 + 0.061 * sin(5 * f) - 0.05 * sin(9 * f)
        crown = grass and rng.random() > 0.31
        top = stone(
            m,
            rng,
            x + u * a0 * rx,
            y + v * a0 * ry,
            zbase,
            ztop - zbase,
            radial,
            breadth,
            angle=f,
            lean=(-u * radial * 0.706, -v * radial * 0.731),
            crown=crown,
        )
        if crown and rng.random() < 0.45 * trees:
            TREES.append((*top, rng.uniform(0.78, 2.2), "brush"))
        if rng.random() < 0.87:
            lower = level + (h - level) * rng.uniform(0.24, 0.76)
            st = stone(
                m,
                rng,
                x + (a0 * rx + radial * 0.704) * u,
                y + (a0 * ry + radial * 0.734) * v,
                zbase,
                lower - zbase,
                radial * rng.uniform(0.35, 0.79),
                breadth * 0.76,
                lean=(-u * radial * 0.38, -v * radial * 0.54),
                angle=f + rng.uniform(-0.28, 0.28),
                crown=grass and lower > level + 3.75 and rng.uniform(0, 1) > 0.53,
            )
            if lower > 3 and rng.random() < 0.28 * trees:
                TREES.append((*st, rng.uniform(0.657, 1.76), "brush"))
        if level < 0:
            for _ in range(rng.randint(2, 5)):
                q = rng.uniform(-breadth * 0.86, breadth * 0.86)
                r = rng.uniform(0.28, 1.13) * min(radial, breadth * 0.9)
                a1 = rng.uniform(1.0, 1.61) * radial
                px = x + u * (a0 * rx + a1) + q * v
                py = y + v * (a0 * ry + a1) - q * u
                stone(
                    m,
                    rng,
                    px,
                    py,
                    -r,
                    r * rng.uniform(1.371, 2.914),
                    r,
                    r * rng.uniform(0.65, 1.28),
                    angle=f,
                    n=7,
                )


def headlands():
    # Deep ink is kept to the nearest islands. Distant caps catch the warm upper sky.
    for layer, (distance, base, upper) in enumerate(
        [(1970, "ba9ca0", "e5b9a8"), (1170, "9c89a8", "d0abb0"), (695, "7b73a2", "a99bb0")]
    ):
        rng = Random(354 + layer)
        key = "Horizon  /  " + str(layer + 1)
        g, ps = shader(key, rgb(upper), 1.0)
        p = g.geom()
        z = g.node("ShaderNodeSeparateXYZ", {0: p}).outputs[2]
        height = g.ramp01(z, -0.009 * distance, 0.119 * distance)
        col = g.mix(rgb(upper), rgb(base), height)
        connect(g.nt, ps.inputs["Base Color"], g.vm("SCALE", col, 0.19))
        connect(g.nt, ps.inputs["Emission Color"], col)
        ps.inputs["Emission Strength"].default_value = 0.672
        M[key].cycles.emission_sampling = "NONE"
        g.finish(ps.outputs[0])
        m = Mesh("Far capes  /  " + str(layer + 1), LAND)
        for i in range(47):
            a = (i + rng.random() * 0.79) * tau / 47
            arc = min(abs(a - 0.0337), abs(a - 0.0337 - tau))
            if arc < 0.191 or layer > 0 and arc < 0.13 * layer:
                continue
            radius = distance * rng.uniform(0.91, 1.19)
            width = distance * rng.uniform(0.061, 0.198)
            h = distance * rng.uniform(0.038, 0.165) * (0.114 + 0.886 * smooth(0.104, 0.597, arc))
            x, y = radius * sin(a), radius * cos(a)
            for j in range(5):
                dx = (j / 4.0 - 0.5) * width * 1.92
                amp = h * (1.0 - 0.76 * abs(dx) / width) * rng.uniform(0.578, 1.217)
                stone(
                    m,
                    rng,
                    x + dx * cos(a),
                    y - dx * sin(a),
                    -amp * 0.97,
                    amp * 1.97,
                    width * 0.569,
                    width * 0.658,
                    key,
                    angle=-a,
                    n=11,
                )
        ob = m.commit()
        ob.visible_shadow = False


def build():
    limestone()
    rng = Random(1097)
    i0, j0 = len(SURF), len(TREES)
    m = Mesh("White cape  /  west terraces", LAND, frame(WEST))
    for a in [
        (-58, 206, 12.5, 47, 40, True, 46),
        (-82, 173, 10.2, 26, 20, True, 24),
        (-111, 196, 7.7, 42, 32, True, 26),
        (-46.2, 207, 21.74, 31.1, 29, True, 30, 6),
        (-37.7, 213, 28.2, 19.5, 18.7, True, 27, 13.1),
        (-30, 182.7, 17.73, 17, 15, True, 26),
        (-23.6, 161.5, 11.7, 13.21, 13.6, True, 19),
        (-13.93, 152, 4.72, 8.7, 8.21, False, 17),
    ]:
        mesa(m, rng, *a)
    mesa(m, rng, -52.0, 166.4, 15.34, 20, 15.21, True, 20)
    m.commit(0.159)
    for i in range(i0, len(SURF)):
        x, y, r, t = SURF[i]
        SURF[i] = (x + WEST.x, y + WEST.y, r, t)
    for j in range(j0, len(TREES)):
        x, y, z, t, k = TREES[j]
        TREES[j] = (x + WEST.x, y + WEST.y, z, t, k)
    m = Mesh("Ancient quarry  /  windward", LAND)
    for a in [
        (73.7, 185.2, 15.3, 30.2, 26.7, True, 36),
        (52.6, 174.6, 11.69, 13.75, 14.45, True, 21),
        (75.5, 163, 11.21, 23.71, 16.97, True, 28),
        (60.77, 157.8, 6.93, 16.35, 12.36, True, 21),
        (96.5, 178, 11.75, 22, 24.56, True, 25),
        (103.0, 212.0, 15.48, 31.41, 28.14, True, 29),
    ]:
        mesa(m, rng, *a)
    # Keep the limestone core below the paved terrace.
    m.v = [(x, y, min(15.897, z)) if 38.2 < x < 67.1 and 152.1 < y < 187.3 else (x, y, z) for x, y, z in m.v]
    m.commit(0.163)
    m = Mesh("Beyond the harbor", LAND)
    for a in [
        (-127, 303, 21.0, 58, 67),
        (-152, 56, 23, 45, 41),
        (311, 260, 39, 53, 56),
        (214, 52, 21.9, 44, 61),
        (-6, -68, 15.6, 31, 31),
        (66, -129, 31, 52, 45),
        (-60, -95, 32, 47, 37),
        (-110, -181, 34, 52, 50),
        (287, -208, 18, 35, 54),
    ]:
        mesa(m, rng, *a, posts=20, trees=0.48)
    m.commit()
    sculpt_bank()
    headlands()
    pass_islands()


def sculpt_bank():
    # The exposed coast dips towards the channel. Several successive bevelled ledges
    # give a shallow profile at sea level while keeping the escarpment under the town.
    rng = Random(7331)
    m = Mesh("Coral limestone  /  broken shoulders", LAND)
    for x, y, h, r, f in [
        (-64.0, 142.94, 9.4, 6.73, -0.16),
        (-53.38, 141.8, 7.83, 6.078, 0.34),
        (-48.0, 142.9, 6.653, 5.66, 0.44),
        (-41.0, 139.3, 7.188, 6.68, 0.78),
        (-34.5, 137.1, 4.67, 5.499, 0.84),
        (-28.2, 140.8, 2.887, 4.745, 0.67),
        (-22.32, 143.2, 1.46, 2.7, 0.073),
        (-18.78, 144.52, 1.043, 1.816, 0.14),
        (-20.3, 167.471, 3.537, 4.56, 0.32),
        (-21.67, 175.13, 6.544, 4.17, 0.44),
        (50.128, 150.41, 6.316, 6.183, -0.86),
        (57.214, 147.377, 5.827, 5.18, -0.393),
        (63.694, 146.47, 5.004, 5.989, -0.497),
        (69.088, 145.27, 5.627, 5.0, -0.651),
        (77.2, 143.6, 4.815, 5.0, -0.437),
        (84.0, 144.55, 3.842, 4.437, -0.651),
    ]:
        dx = (1 if x < 0 else -1) * 0.43
        top = stone(
            m, rng, x, y, -1.7, h + 1.55, r, r * 0.87, lean=(-dx * r, r * 0.68), angle=f, n=12, crown=h > 4.527
        )
        if h > 2.97:
            TREES.append((*top, h * 0.165, "brush"))
        for j in range(9):
            w = rng.uniform(-1, 1)
            v = rng.uniform(0.39, 1.15)
            a = r * rng.uniform(0.177, 0.571)
            z = h * (1.01 - v * 0.64) * rng.uniform(0.653, 1.188)
            u = x + r * w + a * dx
            b = y - v * r * 0.837 + 0.2 * a
            stone(
                m,
                rng,
                u,
                b,
                -0.84,
                z + 0.87,
                a,
                a * rng.uniform(0.64, 1.276),
                angle=f,
                lean=(-dx * a * 0.964, a * 0.64),
                n=9,
            )
    m.commit(0.086)


def pass_islands():
    # Smaller, lower rocky spurs under the sun keep the light off the distant ridge.
    from land import fbm
    import numpy as np

    x0 = np.linspace(-0.417, 0.432, 481)
    for layer, (d, s, key) in enumerate(
        [(1990, 0.022, "Horizon  /  1"), (1279, 0.0225, "Horizon  /  2"), (735, 0.0157, "Horizon  /  3")]
    ):
        m = Mesh("Through the gates  /  lower country", LAND)
        x = x0 * d
        fx = x0 * 15
        top = fbm(fx, layer + 0.396, 6, seed=83 + layer) * 0.45 + 0.748
        top = top * s * d * (0.74 + 0.26 * np.clip(abs(fx - 0.51) * 0.261, 0.0, 1.0))
        # The middle channel opens to the horizon. The headlands terminate at
        # different distances to either side, without a rim across the water.
        sep = np.clip(
            (np.abs(x0 - [0.022, 0.041, 0.018][layer]) - [0.029, 0.060, 0.101][layer])
            / (0.082 + 0.012 * layer),
            0,
            1,
        )
        top *= sep * sep * (3.0 - 2.0 * sep) * (0.77 + 0.35 * np.cos(fx * 2.71 + 1.288 * layer))
        top *= np.clip((0.419 - np.abs(x0)) * 16.0, 0.0, 1.0)
        rows = []
        for i in range(10):
            t = i / 9
            v = 1.0 - abs(t * 2.0 - 0.98) ** 1.15
            j = fbm(fx, 2.98 * t, 4, seed=layer + 76)
            row = list(
                zip(
                    x,
                    d * (0.914 + t * 0.171 + j * 0.026 + 0.018 * np.sin(3.14 * fx)),
                    top * v * 1.196 + v * 0.299 * j * top - 1.24,
                )
            )
            rows.append(row)
        m.grid(rows, key, True)
        ob = m.commit()
        ob.visible_shadow = False
