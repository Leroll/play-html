"""Stratified headlands and a perspective-sampled, displaced wave field."""

from math import cos, pi, pow, sin, tau
from random import Random
import numpy as np
from mathutils import Vector as V
from mathutils import Euler
from atelier import M, Mesh, SET, array_grid, connect, lerp, shader, surface


def noise(x, y, seed=0):
    # Smooth value noise on a hashed integer lattice.
    i, j = np.floor(x), np.floor(y)
    a = x - i
    b = y - j
    a = a * a * (3 - 2 * a)
    b = b * b * (3 - 2 * b)

    def h(u, v):
        n = np.sin(127.1 * u + 311.7 * v + seed * 53.14) * 43758.5453123
        return (n - np.floor(n)) * 2 - 1

    return lerp(lerp(h(i, j), h(i + 1, j), a), lerp(h(i, j + 1), h(i + 1, j + 1), a), b)


def fbm(x, y, levels=6, seed=0, rough=0.55):
    v = 0
    for i in range(levels):
        v = v + noise(x, y, i + seed) * rough**i
        x, y = 1.57 * x + 1.32 * y, -1.32 * x + 1.57 * y
    return v


def waves(x, y, detail=5):
    r = Random(42)
    a = 0.0
    for i in range(detail):
        wavelength = 17 * pow(0.426, i)
        for k in range(5):
            theta = r.gauss(1.04, 0.48 + 0.1 * i)
            freq = tau / (wavelength * r.uniform(0.75, 1.38))
            a += np.sin(freq * (x * cos(theta) + y * sin(theta)) + r.uniform(0, tau)) * (0.078 * 0.502**i)
    return a * SET.get("waves", 1.51)


def surf_mask(x, y, z):
    u = x[0] / y[0]
    depth = y[:, 0]
    coast = np.zeros_like(x)
    for cx, cy, rx, ry in shore:
        y0, y1 = np.searchsorted(depth, [cy - ry * 2.4 - 2.0, cy + ry * 2.4 + 2.0])
        if y0 >= y1:
            continue
        left, right = np.searchsorted(u, [cx / cy - (rx * 2.8 + 3.0) / cy, cx / cy + (rx * 2.8 + 3.0) / cy])
        chunk = np.s_[y0:y1, left:right]
        dist = np.hypot((x[chunk] - cx) / rx, (y[chunk] - cy) / ry)
        t = np.clip(1.45 - dist * 0.74, 0.0, 1.0)
        coast[chunk] = np.maximum(coast[chunk], t)
    angle = SET.get("heel", -0.768)
    X = x - SET.get("sx", 55.7)
    Y = y - SET.get("sy", 166)
    U = X * cos(angle) + Y * sin(angle)
    W = np.abs(Y * cos(angle) - X * sin(angle))
    b = np.clip((U + 14.48) / 30.7, 0.0, 1.0)
    flank = 4.51 * np.sin(b * pi * 0.809) ** 0.512
    distance = W - flank
    bow = (
        np.exp(-np.maximum(0, distance) * 0.89)
        * np.clip((14.98 + U) * 1.5, 0, 1)
        * np.clip((27.0 - U) / 10.0, 0, 1)
    )
    wedge = np.maximum(U + 13.0, 0.0)
    kelvin = W - 2.1 - wedge * 0.284
    line = np.exp(-np.abs(kelvin) / 1.26) * np.clip((54 - U) / 49, 0, 1) * np.clip((15 + U) / 3.0, 0, 1)
    wave = (
        np.cos(kelvin * 2.88 + np.sin(U))
        * np.exp(-abs(kelvin) / 3.4)
        * 0.205
        * np.clip((47 - U) / 43, 0, 1)
        * np.clip((15 + U) / 3.0, 0, 1)
    )
    aft = np.maximum(0.0, U - 15.0)
    churn = (
        np.exp(-aft * 0.061)
        * np.clip((15.5 * (1.0 - np.exp(-aft * 0.08)) + 3.45 - W) * 0.27, 0, 1)
        * np.clip(U - 14.0, 0, 1)
    )
    foam = np.clip(0.84 * bow + 0.42 * line + 0.645 * churn, 0, 1)
    z += 0.28 * bow + wave + 0.165 * line
    return np.maximum(coast, foam)


def sea():
    g, ps = shader("Tide", (0.008, 0.055, 0.078), SET.get("rough", 0.113), 0.16, IOR=1.339)
    co = g.geom()
    stretched = g.vm("MULTIPLY", co, (0.65, 1.35, 1))
    ripple = g.noise(stretched, 3.3, 3, 0.48, 0.11)
    n = g.bump(ripple, 0.31, 0.045)
    small = g.noise(stretched, 20, 2, 0.46)
    connect(g.nt, ps.inputs["Normal"], g.bump(small, 0.23, 0.007, n))
    color = g.mix((0.002, 0.012, 0.028), (0.011, 0.067, 0.079), g.ramp01(g.noise(co, 0.088, 4), 0.29, 0.72))
    connect(g.nt, ps.inputs["Base Color"], color)
    # Near breaking water, a lacy edge replaces the glossy surface with scattered light.
    mask = g.node("ShaderNodeAttribute", attribute_name="Surf").outputs["Fac"]
    noise0 = g.noise(co, 0.61, 5, 0.67, 0.36)
    noise1 = g.noise(co, 5.1, 6, 0.68, 0.33)
    flecks = g.node(
        "ShaderNodeTexVoronoi",
        {"Vector": g.vm("ADD", co, g.vm("SCALE", (1.74, 0.83, 0.29), noise0)), "Scale": 2.4},
        feature="DISTANCE_TO_EDGE",
    ).outputs[0]
    lace = g.add(g.mul(g.ramp01(flecks, 0.148, 0.014), 0.35), g.mul(g.ramp01(noise1, 0.34, 0.642), 0.65))
    streaks = g.add(g.mul(g.ramp01(noise0, 0.368, 0.653), 0.49), g.mul(lace, 0.51))
    foam = g.mul(g.ramp01(mask, 0.168, 0.61), g.ramp01(g.add(g.mul(mask, 0.676), streaks), 0.724, 1.13))
    seafoam = g.node(
        "ShaderNodeBsdfPrincipled",
        {
            "Base Color": (0.45, 0.56, 0.66),
            "Roughness": 0.47,
            "Emission Color": (0.16, 0.183, 0.225),
            "Emission Strength": 0.51,
            "Normal": g.bump(noise1, 0.67, 0.133),
        },
    )
    connect(
        g.nt,
        ps.inputs["Emission Color"],
        g.mix((0.004, 0.014, 0.028), (0.018, 0.073, 0.089), g.mul(mask, 0.89)),
    )
    ps.inputs["Emission Strength"].default_value = 0.81
    M["Tide"].cycles.emission_sampling = "NONE"
    surface0 = g.node("ShaderNodeMixShader", {0: foam, 1: ps.outputs[0], 2: seafoam.outputs[0]}).outputs[0]
    geo = g.node("ShaderNodeNewGeometry")
    view = g.node("ShaderNodeSeparateXYZ", {0: geo.outputs["Incoming"]})
    mu = g.math("ABSOLUTE", view.outputs[2])
    grazing = g.math("POWER", g.ramp01(mu, 0.059, 0.005), 1.08)
    breakup = g.ramp01(g.noise(g.vm("MULTIPLY", co, (0.078, 0.46, 0.1)), 0.21, 3), 0.34, 0.67)
    extinction = g.mul(grazing, g.add(0.978, g.mul(0.022, breakup)))
    dist = g.math("ABSOLUTE", g.add(0.149, view.outputs[0]))
    edge = g.mix((0.245, 0.138, 0.143), (2.52, 0.982, 0.23), g.math("POWER", g.ramp01(dist, 0.317, 0.0), 3.41))
    remote = g.node("ShaderNodeEmission", {"Color": edge, "Strength": 0.95})
    g.finish(g.node("ShaderNodeMixShader", {0: extinction, 1: surface0, 2: remote.outputs[0]}).outputs[0])
    fine = SET["detail"]
    count = (440, 940, 1760)[fine]
    # Expand the grid into the distance, with extra vertices across the shipping lane.
    y = np.r_[
        np.geomspace(42, 460, count), np.geomspace(461, 1800, count // 5), np.geomspace(1810, 9700, 65)
    ].astype("f")
    x, y = np.meshgrid(np.linspace(-0.7, 0.7, int(count * 1.48), dtype="f"), y)
    x = x * y
    z = waves(x, y, 5)
    mask = surf_mask(x, y, z)
    ob = array_grid("The sound  ·  five wave bands", "02   /   Ocean", x, y, z, "Tide")
    attr = ob.data.attributes.new(name="Surf", type="FLOAT", domain="POINT")
    attr.data.foreach_set("value", mask.astype("f").ravel())


def ranges():
    col = "03   /   The outer islands"
    # Ridged multifractals on staggered islands. Each has a lee flank, a sunset
    # facing slope, and more aerial perspective at sea level than at the summit.
    for i, (distance, peak, center, spread, base, glow) in enumerate(
        [
            (5520, 0.091, 0.118, 0.349, (0.171, 0.123, 0.202), (0.91, 0.34, 0.12)),
            (3250, 0.096, 0.155, 0.406, (0.097, 0.096, 0.147), (0.64, 0.247, 0.123)),
            (1800, 0.076, 0.073, 0.402, (0.036, 0.054, 0.102), (0.38, 0.152, 0.088)),
            (850, 0.058, 0.153, 0.428, (0.021, 0.033, 0.061), (0.21, 0.097, 0.041)),
        ]
    ):
        mat = "Salt mist " + str(i + 1)
        g, ps = shader(mat, (0.013, 0.017, 0.033), 0.94)
        co = g.geom()
        vec = g.node("ShaderNodeSeparateXYZ", {0: co})
        h = g.ramp01(vec.outputs[2], peak * distance, 0)
        x = g.vm(
            "DISTANCE",
            g.node("ShaderNodeVectorMath", {0: co}, operation="NORMALIZE").outputs[0],
            (0.148, 0.989, 0),
        )
        warmth = g.math("POWER", g.ramp01(x, 0.63, 0.0), 2.3)
        tone = g.mix(base, glow, warmth, "ADD")
        normal = g.node("ShaderNodeNewGeometry").outputs["Normal"]
        solar = g.vm("DOT_PRODUCT", normal, (0.602, 0.78, 0.17))
        noise0 = g.noise(co, 17 / distance, 6)
        tilt = g.add(solar, g.mul(noise0, 0.55))
        slope = g.ramp01(tilt, 0.22, 1.36)
        tone = g.mix(tone, (0.154, 0.079, 0.044), g.mul(slope, 1.13 - 0.22 * i), "ADD")
        tone = g.mix(tone, (0.19, 0.132, 0.128), g.mul(g.math("POWER", h, 3.0), 0.76 - i * 0.117), "ADD")
        connect(g.nt, ps.inputs["Emission Color"], tone)
        ps.inputs["Emission Strength"].default_value = 0.89
        M[mat].cycles.emission_sampling = "NONE"
        g.finish(ps.outputs[0])
        xx, yy = np.meshgrid(
            np.linspace(-0.72, 0.72, (535, 1090, 1890)[SET["detail"]]),
            np.linspace(-0.165, 0.179, (84, 123, 193)[SET["detail"]]),
        )
        x = xx / (1 + yy)
        gap = (0.051, 0.085, 0.11, 0.163)[i]
        fac = np.clip((np.abs(x - center) - gap) / spread, 0.0, 1.0)
        dx = xx + 0.032 * fbm(xx * 6.0, yy * 8.0, 5, i * 6 + 129)
        dy = yy + 0.027 * fbm(xx * 5.0, yy * 5.0, 5, 23 + i * 66)
        height = 0.0
        for j in range(7):
            scale = 8.25 * 1.99**j
            h = abs(noise(dx * scale, dy * scale * 0.83, 9 * i + j + 1))
            height += 0.48**j * (0.69 - h) ** 3
        crest = fbm(dx * 8.0, dy * 8.0, 7, 28 + i * 14, 0.446)
        top = 0.741 + height * 0.89 + 0.313 * crest + 0.114 * fbm(xx * 29, yy * 31, 6, 79 - i)
        z = peak * (top * fac - 0.41 * (yy / 0.091) ** 2 - 0.065)
        z -= np.maximum(0.0, (gap - 0.003 - abs(x - 0.152)) * 0.41)
        z *= np.where(xx < 0, 0.855, 1.0)
        array_grid("Far shore %02d" % (i + 1), col, xx * distance, distance * (1.0 + yy), z * distance, mat)


def layout():
    surface("Pale limestone", (0.5, 0.39, 0.275))
    surface("Basalt", (0.087, 0.082, 0.083))
    surface("Verdigris", (0.038, 0.063, 0.077))
    surface("Crimson", (0.42, 0.014, 0.008))
    surface("Sail", (0.81, 0.6, 0.31), translucence=0.56)
    a = Mesh("Massing", "04   /   Scale studies")
    a.ellipsoid((-100, 350, -2), (75, 77, 47), "Basalt", 32, 14)
    for x, y, z, r in [
        (-116, 345, 70, 10),
        (-96, 365, 91, 12),
        (-69, 335, 65, 10),
        (-132, 325, 63, 7),
        (-99, 318, 64, 9),
        (-50, 317, 36, 7),
        (20, 330, 28, 6),
    ]:
        a.cyl((x, y, z / 2), r, z, "Pale limestone")
        a.cyl((x, y, z + r), r * 1.22, 2 * r, "Verdigris", 16, 0.1)
    a.box((-15, 332, 14), (76, 9, 5), "Pale limestone")
    a.ellipsoid((57, 169, 3), (17, 6, 5), "Basalt")
    for x, h in [(48, 28), (60, 35), (69, 24)]:
        a.cyl((x, 169, h / 2), 0.35, h, "Basalt")
        a.box((x, 169, h * 0.64), (10, 0.3, h * 0.57), "Sail")
    a.ellipsoid((-6, 12, 5), (5, 6, 13.25), "Basalt", 20, 12)
    a.cyl((-3.35, 12, 18.7), 0.24, 1.6, "Verdigris")
    a.ellipsoid((-3.35, 12, 19.62), (0.16, 0.16, 0.2), "Verdigris")
    a.poly([(-3.35, 11.7, 19.43), (-3.8, 11.7, 19.33), (-5, 11.5, 18.54), (-3.51, 11.7, 18.17)], "Crimson")
    a.commit()


# Footprints get reused to build a foam mask in the sea surface's point domain.
shore = []


def geology():
    for key, color in [
        ("Schist", (0.042, 0.054, 0.076)),
        ("Greywacke", (0.076, 0.082, 0.09)),
        ("Pumice", (0.17, 0.165, 0.16)),
        ("Ledge", (0.067, 0.057, 0.052)),
    ]:
        g, ps = shader(key, color, 0.83)
        p = g.geom()
        c = g.vm("MULTIPLY", p, (0.43, 0.53, 1.18))
        scale = 4.35 if key == "Ledge" else 0.61
        n = g.noise(c, scale, 7, 0.65, 0.22)
        fine = g.noise(c, scale * 11.0, 6, 0.62, 0.1)
        pat = g.add(g.mul(n, 0.73), g.mul(fine, 0.27))
        crags = g.ramp(
            pat,
            [
                (0.21, (0.013, 0.012, 0.015)),
                (0.45, color),
                (0.595, tuple(i * 2.2 for i in color)),
                (0.64, (0.29, 0.246, 0.205)),
                (0.74, (0.12, 0.104, 0.093)),
            ],
        )
        geom = g.node("ShaderNodeNewGeometry")
        normal = g.node("ShaderNodeSeparateXYZ", {0: geom.outputs["Normal"]}).outputs[2]
        slope = g.ramp01(g.add(normal, g.mul(n, 0.65)), 0.94, 1.34)
        moss = g.mix((0.019, 0.027, 0.011), (0.134, 0.126, 0.033), g.ramp01(fine, 0.32, 0.64))
        stone = g.mix(crags, moss, g.mul(slope, 0.79))
        # Fissures are darkest in the compressed strata and open through the pale streaks.
        warped = g.vm("ADD", c, g.vm("SCALE", (0.25, 0.22, 0.29), fine))
        vein = g.node(
            "ShaderNodeTexVoronoi", {"Vector": warped, "Scale": scale * 1.88}, feature="DISTANCE_TO_EDGE"
        ).outputs[0]
        cracks = g.ramp01(vein, 0.041, 0.004)
        stone = g.mix(stone, (0.31, 0.29, 0.336), cracks, "MULTIPLY")
        height = g.node("ShaderNodeSeparateXYZ", {0: p}).outputs[2]
        high = g.ramp01(g.add(height, g.mul(fine, 1.4)), 1.1, 2.3)
        connect(g.nt, ps.inputs["Roughness"], g.add(0.23, g.mul(0.59, high)))
        connect(
            g.nt, ps.inputs["Base Color"], g.mix((0.023, 0.028, 0.039), stone, g.add(0.25, g.mul(0.75, high)))
        )
        connect(g.nt, ps.inputs["Normal"], g.bump(fine, 0.46, 0.45 / scale, g.bump(n, 0.49, 1.9 / scale)))
        g.finish(ps.outputs[0])


def crag(mesh, rand, x, y, bottom, top, w, d=None, mat="Schist", n=10, slant=None, flat=0.26):
    """Block fracture with broken shoulders, bedding planes and an asymmetric crown."""
    d = d if d is not None else w * 0.8
    choice = rand.uniform
    if slant is None:
        slant = choice(-0.32, 0.36)
    rot = choice(-pi, pi)
    corners = []
    for j in range(n):
        a = (j + choice(-0.18, 0.18)) * tau / n
        r = choice(0.78, 1.2) / (abs(cos(a)) ** 3.5 + abs(sin(a)) ** 3.5) ** (1 / 3.5)
        corners.append((r * cos(a), r * sin(a), choice(-1, 1)))
    h = top - bottom
    rows = []
    for u, v in ((0, 0.95), (0.36, 1.01), (0.73, 0.925), (0.91, 0.75), (1, 0.50)):
        pts = []
        for a, b, s in corners:
            j = choice(0.90, 1.10) * v
            xx = a * cos(rot) - b * sin(rot)
            yy = a * sin(rot) + b * cos(rot)
            z = bottom + h * (u + flat * u * (0.31 * s + 0.54 * xx + choice(-0.26, 0.26)))
            pts.append((x + w * (xx * j + slant * u), y + d * yy * j, z))
        rows.append(pts)
    # Retain the cut faces, with wind erosion at two smaller scales along the bedding.
    c = (x + w * slant, y, top + h * 0.021)
    divisions = 1
    if SET["detail"] and w > 0.56:
        divisions = 1 + int(min(5, (w * 2.0) ** 0.61))
        if SET["detail"] == 1:
            divisions = min(3, divisions)
    if divisions > 1:
        # Close the crown with a last ring. The same sampling and displacement
        # are used along shared edges so there is no seam through the rock.
        corners = np.asarray(rows + [[c] * n])
        a = np.arange(divisions) / divisions
        axial = corners[:-1, None] * (1 - a[None, :, None, None]) + corners[1:, None] * a[None, :, None, None]
        radial = axial.reshape(-1, n, 3)
        points = (
            radial[:, :, None] * (1 - a[None, None, :, None])
            + np.roll(radial, -1, axis=1)[:, :, None] * a[None, None, :, None]
        )
        tracks = points.reshape(-1, n * divisions, 3)
        x1, y1, z1 = tracks.transpose(2, 0, 1)
        length = min(3.48, w * 0.67)
        grain = 1 / length
        u, v = (x1 + 0.61 * y1) * grain, (z1 * 2.27 - 0.31 * x1 + 0.22 * y1) * grain
        along = fbm(u, v, 4, 121, 0.475)
        cut = fbm(1.32 * u - 0.71 * y1 * grain, 1.73 * v, 4, 33, 0.48)
        relief = min(w * 0.161, 0.61, abs(h) * 0.106)
        tracks[:, :, 0] += relief * (along + 0.33 * cut)
        tracks[:, :, 1] += relief * (cut - 0.47 * along)
        tracks[:, :, 2] += relief * (0.56 * cut + 0.124 * along)
        rows = tracks.tolist()
    mesh.grid(rows, mat, False, True)
    for j in range(n * divisions):
        mesh.poly([rows[-1][j - 1], rows[-1][j], c], mat)
    if bottom < 0.0 < top and w > 0.72:
        shore.append((x, y, w, d))


def island():
    geology()
    col = "04   /   Black reef"
    r = Random(3971)
    U = r.uniform
    m = Mesh("High tide  ·  fractured schist", col)
    global shore
    shore = []
    # Irregular stepped formation under the three tiers of buildings.
    xx, yy = np.meshgrid(np.linspace(-195, 6, 320), np.linspace(231, 442, 290))

    def top(x, y):
        d = np.hypot((x + 105) / 61.0, (y - 350) / 87.0)
        f = fbm(x * 0.047, y * 0.047, 6, 12)
        return np.clip(54.0 - 32 * d**1.15 - 4 * d**12 + f * 3.1, -12, 53)

    zz = top(xx, yy)
    array_grid("Cliff  ·  high ward", col, xx, yy, zz, "Greywacke")
    # Projecting slopes descend to the water to leave an inlet for the lower quay.
    for i in range(105):
        a = i * tau / 105
        q = U(0.89, 1.045)
        dr = 3 * sin(7 * a) + 5 * sin(3 * a)
        x = -105 + (58 * q + dr * 0.46) * cos(a)
        y = 350 + (86 * q + dr) * sin(a)
        h = float(top(x, y))
        if -100 < x < -59 and y < 301:
            h = min(h, 11)
        w = U(4.3, 10.5)
        crag(
            m,
            r,
            x,
            y,
            -6,
            max(U(7, 15), h + U(-2, 7)),
            w,
            w * U(0.73, 1.35),
            r.choice(["Schist", "Greywacke", "Greywacke", "Pumice"]),
            n=13,
            slant=-0.30,
            flat=0.18,
        )
        for j in range(3):
            x1 = x + cos(a) * U(4, 12) + U(-3, 3)
            y1 = y + sin(a) * U(4, 11) + U(-3, 3)
            w1 = U(1.2, 6.2)
            crag(
                m,
                r,
                x1,
                y1,
                -3,
                U(0.36, 1.81) * w1,
                w1,
                w1 * 0.93,
                r.choice(["Greywacke", "Schist"]),
                slant=-0.42,
            )
    for i in range(270):
        a = U(pi * 0.78, 2.08 * pi)
        x = -105 + (67 + U(-3, 7)) * cos(a)
        y = 350 + (99 + U(-4, 13)) * sin(a)
        w = U(0.25, 2.75)
        crag(m, r, x, y, -2, U(0.24, 1.1) * w, w, U(0.5, 1.1) * w, r.choice(["Schist", "Greywacke"]), n=7)
    m.commit()
    reef = Mesh("Signal reef  ·  tidal stacks", col)
    for cx, cy, w, d, h in [
        (20.5, 333, 9, 11, 10.2),
        (108, 138, 20, 19, 11.5),
        (60, 104, 5.4, 6.4, 3.52),
        (-10.8, 126, 4.71, 4.16, 1.84),
        (-4.3, 123, 1.6, 2.1, 0.93),
        (-88.7, 184, 8.0, 5.0, 1.75),
        (38, 78, 4.3, 4, 2.03),
        (91.3, 158, 8.3, 7.1, 4.85),
    ]:
        crag(reef, r, cx, cy, -4.0, h, w * 0.86, d * 0.93, "Greywacke", 13, -0.13)
        for k in range(36):
            a = U(0, tau)
            rad = U(0.48, 1.55)
            x = cx + cos(a) * w * rad
            y = cy + sin(a) * d * rad
            size = U(0.12, 0.65) * w * min(1, 1.7 - rad)
            alt = U(0.54, 1.18) * h * (1.48 - rad)
            crag(
                reef,
                r,
                x,
                y,
                -0.22 * w,
                max(0.06, alt),
                size,
                size * U(0.63, 1.45),
                r.choice(["Greywacke", "Schist"]),
                n=9,
                slant=-0.21,
            )
    reef.commit()


def life():
    """Mixed banks and angles of attack on a loose flock skimming the last light."""
    col = "13   /   Gulls"
    surface("Primary", (0.015, 0.022, 0.036), 0.71)
    surface("Mantle grey", (0.186, 0.208, 0.23), 0.83)
    surface("Ivory", (0.381, 0.388, 0.354), 0.79)
    surface("Ochre", (0.374, 0.201, 0.043), 0.63)
    r = Random(359)
    m = Mesh("An evening updraft", col)

    def gull(x, y, z, w, heading, bank, lift):
        rot = Euler((r.uniform(-0.14, 0.08), bank, heading)).to_matrix()

        def p(a, b, c):
            return tuple(V((x, y, z)) + rot @ (w * V((a, b, c))))

        m.ellipsoid((x, y, z), (0.063 * w, 0.262 * w, 0.066 * w), "Ivory", 13, 8, rot)
        m.ellipsoid(p(0, 0.19, 0.037), (0.061 * w, 0.102 * w, 0.066 * w), "Ivory", 11, 6, rot)
        m.rod(p(0, 0.24, 0.024), p(0, 0.371, 0.004), 0.022 * w, "Ochre", 7, 0.006 * w)
        m.poly(
            [
                p(-0.046, -0.132, 0.007),
                p(-0.126, -0.394, 0.022),
                p(0.125, -0.384, 0.015),
                p(0.036, -0.105, 0.012),
            ],
            "Mantle grey",
        )
        for s in (-1, 1):

            def pp(u, v):
                t = abs(u)
                a = 0.037 + 0.22 * sin(pi * t * 0.81) - 0.362 * t**2
                b = 0.23 * (1.0 - t * t * 0.86) + 0.084 * sin(t * pi)
                h = (0.165 * sin(t * pi) + lift * t - 0.039 * v + 0.046 * sin(v * pi)) * (
                    1.12 if s == 1 else 0.957
                )
                return p(u * s, a - v * b, h)

            m.grid(
                [[pp(i / 18, j / 5) for i in range(19)] for j in range(6)],
                lambda i, j: "Primary" if i > 12 else "Mantle grey",
                True,
            )
            for j in range(5):
                t = 0.718 + j * 0.052
                m.poly(
                    [pp(t, 0.08), pp(t, 0.87), pp(t + 0.118, 1.36 - 0.046 * j), pp(t + 0.083, 0.33)], "Primary"
                )

    for args in [
        (-0.063, 0.131, 69, 0.88, -0.42, -0.13, 0.065),
        (-0.018, 0.162, 98, 0.759, 0.68, 0.23, -0.074),
        (-0.104, 0.104, 113, 0.87, -0.93, -0.41, 0.32),
        (0.048, 0.097, 144, 0.693, 0.39, 0.23, 0.16),
        (0.07, 0.089, 157, 0.63, 0.78, -0.18, 0.13),
        (0.117, 0.063, 194, 0.73, -0.35, -0.19, -0.28),
        (0.089, 0.073, 174, 0.78, 0.29, 0.24, 0.14),
        (0.037, 0.11, 184, 0.72, -0.72, -0.31, -0.22),
    ]:
        u, v, d, w, a, b, f = args
        gull(u * d, d, 21 + v * d, w, a, b, f)
    for i in range(8):
        y = r.uniform(226, 316)
        gull(
            r.uniform(-29, 6),
            y,
            r.uniform(22.4, 27.51),
            r.uniform(0.55, 0.77),
            r.uniform(-1.2, 1.2),
            r.uniform(-0.46, 0.59),
            r.uniform(-0.24, 0.28),
        )
    m.commit()
