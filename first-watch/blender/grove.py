"""Umbrella pines, cypresses and patches of maquis. Foliage has no cards or facing constraints."""

import bpy
from math import cos, sin, pi, tau, sqrt
from random import Random
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from atelier import Mesh, SET, COLS, M, link, shader, connect
from harbor import GREEN, LAND, TREES, E, Z, rgb
from pilgrim import spline


def palette():
    for name, a, b in [
        ("Pine", "291b1b", "673d24"),
        ("Bark", "482822", "875238"),
        ("Amber bark", "723826", "a76634"),
    ]:
        g, ps = shader(name, rgb(a), 0.836)
        p = g.vm("MULTIPLY", g.geom(), (1.5, 1.58, 0.341))
        n = g.noise(p, 5.1, 4, 0.58, 0.73)
        col = g.mix(rgb(a), rgb(b), g.ramp01(n, 0.262, 0.661))
        connect(g.nt, ps.inputs["Base Color"], col)
        connect(g.nt, ps.inputs["Normal"], g.bump(n, 0.448, 0.0423))
        g.finish(ps.outputs[0])
    for name, a, b, d, s in [
        ("Cypress", "172b29", "4e662c", "999530", 2.15),
        ("Needles", "162a20", "495b1c", "92941a", 2.32),
        ("Myrtle", "1e301e", "576523", "8c912c", 2.14),
        ("Broom", "34381c", "777923", "b2ab3a", 2.63),
        ("Golden pine", "202b13", "625f13", "b3a429", 6.26),
        ("Old pine", "15211b", "424b12", "888212", 5.93),
        ("Tips", "314013", "a19018", "e9be3d", 7.73),
    ]:
        g, ps = shader(name, rgb(b), 0.811, 0, **{"Sheen Weight": 0.014})
        p = g.geom()
        normal = g.node("ShaderNodeNewGeometry").outputs["Normal"]
        height = g.node("ShaderNodeSeparateXYZ", {0: normal}).outputs[2]
        noise = g.noise(p, s, 3, 0.5, 0.29)
        f = g.add(noise, g.mul(height, 0.234))
        col = g.ramp(f, [(0.076, rgb(a)), (0.554, rgb(b)), (0.943, rgb(d))], "B_SPLINE")
        connect(g.nt, ps.inputs["Base Color"], col)
        connect(g.nt, ps.inputs["Normal"], g.bump(noise, 0.327, 0.076))
        connect(g.nt, ps.inputs["Emission Color"], col)
        ps.inputs["Emission Strength"].default_value = 0.029
        M[name].cycles.emission_sampling = "NONE"
        tl = g.node("ShaderNodeBsdfTranslucent", {"Color": col})
        g.finish(g.node("ShaderNodeMixShader", {0: 0.112, 1: ps.outputs[0], 2: tl.outputs[0]}).outputs[0])


def mound(m, rg, center, radii, key, n=9, h=5, k=0.12, tilt=0):
    rows = []
    dx, dy, dz = radii
    x, y, z = center
    start = rg.random() * tau
    for j in range(h + 1):
        row = []
        t = pi * (j / h - 0.5) * 0.966
        for i in range(n):
            a = i * tau / n + start + j * pi / n
            u, v = sin(a), cos(a)
            r = 1.0 + k * (rg.uniform(-0.673, 0.71) + 0.554 * sin(3 * a + t) + 0.368 * cos(5 * a - 0.54 * t))
            row.append(
                (x + dx * (r * cos(t) * v + tilt * sin(t)), y + dy * r * cos(t) * u, z + dz * r * sin(t))
            )
        rows.append(row)
    m.grid(rows, key, True, True, cap=True)


def small_tree(m, rg, kind):
    if kind == "spire":
        peak = 1.067
        bend = rg.uniform(-0.048, 0.017)
        m.rod((0, 0, -0.198), (0.013, 0, 0.84), 0.019, "Pine", 8, 0.007)
        rows = []
        for t, r in [
            (0.117, 0.008),
            (0.174, 0.048),
            (0.211, 0.073),
            (0.328, 0.086),
            (0.397, 0.079),
            (0.539, 0.077),
            (0.703, 0.062),
            (0.793, 0.051),
            (0.898, 0.032),
            (0.977, 0.017),
            (peak, 0.0018),
        ]:
            row = []
            for j in range(11):
                angle = j * tau / 11.0
                rr = r * rg.uniform(0.781, 1.163)
                row.append(
                    (rr * cos(angle) + bend * t * t, rr * sin(angle) * 0.969, t + rg.uniform(-0.021, 0.025))
                )
            rows.append(row)
        m.grid(rows, "Cypress", True, True, cap=True)
        for i in range(58):
            t = rg.uniform(0.185, 0.951)
            a = i * 2.3988
            f = 0.077 * (1 - 0.834 * t**2.419)
            h = rg.uniform(0.068, 0.139) * (1.0 - 0.417 * t)
            x = f * rg.uniform(0.4, 1.03)
            mound(
                m,
                rg,
                (x * cos(a) + bend * t * t, x * sin(a), t),
                (f * 0.514, f * 0.54, h),
                "Cypress",
                6,
                4,
                0.21,
                -0.14,
            )
    elif kind == "pine":
        m.line(
            [
                (0, 0, -0.137),
                (0.037, 0.021, 0.24),
                (0.04, 0.053, 0.399),
                (-0.024, 0.042, 0.588),
                (0.11, 0.027, 0.76),
            ],
            [0.089, 0.053, 0.049, 0.042, 0.019],
            "Bark",
            8,
        )
        for i in range(9):
            a = i * 2.3979
            r = rg.uniform(0.263, 0.421)
            c = V((r * cos(a), r * sin(a), 0.813 + rg.uniform(-0.138, 0.02))) if i else V((0.1, 0.04, 0.889))
            p = V((0.018, 0.031, 0.417))
            m.line([p, p.lerp(c, 0.625) - Z * 0.083, c], [0.037, 0.022, 0.011], "Bark", 7)
            for _ in range(6):
                nxt = c + V((rg.uniform(-0.147, 0.136), rg.uniform(-0.137, 0.163), rg.uniform(-0.079, 0.072)))
                mound(
                    m,
                    rg,
                    nxt,
                    (0.177, 0.153, 0.104),
                    rg.choice(["Myrtle", "Needles", "Needles", "Broom"]),
                    8,
                    5,
                    0.21,
                )
    else:
        c = rg.choice(["Needles", "Myrtle", "Myrtle", "Broom"])
        mound(m, rg, (0, 0, 0.222), (0.883, 0.734, 0.67), c, 9, 6, 0.244)
        for j in range(18):
            t = j * 2.389
            k = rg.uniform(0.287, 0.889)
            r = rg.uniform(0.218, 0.529)
            h = 0.151 + sqrt(1 - k * k) * 0.363 + rg.uniform(-0.142, 0.14)
            mound(m, rg, (k * cos(t), k * sin(t) * 0.871, h), (r, r * 0.878, r * 0.911), c, 7, 5, 0.266)


def templates():
    proto = {}
    rg = Random(8946)
    for kind, num in [("spire", 5), ("pine", 6), ("brush", 10)]:
        family = []
        for i in range(num):
            m = Mesh(kind + "  /  habit " + str(i), GREEN)
            small_tree(m, rg, kind)
            ob = m.commit()
            family.append(ob.data)
            bpy.data.objects.remove(ob, do_unlink=True)
        proto[kind] = family
    return proto


def village():
    collision = []
    for obj in COLS.get(LAND, ()).objects if LAND in COLS else ():
        if obj.name.startswith("Far"):
            continue
        collision.append(
            BVHTree.FromPolygons([v.co for v in obj.data.vertices], [p.vertices[:] for p in obj.data.polygons])
        )

    def surface(x, y, default=None):
        h = default
        for tree in collision:
            p, _, _, _ = tree.ray_cast(V((x, y, 65)), -Z, 79)
            if p and (h is None or p.z > h):
                h = p.z
        return h

    proto = templates()
    rg = Random(9466)

    def place(x, y, z, s, kind):
        if 42.77 < x < 62 and 151.3 < y < 191.5 and kind == "brush":
            return
        data = rg.choice(proto[kind])
        o = link(bpy.data.objects.new(kind.capitalize(), data), GREEN)
        o.location = (x, y, z)
        o.rotation_euler.z = rg.random() * tau
        o.scale = (s * rg.uniform(0.882, 1.14), s * rg.uniform(0.951, 1.13), s)

    for x, y, z, s, k in TREES:
        if k != "brush":
            h = surface(x, y)
            if h is None:
                h = z
            base = z if h < z - 1.28 else h - 0.175
            place(x, y, base, s, k)
            continue
        if y < 0 and x > 0:
            continue
        for _ in range(rg.randint(1, 4)):
            dx = x + rg.uniform(-s * 0.965, s * 0.965)
            dy = y + rg.uniform(-s * 0.52, s * 0.52)
            h = surface(dx, dy)
            if h is None or h < 2.15:
                continue
            u = s * rg.uniform(0.54, 1.21)
            place(dx, dy, h - 0.24 * u, u, k)
    # Clusters trace discontinuous paths along the two shoulders of the islands.
    sites = [
        (-86, 154, 13, 1.17),
        (-73, 145.6, 12, 1.24),
        (-59, 159.2, 9, 1.24),
        (-57, 151.9, 11, 1.087),
        (-44.8, 148.3, 13, 1.063),
        (-61, 167, 9, 1.36),
        (-39, 146.7, 10, 0.89),
        (-38, 164, 9, 0.96),
        (-35, 153, 10, 0.794),
        (-80, 184.2, 9, 1.45),
        (-49, 177, 8, 1.49),
        (-84, 216, 9, 1.45),
        (-56, 222, 9, 1.78),
        (-34.7, 203, 6, 1.232),
        (-33.5, 208, 7, 1.298),
        (52.5, 149.3, 9, 0.95),
        (59.1, 151, 12, 1.18),
        (70, 154.7, 14, 1.32),
        (65.0, 150.5, 9, 0.842),
        (80.6, 153.0, 16, 1.411),
        (53.5, 164, 9, 1.156),
        (79, 179, 14, 1.068),
        (96, 192, 11, 1.36),
        (80, 208, 11, 1.39),
        (106, 194, 11, 1.13),
        (68.5, 198.6, 11, 1.18),
        (-11, -44, 8, 1.14),
        (-17, -38, 12, 1.116),
    ]
    for x, y, count, s in sites:
        for i in range(count):
            a, b = rg.gauss(x, 3.21), rg.gauss(y, 1.831)
            h = surface(a, b)
            if not h or h < 2.89 or 41.2 < a < 55.5 and 151.2 < b < 162.34:
                continue
            r = s * rg.uniform(0.68, 1.63)
            place(a, b, h - 0.229 * r, r, "brush")
    for i in range(62):
        x, y = rg.uniform(-18, 12), rg.uniform(-67, -36)
        h = surface(x, y)
        if h and h > 4:
            place(x, y, h - 0.167, rg.uniform(2.1, 7.32), rg.choice(["spire", "pine", "pine"]))

    # A sheltered stand above the inlet is visible on both reverse angles.
    for x, y, r, n in [
        (-97, 55, 17, 14),
        (-129, 31, 19, 26),
        (-106, 89, 24, 12),
        (-118, 174, 21, 9),
        (-28, -47, 22, 16),
        (-72, -69, 24, 23),
        (-47, -91, 20, 17),
        (29, -106, 19, 13),
        (11, -53, 19, 7),
        (177, 49, 21, 17),
    ]:
        for _ in range(n):
            u, v = rg.uniform(-r, r) + x, rg.uniform(-r, r) + y
            h = surface(u, v)
            if h is None or h < 3.8:
                continue
            size = rg.uniform(3.132, 8.636)
            place(u, v, h - 0.38, size, rg.choice(["spire", "spire", "pine"]))
            for _ in range(3):
                p, q = u + rg.gauss(0, 2.63), v + rg.gauss(0, 1.68)
                h = surface(p, q)
                if h and h > 2.1:
                    place(p, q, h - 0.37, rg.uniform(1.483, 3.592), "brush")


def build():
    palette()
    village()
    if SET.get("bough", 1.0):
        pine()


def old_limb(m, rg, nodes, widths, tone="Pine", n=17):
    p = [V(c) for c in nodes]
    count = (len(nodes) - 1) * 6
    path = [spline(p, j / count) for j in range(count + 1)]
    bands = []
    cross = V((1, 0, 0))
    for i, spot in enumerate(path):
        t = i / count
        w = spline(widths, t)
        axis = (path[min(i + 1, count)] - path[max(0, i - 1)]).normalized()
        second = axis.cross(cross).normalized()
        cross = second.cross(axis).normalized()
        ring = []
        for j in range(n):
            a = tau * j / n
            r = w * (
                1.0 + 0.119 * sin(6 * a - t * 7) + 0.064 * cos(8 * a - 4 * t) + 0.031 * sin(15 * a + 2 * t)
            )
            ring.append(tuple(spot + r * (cos(a) * cross + sin(a) * second)))
        bands.append(ring)
    m.grid(bands, lambda i, j: ("Bark" if i % 5 in (1, 2) else tone), True, True, cap=True)


def fronds(m, rg, center, extent, key, count):
    # Needle sprays taper to a point; denser on windward edges, looser at the crowns.
    dx, dy, dz = extent
    for _ in range(count):
        a = rg.random() * tau
        v = rg.uniform(-0.823, 1.0)
        u = sqrt(1.0 - v * v)
        norm = V((cos(a) * u, sin(a) * u, v))
        base = center + V((norm.x * dx, norm.y * dy, norm.z * dz)) * rg.uniform(0.713, 0.981)
        direction = (norm + V((0.668, -0.082, 0.671))).normalized()
        sprig_length = rg.uniform(0.04, 0.171)
        q = rg.choices((key, "Golden pine", "Tips" if v > -0.062 else "Old pine"), (6, 3, 1))[0]
        for i in range(3 if SET["detail"] else 2):
            ang = rg.uniform(-1.45, 1.45)
            d = (
                direction + V((rg.uniform(-0.49, 0.42), rg.uniform(-0.589, 0.591), rg.uniform(-0.218, 0.454)))
            ).normalized()
            edge = d.cross(V((0.7 * sin(ang), -0.79 * cos(ang), 0.138))).normalized() * rg.uniform(
                0.0083, 0.027
            )
            h = sprig_length * rg.uniform(0.57, 1.24)
            a0 = base + E * rg.uniform(-0.04, 0.04)
            b = a0 + d * h
            c = a0.lerp(b, 0.47) + Z * 0.009
            m.geo(
                [tuple(a0), tuple(c + edge), tuple(b), tuple(c - edge), tuple(c + Z * 0.007)],
                [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)],
                q,
                True,
            )


def pine():
    rg = Random(6147)
    wood = Mesh("Stone pine  /  bole and limbs", GREEN)
    mass = Mesh("Stone pine  /  umbrella canopy", GREEN)
    tips = Mesh("Stone pine  /  needle sprays", GREEN)
    a = (-7.416, 13.473, 5.297)
    paths = [
        (
            [
                a,
                (-7.285, 13.371, 6.21),
                (-7.167, 13.34, 7.286),
                (-6.855, 13.259, 8.195),
                (-6.47, 13.353, 8.735),
                (-6.055, 13.416, 9.437),
                (-5.323, 13.492, 10.183),
                (-4.841, 13.544, 10.455),
                (-3.746, 13.648, 10.965),
            ],
            [0.521, 0.41, 0.359, 0.316, 0.279, 0.211, 0.168, 0.088, 0.024],
        ),
        (
            [
                (-6.781, 13.281, 8.341),
                (-6.523, 13.427, 9.251),
                (-6.723, 13.667, 9.75),
                (-6.613, 13.63, 10.691),
                (-6.903, 13.571, 11.772),
            ],
            [0.292, 0.204, 0.161, 0.113, 0.028],
        ),
        (
            [(-6.083, 13.421, 9.387), (-5.993, 13.521, 9.958), (-5.681, 13.581, 10.49), (-5.53, 13.68, 11.211)],
            [0.171, 0.11, 0.073, 0.037],
        ),
        (
            [
                (-5.973, 13.433, 9.53),
                (-5.622, 13.14, 9.771),
                (-5.02, 13.336, 9.806),
                (-4.534, 13.226, 9.994),
                (-4.248, 13.337, 10.66),
            ],
            [0.099, 0.077, 0.056, 0.043, 0.019],
        ),
        (
            [
                (-5.545, 13.547, 9.94),
                (-5.126, 13.746, 10.287),
                (-4.526, 13.684, 10.582),
                (-3.826, 13.833, 10.673),
                (-3.436, 13.681, 10.942),
            ],
            [0.138, 0.086, 0.067, 0.038, 0.019],
        ),
        (
            [
                (-5.46, 13.436, 10.021),
                (-5.21, 13.407, 10.507),
                (-5.304, 13.598, 10.944),
                (-5.143, 13.516, 11.23),
            ],
            [0.123, 0.091, 0.047, 0.028],
        ),
        (
            [
                (-6.327, 13.383, 8.932),
                (-6.556, 13.419, 9.415),
                (-6.112, 13.388, 9.914),
                (-6.21, 13.275, 10.376),
            ],
            [0.12, 0.087, 0.051, 0.026],
        ),
        (
            [
                (-7.349, 13.338, 6.26),
                (-7.163, 13.545, 6.674),
                (-6.897, 13.648, 7.091),
                (-6.411, 13.784, 7.228),
                (-6.019, 13.91, 7.632),
            ],
            [0.127, 0.111, 0.075, 0.061, 0.037],
        ),
        ([(-6.888, 13.684, 7.072), (-6.641, 13.628, 7.486), (-6.663, 13.677, 7.82)], [0.078, 0.052, 0.024]),
    ]
    for p, w in paths:
        old_limb(wood, rg, p, w)
    for j in range(9):
        d = V((cos(j * tau / 9), sin(j * tau / 9), 0))
        old_limb(
            wood,
            rg,
            [
                V(a) + Z * 1.133,
                V(a) + Z * 0.558 + d * 0.281,
                V(a) + d * 0.796 + Z * 0.398,
                V(a) + d * 1.112 + Z * 0.261,
            ],
            [0.223, 0.214, 0.137, 0.058],
            "Bark",
            11,
        )
    # Lighting and occlusion are computed through all these volumes.
    clumps = [
        (-6.704, 13.582, 10.673, 0.911, 0.976, 0.664),
        (-6.056, 13.619, 11.457, 1.14, 0.925, 0.726),
        (-5.814, 13.159, 10.658, 0.621, 0.691, 0.568),
        (-6.312, 13.638, 10.149, 0.575, 0.776, 0.515),
        (-5.181, 13.614, 11.581, 1.024, 0.861, 0.745),
        (-4.493, 13.488, 11.056, 0.866, 0.813, 0.494),
        (-3.657, 13.661, 10.955, 0.674, 0.531, 0.367),
        (-4.25, 13.29, 10.669, 0.523, 0.581, 0.264),
        (-3.799, 13.333, 11.252, 0.632, 0.644, 0.412),
        (-4.742, 12.884, 11.372, 0.641, 0.622, 0.471),
        (-6.722, 13.68, 7.792, 0.774, 0.657, 0.594),
        (-6.122, 13.825, 7.545, 0.573, 0.641, 0.342),
        (-6.144, 13.893, 7.837, 0.566, 0.489, 0.281),
        (-5.873, 13.973, 7.649, 0.35, 0.411, 0.237),
    ]
    for idx, (x, y, z, rx, ry, rz) in enumerate(clumps):
        c = V((x, y, z))
        mound(mass, rg, c, (rx * 0.866, ry * 0.882, rz * 0.812), "Old pine", 13, 9, 0.187, 0.112)
        for j in range(21):
            a = j * 2.4
            h = rg.uniform(-0.787, 1.0)
            b = sqrt(1.0 - h * h)
            v = V((rx * b * cos(a), ry * b * sin(a), rz * h))
            center = c + v * rg.uniform(0.546, 0.912)
            r = rg.uniform(0.272, 0.436)
            extent = (rx * r, ry * r, rz * (r + 0.132))
            key = "Golden pine" if h > 0.201 and rg.random() < 0.841 else "Old pine"
            mound(mass, rg, center, extent, key, 10, 7, 0.215, 0.287)
            if v.y < 0 or h < -0.16:
                fronds(tips, rg, center, extent, key, [52, 102, 153][SET["detail"]])
        # The inner twig ends remain enclosed in their needle masses.
        closest = min([V(path[-1]) for path, w in paths], key=lambda p: (p - c).length)
        for i in range(4):
            q = c + V((rg.uniform(-rx, rx), rg.uniform(-ry, ry), rg.uniform(-rz, rz))) * 0.682
            p = closest + V((rg.uniform(-0.043, 0.04), 0, 0))
            mid = closest.lerp(q, 0.512) + V((rg.uniform(-0.164, 0.188), 0, -0.19))
            old_limb(wood, rg, [closest, mid, q], [0.036, 0.02, 0.009], "Bark", 8)
    for root, tip in [
        ((-6.52, 13.5, 9.1), (-5.47, 13.67, 9.85)),
        ((-6.61, 13.36, 9.02), (-5.934, 13.32, 9.735)),
        ((-5.17, 13.58, 10.024), (-4.39, 13.29, 10.418)),
        ((-4.88, 13.633, 10.3), (-3.948, 13.74, 10.71)),
    ]:
        point = V(root)
        end = V(tip)
        sub = point.lerp(end, 0.53) + V((0.091, 0.02, -0.157))
        old_limb(wood, rg, [point, sub, end], [0.051, 0.039, 0.011], "Bark", 11)
        for i in range(10):
            q = end + V((rg.uniform(-0.371, 0.261), rg.uniform(-0.397, 0.405), rg.uniform(-0.122, 0.125)))
            mound(mass, rg, q, (0.247, 0.234, 0.166), "Golden pine", 9, 6, 0.167, 0.337)
            fronds(tips, rg, q, (0.242, 0.211, 0.185), "Golden pine", 54)
    for obj in [wood.commit(), mass.commit(), tips.commit()]:
        obj.location.x = SET.get("branchx", -0.358)
        obj.location.z = SET.get("branchz", 0.237)
