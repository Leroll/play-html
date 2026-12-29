"""Lightweight geometry and shader utilities, in metres. +Y faces the sea, +Z is up."""

import bpy
import numpy as np
from math import cos, pi, sin, tau
from mathutils import Vector as V
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SET = {}
M = {}
COLS = {}


def collection(name):
    if name not in COLS:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
        COLS[name] = c
    return COLS[name]


def link(obj, col):
    collection(col).objects.link(obj)
    return obj


def rgba(rgb):
    if isinstance(rgb, (float, int)):
        return (rgb, rgb, rgb, 1.0)
    return tuple(rgb[:3]) + (1.0,) if len(rgb) == 3 else tuple(rgb)


def lerp(a, b, t):
    return a + (b - a) * t


def clamp(n, lo=0, hi=1):
    return min(hi, max(n, lo))


def smooth(a, b, x):
    u = clamp((x - a) / (b - a))
    return u * u * (3.0 - 2.0 * u)


def connect(tree, socket, val):
    if isinstance(val, bpy.types.NodeSocket):
        tree.links.new(val, socket)
    elif socket.type == "RGBA":
        socket.default_value = rgba(val)
    else:
        socket.default_value = val


class Graph:
    def __init__(self, nt, clear=True):
        self.nt = nt
        if clear:
            nt.nodes.clear()

    def node(self, name, inputs=None, label="", **kwargs):
        n = self.nt.nodes.new(name)
        if label:
            n.label = label
        for k, v in kwargs.items():
            setattr(n, k, v)
        for idx, value in (inputs or {}).items():
            connect(self.nt, n.inputs[idx], value)
        return n

    def math(self, op, *xs, limit=False):
        return self.node("ShaderNodeMath", dict(enumerate(xs)), operation=op, use_clamp=limit).outputs[0]

    def add(self, a, b):
        return self.math("ADD", a, b)

    def mul(self, a, b):
        return self.math("MULTIPLY", a, b)

    def vm(self, op, a, b):
        n = self.node("ShaderNodeVectorMath", {0: a, 3 if op == "SCALE" else 1: b}, operation=op)
        return n.outputs["Value" if op in ("DISTANCE", "DOT_PRODUCT") else "Vector"]

    def mix(self, a, b, fac, mode="MIX"):
        return self.node("ShaderNodeMixRGB", {0: fac, 1: a, 2: b}, blend_type=mode).outputs[0]

    def noise(self, co, scale=1, detail=4, rough=0.58, distortion=0.0):
        return self.node(
            "ShaderNodeTexNoise",
            {"Vector": co, "Scale": scale, "Detail": detail, "Roughness": rough, "Distortion": distortion},
        ).outputs[0]

    def ramp(self, fac, keys, interp="LINEAR"):
        n = self.node("ShaderNodeValToRGB", {0: fac})
        r = n.color_ramp
        r.interpolation = interp
        r.elements.remove(r.elements[1])
        for j, (pos, color) in enumerate(keys):
            e = r.elements[0] if j == 0 else r.elements.new(pos)
            e.position = pos
            e.color = rgba(color)
        return n.outputs[0]

    def ramp01(self, a, x, y):
        return self.math("MULTIPLY_ADD", a, 1.0 / (y - x), -x / (y - x), limit=True)

    def geom(self):
        return self.node("ShaderNodeNewGeometry").outputs[0]

    def bump(self, val, strength, dist, normal=None):
        ins = {"Height": val, "Strength": strength, "Distance": dist}
        if normal is not None:
            ins["Normal"] = normal
        return self.node("ShaderNodeBump", ins).outputs["Normal"]

    def arrange(self, output):
        # Keep the generated materials editable in the Shader and Compositing workspaces.
        levels = {output: 0}
        queue = [output]
        for n in queue:
            for s in n.inputs:
                for edge in s.links:
                    p = edge.from_node
                    if levels.get(p, -1) <= levels[n]:
                        levels[p] = levels[n] + 1
                        queue.append(p)
        y = {}
        for n, d in sorted(levels.items(), key=lambda p: p[1]):
            n.location = (480 - d * 315, y.get(d, 360))
            y[d] = n.location.y - (540 if n.type in {"BSDF_PRINCIPLED", "GLARE"} else 335)

    def finish(self, surf, volume=None):
        o = self.node("ShaderNodeOutputMaterial")
        if surf is not None:
            connect(self.nt, o.inputs["Surface"], surf)
        if volume is not None:
            connect(self.nt, o.inputs["Volume"], volume)
        self.arrange(o)


def shader(key, color=(0.25, 0.25, 0.25), rough=0.5, metal=0.0, **opts):
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    m.diffuse_color = rgba(color)
    m.metallic = metal
    m.roughness = rough
    M[key] = m
    g = Graph(m.node_tree)
    ps = g.node(
        "ShaderNodeBsdfPrincipled", {"Base Color": color, "Roughness": rough, "Metallic": metal, **opts}
    )
    return g, ps


def surface(
    key,
    color,
    rough=0.6,
    metal=0.0,
    tint=None,
    scale=2,
    bump=0.0,
    grain=25.0,
    glow=0.0,
    silk=0.0,
    translucence=0.0,
):
    g, ps = shader(key, color, rough, metal, **{"Sheen Weight": silk})
    if tint is not None or bump:
        co = g.geom()
    base = color
    if tint is not None:
        n = g.noise(co, scale, 5, 0.67, 0.13)
        base = g.mix(color, tint, g.ramp01(n, 0.29, 0.71))
        connect(g.nt, ps.inputs["Base Color"], base)
    if bump:
        n = g.noise(co, grain, 4, 0.6)
        connect(g.nt, ps.inputs["Normal"], g.bump(n, 0.48, bump))
    if glow:
        connect(g.nt, ps.inputs["Emission Color"], base)
        ps.inputs["Emission Strength"].default_value = glow
        M[key].cycles.emission_sampling = "NONE"
    surf = ps.outputs[0]
    if translucence:
        trans = g.node("ShaderNodeBsdfTranslucent", {"Color": base}).outputs[0]
        surf = g.node("ShaderNodeMixShader", {0: translucence, 1: surf, 2: trans}).outputs[0]
    g.finish(surf)
    return M[key]


def indexed_mesh(name, col, verts, faces, mats, ids=None, smoothed=False, bevel=0, transform=None):
    data = bpy.data.meshes.new(name)
    data.from_pydata(verts, [], faces)
    for mat in mats:
        data.materials.append(M[mat])
    if ids is not None and len(mats) > 1:
        data.polygons.foreach_set("material_index", np.asarray(ids, dtype=np.int32))
    if smoothed is True:
        data.polygons.foreach_set("use_smooth", np.ones(len(faces), dtype=bool))
    elif not isinstance(smoothed, bool):
        data.polygons.foreach_set("use_smooth", np.asarray(smoothed, dtype=bool))
    if transform is not None:
        data.transform(transform)
    data.update()
    ob = link(bpy.data.objects.new(name, data), col)
    if bevel:
        mod = ob.modifiers.new("Light catching edges", "BEVEL")
        mod.width = bevel
        mod.segments = 2
        mod.limit_method = "ANGLE"
        mod.angle_limit = 0.59
        mod.harden_normals = True
    return ob


class Mesh:
    """Batch small parts by spatial or functional unit instead of thousands of objects."""

    def __init__(self, name, col, transform=None):
        self.name = name
        self.col = col
        self.v = []
        self.f = []
        self.ids = []
        self.smooth = []
        self.mats = {}
        self.transform = transform

    def material_id(self, mat):
        return self.mats.setdefault(mat, len(self.mats))

    def face(self, f, mat, sm=False):
        self.f.append(f)
        self.ids.append(self.material_id(mat))
        self.smooth.append(sm)

    def geo(self, pts, fs, mat, sm=False):
        base = len(self.v)
        self.v.extend(pts)
        mid = self.material_id(mat)
        self.f.extend(tuple(base + i for i in f) for f in fs)
        self.ids.extend([mid] * len(fs))
        self.smooth.extend([sm] * len(fs))

    def poly(self, pts, mat, sm=False):
        i = len(self.v)
        self.v.extend(pts)
        self.face(tuple(range(i, len(self.v))), mat, sm)

    def quad(self, a, b, c, d, mat, sm=False):
        i = len(self.v)
        self.v.extend((a, b, c, d))
        self.face((i, i + 1, i + 2, i + 3), mat, sm)

    def grid(self, rows, mat, sm=True, wrap=False, flip=False, cap=False):
        base = len(self.v)
        stride = len(rows[0])
        for row in rows:
            self.v.extend(row)
        for j in range(len(rows) - 1):
            for i in range(stride - 1 + wrap):
                a = base + j * stride + i
                b = base + j * stride + (i + 1) % stride
                self.face(
                    (a, a + stride, b + stride, b) if flip else (a, b, b + stride, a + stride),
                    mat(i, j) if callable(mat) else mat,
                    sm,
                )
        if cap:
            top = base + (len(rows) - 1) * stride
            self.face(tuple(reversed(range(base, base + stride))), mat(0, 0) if callable(mat) else mat)
            self.face(tuple(range(top, top + stride)), mat(0, len(rows) - 2) if callable(mat) else mat)

    def box(self, center, size, mat, yaw=0.0, rot=None):
        x, y, z = center
        a, b, c = (s * 0.5 for s in size)
        r, s = cos(yaw), sin(yaw)
        if rot is None:
            pts = [
                (x + u * r - v * s, y + u * s + v * r, z + w)
                for w in (-c, c)
                for u, v in ((-a, -b), (a, -b), (a, b), (-a, b))
            ]
        else:
            pts = [
                tuple(V(center) + rot @ V((u, v, w)))
                for w in (-c, c)
                for u, v in ((-a, -b), (a, -b), (a, b), (-a, b))
            ]
        self.geo(pts, ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)), mat)

    def lathe(self, x, y, profile, mat, n=16, sm=True, phase=0.0, cap=True):
        rows = []
        for rec in profile:
            z, r = rec[:2]
            d = rec[2] if len(rec) > 2 else r
            dx = rec[3] if len(rec) > 3 else 0
            dy = rec[4] if len(rec) > 4 else 0
            rows.append(
                [
                    (x + dx + r * cos(i * tau / n + phase), y + dy + d * sin(i * tau / n + phase), z)
                    for i in range(n)
                ]
            )
        self.grid(rows, mat, sm, True, cap=cap)

    def cyl(self, c, r, h, mat, n=12, r2=None, sm=True):
        x, y, z = c
        self.lathe(x, y, [(z - h / 2, r), (z + h / 2, r if r2 is None else r2)], mat, n, sm)

    def rod(self, a, b, r, mat, n=6, r2=None, sm=True, cap=True):
        a, b = V(a), V(b)
        d = (b - a).normalized()
        if d.length < 0.5:
            return
        t = d.cross(V((0, 0, 1) if abs(d.z) < 0.96 else (0, 1, 0))).normalized()
        u = d.cross(t)
        vectors = [cos(i * tau / n) * t + sin(i * tau / n) * u for i in range(n)]
        self.grid(
            [
                [tuple(origin + radius * v) for v in vectors]
                for origin, radius in ((a, r), (b, r if r2 is None else r2))
            ],
            mat,
            sm,
            True,
            cap=cap,
        )

    def line(self, points, r, mat, n=6, loop=False):
        ps = [V(v) for v in points]
        rows = []
        for i, p in enumerate(ps):
            prev = ps[(i - 1) % len(ps)] if loop or i else p
            nex = ps[(i + 1) % len(ps)] if loop or i < len(ps) - 1 else p
            d = (nex - prev).normalized()
            if i == 0:
                t = d.cross(V((0, 0, 1) if abs(d.z) < 0.96 else (0, 1, 0))).normalized()
            u = d.cross(t).normalized()
            t = u.cross(d)
            radius = r[i] if isinstance(r, (tuple, list)) else r
            rows.append([tuple(p + radius * (cos(j * tau / n) * t + sin(j * tau / n) * u)) for j in range(n)])
        if loop:
            rows.append(rows[0])
        self.grid(rows, mat, True, True, cap=not loop)

    def ellipsoid(self, c, s, mat, n=12, v=7, rot=None):
        rows = []
        for j in range(v + 1):
            p = -pi * 0.4999 + pi * 0.9998 * j / v
            pts = []
            for i in range(n):
                a = i * tau / n
                d = V((s[0] * cos(a) * cos(p), s[1] * sin(a) * cos(p), s[2] * sin(p)))
                pts.append(tuple(V(c) + (d if rot is None else rot @ d)))
            rows.append(pts)
        self.grid(rows, mat, True, True)

    def commit(self, bevel=0):
        if not self.f:
            return None
        ob = indexed_mesh(
            self.name, self.col, self.v, self.f, list(self.mats), self.ids, self.smooth, bevel, self.transform
        )
        self.v.clear()
        self.f.clear()
        self.ids.clear()
        self.smooth.clear()
        return ob


def array_grid(name, col, x, y, z, mat, sm=True):
    """Create a dense regular patch without a Python object per face."""
    shape = x.shape
    h, w = shape
    mesh = bpy.data.meshes.new(name)
    mesh.vertices.add(w * h)
    coords = np.stack((x, y, z), axis=2).astype(np.float32).ravel()
    mesh.vertices.foreach_set("co", coords)
    off = np.arange(w * h, dtype=np.int32).reshape(shape)[:-1, :-1].ravel()
    idx = (off[:, None] + np.array([0, 1, w + 1, w], dtype=np.int32)).ravel()
    mesh.loops.add(len(idx))
    mesh.loops.foreach_set("vertex_index", idx)
    mesh.polygons.add(len(off))
    mesh.polygons.foreach_set("loop_start", np.arange(0, len(idx), 4, dtype=np.int32))
    mesh.polygons.foreach_set("use_smooth", np.full(len(off), sm, dtype=bool))
    mesh.materials.append(M[mat])
    mesh.update(calc_edges=True)
    return link(bpy.data.objects.new(name, mesh), col)


def lantern(col, name, location, watts, radius, color=(1.0, 0.317, 0.081)):
    """Give visible bulbs a soft pool of light on the nearby masonry, ropes and water."""
    power = watts * SET.get("candles", 1.77)
    if not power:
        return
    bulb = bpy.data.lights.new(name, "POINT")
    bulb.energy = power
    bulb.color = color
    bulb.shadow_soft_size = radius
    holder = link(bpy.data.objects.new(name, bulb), col)
    holder.location = location
