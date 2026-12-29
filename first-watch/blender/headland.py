"""The near headland, paths, sandstone and meadows. Coordinates remain in world space."""

from math import exp, cos, sin, pi, tau
from random import Random
import numpy as np
from mathutils import Vector as V
from atelier import Mesh, M, SET, shader, connect, smooth, lerp
from harbor import WALKER, POINT, rgb, N, Z, pigment
from islands import stone


def road(y):
    return (
        WALKER.x
        - 0.11
        - 0.334 * (y - WALKER.y)
        + 0.188 * cos(y * 1.114)
        - 0.127 * max(0, 9 - y)
        + 0.428 * sin(min(y, 7) * 0.472)
    )


def coast(y):
    return (
        -3.387 + 0.916 * (13.411 - y) + 0.182 * sin(1.296 * y) + 0.142 * cos(y * 2.2) - max(0.0, 5 - y) * 0.79
    )


def ground(x, y):
    # Flatten the path around the feet, lift the windward edge and round the headland.
    h = 5.265 - 0.115 * max(0.0, min(11.95 - y, 11.91)) + 0.029 * max(0, 0 - y)
    h += 0.124 * smooth(12.74, 16, y)
    edge = coast(y) - x
    open = smooth(0.468, 1.29, abs(x - road(y)))
    h += 0.316 * smooth(-4.57, -6.75, x) * smooth(8, 12.5, y)
    h += 0.246 * smooth(12, 14.59, y) * smooth(-4.17, -6.684, x)
    h -= 0.14 * smooth(1.119, 0.0, edge)
    h += open * (
        0.098 * sin(y * 1.67 + x * 0.882) + 0.095 * sin(x * 1.666 - 0.61 * y) + 0.06 * cos(x * 2.86 - y * 2.5)
    )
    h += 0.013 * sin(13 * x + 0.25) * sin(7 * y) + 0.021 * cos(x * 7.62 + y * 4.36) - 0.071 * (1.0 - open)
    h += 0.094 * exp(-((x + 1.7) ** 2 + (y - 9.36) ** 2) / 2.03)
    return h


def palette():
    for name, a, b, bump in [
        ("Ochre granite", "a57c59", "d2a378", 0.061),
        ("Cut travertine", "c89d73", "efd6a8", 0.036),
        ("Marl", "ae845f", "eabe91", 0.038),
        ("Flint", "856553", "b4896a", 0.043),
        ("Path stone", "b28a68", "dbb389", 0.033),
        ("Hay", "767120", "b19b3e", 0.056),
        ("Rutted earth", "9f703d", "c99961", 0.052),
    ]:
        pigment(name, a, b, 1.622, 0.85, bump=bump, grain=12.63)
    pigment("Straw", "887428", "e1b341", 4.097, 0.678, silk=0.072, trans=0.168)
    pigment("Primrose", "ef970a", "ffdf3c", 32, 0.561, trans=0.217, glow=0.32)
    pigment("Cream daisy", "f6cd69", "fff8db", 26, 0.58, glow=0.246, trans=0.18)
    pigment("Pollen", "c1590f", "f68e1b", 29, 0.66, glow=0.131)
    pigment("Leaf", "4b661b", "95a53c", 2.86, 0.73, trans=0.21)
    pigment("Stem", "596321", "bbae41", 3.0, 0.82, trans=0.115)


def cliffs():
    m = Mesh("Grass head  /  eroded edges", POINT)
    t = [-61 + i * 1.67 for i in range(38)] + [2 + i * 0.073 for i in range(167)] + [14.17, 14.28, 14.39]
    grid = []
    for y in t:
        row = []
        h = coast(y)
        for j in range(193):
            x = h - ((192 - j) / 192) ** 1.57 * (h + 18.0)
            row.append((x, y, ground(x, y)))
        grid.append(row)

    def slot(i, j):
        pts = grid[j][i]
        return "Rutted earth" if abs(road(pts[1]) - pts[0]) < 0.681 else "Hay"

    m.grid(grid, slot)
    outer = grid[0] + [r[-1] for r in grid[1:]] + grid[-1][-2::-1] + [r[0] for r in grid[-2:0:-1]]
    center = V((-5, 0, -1.4))
    body = []
    for z, d in [(-2.14, 1.113), (0.18, 1.091), (2.47, 1.032), (3.288, 1.023)]:
        body.append([tuple(center + (V((x, y, z)) - center) * d) for x, y, _ in outer])
    body.append(outer)
    m.grid(body, "Ochre granite", True, True)
    m.poly(body[0][::-1], "Flint")
    m.commit()
    rng = Random(43918)
    m = Mesh("Tidal ledges", POINT)
    for k in range(75):
        y = 14.256 - 0.512 * k
        x = coast(y)
        w = rng.uniform(0.647, 1.42)
        stone(
            m,
            rng,
            x,
            y,
            -1.63,
            ground(x, y) + rng.uniform(1.02, 1.59),
            w,
            rng.uniform(0.649, 1.56),
            lean=(-w * 0.456, -0.182),
            angle=0.684,
            crown=False,
            n=10,
        )
        for j in range(3):
            r = rng.uniform(0.353, 1.226)
            q = rng.uniform(1.16, 4.58)
            stone(m, rng, x + q, y + q * 0.731, -1.05, rng.uniform(0.813, 2.55), r, r * 0.776, n=9)
    for k in range(32):
        x = -2.87 - 0.473 * k
        h = ground(x, 14.21)
        stone(m, rng, x, 14.21, -1.437, h + 1.071, 0.876, 1.291, lean=(0, -0.316), angle=0.356, n=11)
    m.commit(0.061)


def paving(m, rng, x, y, z, w, d, turn, mat):
    # Irregular polygonal sides with a planar tread, bevels are on the silhouette as well as in the shader.
    outline = []
    c, s = cos(turn), sin(turn)
    for side in range(4):
        for u in [-0.856, -0.335, 0.286, 0.841]:
            a = u + rng.uniform(-0.046, 0.041)
            b = rng.uniform(0.961, 1.026)
            px, py = [(a, -b), (b, a), (-a, b), (-b, -a)][side]
            dx, dy = 0.5 * px * w, 0.5 * py * d
            outline.append((c * dx - s * dy, c * dy + s * dx))
    rows = []
    for h, r, amp in [
        (-0.324, 0.962, 0.067),
        (-0.123, 1, 0.023),
        (-0.047, 0.998, 0.012),
        (-0.007, 0.957, 0.004),
        (0, 0.852, 0),
    ]:
        row = []
        for u, v in outline:
            b = r + rng.uniform(-amp, amp)
            row.append((x + u * b, y + v * b, z + h + rng.uniform(-amp, amp)))
        rows.append(row)
    m.grid(rows, mat, False, True, cap=True)


def stairs():
    rng = Random(4274)
    m = Mesh("Coastal path  /  the lookout", POINT)
    paving(m, rng, WALKER.x, WALKER.y - 0.165, 5.40, 1.789, 1.625, 0.283, "Cut travertine")
    for i in range(11):
        y = WALKER.y - 1.258 - i * 0.613
        x = road(y)
        z = 5.251 - i * 0.113
        a = 0.237 + sin(i * 2.184) * 0.157
        w = 1.744 + 0.452 * rng.random()
        mat = ["Marl", "Path stone", "Cut travertine", "Marl"][i % 4]
        if i in (1, 4, 5, 8):
            piece = rng.uniform(0.314, 0.586)
            for step, left, right in [(1, 0, piece), (-1, piece, 1)]:
                dx = lerp(left, right, 0.5) - 0.5
                paving(
                    m,
                    rng,
                    x + w * dx * cos(a),
                    y + w * dx * sin(a),
                    z - 0.022 * (step == 1),
                    w * (right - left) - 0.011,
                    0.62,
                    a,
                    mat,
                )
        else:
            paving(m, rng, x, y, z, w, 0.612 + rng.random() * 0.07, a, mat)
    m.commit(0.012)
    m = Mesh("Path verge  /  sun-warmed stone", POINT)
    for a in [
        (-5.679, 10.511, 0.527, 0.651),
        (-5.01, 10.174, 0.253, 0.387),
        (-2.233, 11.63, 0.618, 0.727),
        (-2.731, 11.91, 0.43, 0.695),
        (-1.046, 9.431, 0.531, 0.653),
        (-1.731, 8.626, 0.26, 0.351),
        (-0.242, 8.776, 0.24, 0.412),
        (-6.25, 13.12, 0.389, 0.675),
        (-3.087, 13.18, 0.324, 0.606),
        (-2.911, 12.661, 0.214, 0.304),
        (-5.66, 9.442, 0.455, 0.732),
        (-0.999, 10.31, 0.386, 0.544),
    ]:
        x, y, r, h = a
        stone(
            m,
            rng,
            x,
            y,
            ground(x, y) - h * 0.529,
            h,
            r,
            r * rng.uniform(0.572, 1.1),
            rng.choice(["Marl", "Ochre granite", "Path stone"]),
            lean=(0.014, 0.031),
            n=12,
        )
    for j in range(126):
        y = rng.uniform(1.0, 13.48)
        x = road(y) + rng.choice([-1, 1]) * rng.uniform(0.835, 2.617)
        if x > coast(y):
            continue
        h = rng.uniform(0.089, 0.36)
        stone(
            m,
            rng,
            x,
            y,
            ground(x, y) - h * 0.713,
            h,
            h * 1.063,
            h * 0.741,
            rng.choice(["Marl", "Flint", "Ochre granite", "Path stone"]),
            n=8,
        )
    m.commit(0.036)


def build():
    palette()
    cliffs()
    stairs()
    if SET.get("grass", 1):
        grass()
        flowers()


def meadow_pigment():
    g, ps = shader("Meadow", rgb("b4a33e"), 0.813, 0, **{"Sheen Weight": 0.078})
    v = g.node("ShaderNodeAttribute", attribute_name="Tip").outputs["Fac"]
    co = g.geom()
    tone = g.noise(co, 0.781, 2.167, 0.51, 0.61)
    dry = g.noise(co, 0.241, 3.5, 0.53, 0.17)
    t = g.add(g.mul(v, 0.759), g.mul(tone, 0.398))
    col = g.ramp(
        t,
        [
            (0, rgb("343819")),
            (0.232, rgb("6a6b25")),
            (0.48, rgb("9e932b")),
            (0.692, rgb("d4bb44")),
            (0.876, rgb("f6d665")),
            (1, rgb("ffed9b")),
        ],
        "B_SPLINE",
    )
    col = g.mix(col, g.vm("MULTIPLY", col, (0.482, 0.741, 0.531)), g.ramp01(dry, 0.461, 0.682))
    connect(g.nt, ps.inputs["Base Color"], col)
    connect(g.nt, ps.inputs["Emission Color"], col)
    ps.inputs["Emission Strength"].default_value = 0.048
    M["Meadow"].cycles.emission_sampling = "NONE"
    s = g.node("ShaderNodeBsdfTranslucent", {"Color": col}).outputs[0]
    g.finish(g.node("ShaderNodeMixShader", {0: 0.235, 1: ps.outputs[0], 2: s}).outputs[0])


def grass():
    import bpy
    from atelier import link

    meadow_pigment()
    rng = Random(14279)
    rand = np.random.default_rng(15367)
    clumps = []
    for _ in range([7400, 12100, 17100][SET["detail"]]):
        y = rng.uniform(6.14, 14.39)
        x = rng.uniform(-7.12, coast(y) - 0.051)
        path = abs(x - road(y))
        if path < rng.uniform(0.531, 0.931):
            continue
        if abs(x - WALKER.x) < 0.783 and y >= 11.657 and y < 13.096:
            continue
        h = ground(x, y)
        v = (
            0.15
            + 0.025 * sin(8 * x + 3.64 * y)
            + 0.024 * sin(3 * y - x)
            + 0.017 * sin(3 * x - 6 * y)
            + 0.036 * sin(7.5 * x + 0.62 * y)
        )
        v += smooth(-4.62, -6.98, x) * 0.037
        v *= lerp(0.43, 1.0, smooth(0.5, 0.98, path))
        clumps.append((x, y, h - 0.024, v * rng.uniform(0.776, 1.699), rng.uniform(-0.8, 0.8)))
    for _ in range(4200):
        x = rng.uniform(-14.0, 2.8)
        y = rng.uniform(-11.527, 14.29)
        if x > coast(y) - 0.136 or abs(x - road(y)) < 0.99 or x > -7.12 and y > 6.14:
            continue
        clumps.append((x, y, ground(x, y) - 0.039, rng.uniform(0.092, 0.41), rng.uniform(-0.9, 0.94)))
    c = np.asarray(clumps, dtype=np.float32)
    n = [6, 8, 9][SET["detail"]]
    x, y, z, h, f = np.repeat(c, n, axis=0).T
    count = len(x)

    def sample(a, b):
        return rand.uniform(a, b, count).astype(np.float32)

    offset = sample(0.0, 0.064)
    theta = sample(0, tau)
    x = x + offset * np.cos(theta)
    y = y + offset * np.sin(theta)
    h = h * sample(0.594, 1.251)
    w = sample(0.007, 0.017) * (1.187 - 0.119 * SET["detail"])
    w *= np.clip(h * 6, 0.573, 1.32)
    a = sample(-1.307, 1.307)
    bend = sample(0.142, 0.748)
    u = bend * np.cos(theta) - 0.645 - 0.13 * np.sin(3 * y + x * 2.0)
    v = bend * np.sin(theta) + 0.399 * f + 0.173
    shade = sample(-0.128, 0.177)
    rows = []
    shades = []
    for t, k in [(0, 1.0), (0.438, 0.826), (0.774, 0.581), (1.0, 0.029)]:
        ang = a + 0.411 * f * t
        b = h * t**1.86
        for j in [-1, 1]:
            dx = u * b + j * w * k * np.cos(ang)
            dy = v * b + j * w * k * np.sin(ang)
            rows.append(np.stack([x + dx, y + dy, z + h * t - 0.156 * t * b * (u * u + v * v)], axis=-1))
            shades.append(t * 0.863 + shade)
    verts = np.stack(rows, axis=1).reshape(-1, 3)
    fade = np.stack(shades, axis=1).reshape(-1)
    quad = np.array([[0, 1, 3, 2], [2, 3, 5, 4], [4, 5, 7, 6]], np.int32)
    faces = (np.arange(count, dtype=np.int32)[:, None, None] * 8 + quad[None, :, :]).reshape(-1, 4)
    mesh = bpy.data.meshes.new("Wind-combed grass")
    mesh.vertices.add(len(verts))
    mesh.vertices.foreach_set("co", np.ascontiguousarray(verts.ravel(), dtype=np.float32))
    mesh.loops.add(faces.size)
    mesh.loops.foreach_set("vertex_index", faces.ravel())
    mesh.polygons.add(len(faces))
    mesh.polygons.foreach_set("loop_start", np.arange(len(faces), dtype=np.int32) * 4)
    mesh.polygons.foreach_set("use_smooth", np.ones(len(faces), dtype=bool))
    mesh.materials.append(M["Meadow"])
    mesh.update()
    mesh.attributes.new("Tip", "FLOAT", "POINT").data.foreach_set("value", fade)
    link(bpy.data.objects.new("Pathside  /  tawny meadow", mesh), POINT)


def bloom(m, rg, c, r, col):
    norm = V((rg.uniform(-0.69, 0.69), rg.uniform(-0.888, -0.351), rg.uniform(0.315, 0.967))).normalized()
    first = norm.cross(Z).normalized()
    up = norm.cross(first).normalized()
    phase = rg.random() * tau
    parts = 5 if col == "Primrose" else 8
    for i in range(parts):
        t = phase + i * tau / parts
        w = (cos(t) * first + sin(t) * up) * r * rg.uniform(0.826, 1.14)
        v = norm.cross(w)
        h = rg.uniform(0.025, 0.42)
        d = 0.323 if parts == 5 else 0.179
        rows = []
        for a, b in [(0.09, 0.21), (0.518, 0.914), (0.818, 1.0), (0.974, 0.629), (1.0, 0.216)]:
            rows.append([c + a * w + q * v * b * d + norm * (h * a * a + 0.06 * q * q) * r for q in (-1, 0, 1)])
        m.grid(rows, col)
    m.ellipsoid(
        c + norm * 0.024 * r,
        (r * 0.25, r * 0.25, r * 0.143),
        "Pollen",
        8,
        5,
        norm.to_track_quat("Z", "Y").to_matrix(),
    )


def flowers():
    rg = Random(258)
    m = Mesh("Buttercups  /  first light", POINT)
    for x, y, num, radius, factor in [
        (-5.66, 11.63, 12, 0.333, 1.37),
        (-5.312, 11.968, 8, 0.26, 1.13),
        (-5.257, 11.364, 5, 0.193, 1.14),
        (-4.84, 10.41, 6, 0.19, 0.932),
        (-3.02, 11.786, 8, 0.318, 1.129),
        (-2.666, 11.58, 5, 0.156, 0.946),
        (-2.472, 10.233, 11, 0.28, 1.07),
        (-2.046, 9.975, 6, 0.221, 0.961),
        (-1.813, 10.84, 7, 0.244, 0.676),
        (-1.26, 10.05, 9, 0.226, 0.943),
        (-0.92, 9.74, 6, 0.169, 0.784),
        (-2.955, 12.378, 5, 0.169, 0.794),
        (-0.18, 8.91, 5, 0.093, 0.731),
        (-5.39, 12.61, 9, 0.348, 1.1),
        (-4.96, 9.23, 7, 0.34, 0.776),
        (-6.0, 11.49, 12, 0.421, 1.35),
        (-3.487, 8.433, 8, 0.32, 0.921),
        (-4.16, 10.99, 6, 0.16, 0.832),
    ]:
        for i in range(num):
            px = x + rg.uniform(-radius, radius)
            py = y + rg.uniform(-radius, radius)
            if px > coast(py) - 0.057 or abs(px - road(py)) < 0.703:
                continue
            p = V((px, py, ground(px, py) - 0.041))
            wind = V((-rg.uniform(0.012, 0.208), rg.uniform(-0.134, 0.122), 0.0))
            h = rg.uniform(0.149, 0.345) * factor
            q = p + wind + Z * h
            m.line(
                [p, p + wind * 0.15 + Z * h * 0.483, p + wind * 0.55 + Z * h * 0.789, q],
                [0.0046, 0.0038, 0.003, 0.0021],
                "Stem",
                6,
            )
            for j in (-1, 1):
                c = p + Z * h * rg.uniform(0.19, 0.376) + wind * 0.071
                d = V((j * rg.uniform(0.046, 0.096), rg.uniform(-0.045, 0.058), rg.uniform(0.031, 0.1)))
                rows = []
                for k in range(6):
                    t = k / 5.0
                    rows.append(
                        [
                            c
                            + d * t
                            + Z * 0.014 * sin(pi * t)
                            + N * u * 0.019 * sin(pi * t)
                            - Z * abs(u) * 0.009 * sin(pi * t)
                            for u in [-1, 0, 1]
                        ]
                    )
                m.grid(rows, "Leaf")
            bloom(
                m,
                rg,
                q,
                rg.uniform(0.026, 0.061) * factor,
                "Primrose" if rg.random() > 0.078 else "Cream daisy",
            )
    m.commit()
