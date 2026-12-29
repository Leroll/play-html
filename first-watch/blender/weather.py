"""Sculpted cumulus banks with smooth-union distance fields and preintegrated sunlight.

Mesh generation is local to each bank. Shading comes from its own distance field sampled towards
the illuminated upper edge. The resulting vertices, including the shaded rear, live in the .blend.
"""

from math import sin, cos, sqrt, radians
from random import Random
from pathlib import Path
import numpy as np
import bpy
from atelier import SET, M, link, shader
from harbor import SKY


def saturate(x):
    return np.clip(x, 0, 1)


def map01(v, a, b):
    t = saturate((v - a) / (b - a))
    return t * t * (3.0 - 2.0 * t)


def description(layout, seed):
    rng = Random(seed)
    parts = []
    for x, y, z, r, w, k in layout:
        body = (x, y, z, r, w, k)
        parts.append(body)
        for i in range(round(12 + max(0, r - 35) * 0.205)):
            u = i * 2.39996 + rng.uniform(-0.53, 0.52)
            v = rng.uniform(-0.449, 1.0)
            q = rng.uniform(0.717, 0.991)
            a, b, c = sqrt(1 - v * v) * cos(u) * q, sqrt(1 - v * v) * sin(u) * q, v * q
            s = rng.uniform(0.237, 0.417)
            dx, dy, dz = r * s, w * s, k * s
            p, t, h = x + a * r, y + b * w, z + c * k
            parts.append((p, t, h, dx, dy, dz))
            for j in range(rng.randint(6, 10)):
                u = j * 2.39996 + rng.uniform(-0.422, 0.529)
                v = rng.uniform(-0.627, 1.0)
                q = rng.uniform(0.737, 1.04)
                a, b, c = cos(u) * sqrt(1 - v * v) * q, sin(u) * sqrt(1 - v * v) * q, v * q
                r1 = rng.uniform(0.273, 0.524)
                parts.append((p + dx * a, t + dy * b, h + dz * c, dx * r1, dy * r1, dz * r1))
    return parts


def distance(parts, step):
    bounds = np.array(parts, np.float32)
    floor = (bounds[:, :3] - bounds[:, 3:]).min(axis=0) - step * 5 - 6
    top = (bounds[:, :3] + bounds[:, 3:]).max(axis=0) + step * 5 + 6
    size = np.ceil((top - floor) / step).astype(int)
    size[0] = max(size[0], 5)
    grid = np.full(tuple(size), 88.0, dtype=np.float32)
    axis = [np.arange(n, dtype=np.float32) * step + v for n, v in zip(size, floor)]
    for x, y, z, a, b, c in parts:
        r = min(a, b, c)
        if r < step * 0.636:
            continue
        k = min(6, r * 0.229)
        center = (x, y, z)
        radii = (a, b, c)
        spans = [
            slice(*np.searchsorted(g, [m - w - k - 2.231 * step, m + w + k + 2.231 * step]))
            for g, m, w in zip(axis, center, radii)
        ]
        q = grid[tuple(spans)]
        u, v, t = [((g[s] - m) / w) ** 2 for g, s, m, w in zip(axis, spans, center, radii)]
        h = (np.sqrt(u[:, None, None] + v[None, :, None] + t[None, None, :]) - 1) * r
        blend = np.maximum(k - abs(q - h), 0)
        np.minimum(q, h, out=q)
        q -= blend * blend * (0.25 / k)
    return grid, floor


def surface(d):
    # A vertex per intersected cell, averaging all sign-changing edge crossings.
    inside = d < 0
    visible = np.zeros(d.shape, bool)
    incident = []
    axes = np.eye(3, dtype=np.int32)
    for k, axis in enumerate(axes):
        change = inside != np.roll(inside, -1, axis=k)
        idx = np.array(np.nonzero(change)).T.astype(np.int32)
        b, c = axes[(k + 1) % 3], axes[(k + 2) % 3]
        faces = np.stack([idx, idx - b, idx - b - c, idx - c], axis=1)
        backward = ~inside[tuple(idx.T)]
        faces[backward] = faces[backward, ::-1]
        visible[tuple(faces.reshape(-1, 3).T)] = True
        a = d[tuple(idx.T)]
        z = d[tuple((idx + axis).T)]
        f = a / (a - z)
        pts = idx.astype(np.float32) + f[:, None] * axis.astype(np.float32)
        incident.append((faces, pts))
    index = np.zeros(d.shape, np.int32)
    n = int(np.sum(visible))
    index[visible] = np.arange(n, dtype=np.int32)
    p = np.zeros((n, 3), np.float32)
    count = np.zeros(n, np.int32)
    faces = []
    for address, pts in incident:
        ids = index[tuple(address.reshape(-1, 3).T)].reshape(-1, 4)
        faces.append(ids)
        for j in range(4):
            ix = ids[:, j]
            p[ix] += pts
            count[ix] += 1
    p /= count[:, None]
    return p, np.concatenate(faces)


def read(field, points):
    p = np.floor(points).astype(np.int32)
    i, j, k = p.T
    fix = np.ones(len(p), np.float32) * 72.0
    valid = (
        (i >= 0)
        & (i < field.shape[0] - 1)
        & (j >= 0)
        & (j < field.shape[1] - 1)
        & (k >= 0)
        & (k < field.shape[2] - 1)
    )
    r, q, t = (points[valid] - p[valid]).astype(np.float32).T
    i, j, k = i[valid], j[valid], k[valid]

    def layer(z):
        return (1 - q) * ((1 - r) * field[i, j, z] + r * field[i + 1, j, z]) + q * (
            (1 - r) * field[i, j + 1, z] + r * field[i + 1, j + 1, z]
        )

    fix[valid] = (1 - t) * layer(k) + t * layer(k + 1)
    return fix


def irradiance(field, p, step):
    normal = np.stack([read(field, p + v) - read(field, p - v) for v in np.eye(3, dtype=np.float32)], axis=1)
    normal /= np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 0.00001)
    ray = np.array([0.876, 0.584, 0.366], np.float32)
    norm = normal @ ray
    q = p + normal * 0.39
    total = np.zeros(len(p), np.float32)
    for i in [2, 5, 9, 14, 21, 30, 42, 56, 74, 96, 125, 166, 212]:
        fog = read(field, q + ray * (i / step))
        total += map01(fog, 3.0, -7.0) * (0.109 + 0.012 * i)
    thru = np.exp(-total)
    high = normal[:, 2]
    # A second diffuse layer softens the occlusion under overhangs.
    clear = np.zeros(len(p), np.float32)
    for i in [8, 17, 34, 63]:
        dist = read(field, p + np.array([0.133, 0, 0.98], np.float32) * (i / step))
        clear += map01(dist, -9, i * 0.608) * 0.25
    return np.stack([norm, thru, high, clear], axis=1)


def solve(layout, seed, step):
    field, origin = distance(description(layout, seed), step)
    p, f = surface(field)
    solar = irradiance(field, p, step)
    xyz = p * step + origin
    x, y, z = xyz.T
    # Warping the surface adds facets finer than the source lobes, in cloud-local coordinates.
    a = np.sin(0.15 * x + 0.07 * y + np.sin(0.18 * z))
    b = np.sin(0.173 * y + 0.354 * z - 0.161 * x)
    c = np.sin(0.349 * x + 0.088 * z)
    p = xyz + np.stack((a * b, c * a, b * c), axis=1) * min(1.15, step * 0.461)
    return p, f, solar


def mesh(name, xyz, faces):
    data = bpy.data.meshes.new(name)
    data.vertices.add(len(xyz))
    data.vertices.foreach_set("co", np.asarray(xyz, dtype=np.float32).ravel())
    data.loops.add(faces.size)
    data.loops.foreach_set("vertex_index", np.asarray(faces, dtype=np.int32).ravel())
    data.polygons.add(len(faces))
    data.polygons.foreach_set("loop_start", np.arange(len(faces), dtype=np.int32) * 4)
    data.polygons.foreach_set("use_smooth", np.ones(len(faces), bool))
    data.materials.append(M["Apricot sky"])
    data.update()
    return data


def cloud_material():
    g, ps = shader("Apricot sky", (0.989, 0.844, 0.736))
    v = g.node("ShaderNodeAttribute", attribute_name="Skylight").outputs["Color"]
    emission = g.node("ShaderNodeEmission", {0: v}).outputs[0]
    co = g.geom()
    v = g.node("ShaderNodeNewGeometry").outputs["Incoming"]
    alt = g.mul(g.node("ShaderNodeSeparateXYZ", {0: v}).outputs["Z"], -1.0)
    fluff = g.noise(g.vm("MULTIPLY", co, (0.418, 0.676, 2.488)), 0.014, 3, 0.526, 0.291)
    alpha = g.ramp01(g.add(alt, g.mul(fluff, 0.032)), 0.081, 0.138)
    tex = g.node("ShaderNodeBsdfTransparent").outputs[0]
    g.finish(g.node("ShaderNodeMixShader", {0: alpha, 1: tex, 2: emission}).outputs[0])
    M["Apricot sky"].cycles.emission_sampling = "NONE"


def bank(name, layout, seed, detail, scale, atmosphere):
    # The cache is just an iteration aid. It is never needed by the saved scene.
    stamp = int(Path(__file__).stat().st_mtime_ns)
    cache = Path(__file__).resolve().parents[1] / "drafts" / f"cloud-{name}-{detail}-{stamp}.npz"
    if cache.is_file():
        with np.load(cache) as npz:
            p, f, terms = npz["p"], npz["f"], npz["q"]
    else:
        step = [2.61, 1.654, 1.246][detail]
        p, f, terms = solve(layout, seed, step)
        cache.parent.mkdir(exist_ok=True, parents=True)
        np.savez(cache, p=p, f=f, q=terms)
    cx, cy, cz = p.T
    key, lit, up, clear = terms.T
    base = map01(cz, 78.0, 163.0)
    warmth = map01(cx, -250, 51.0) * 0.61 + 0.13
    glow = map01(key, -0.893, 0.97) * 0.485 + lit * 0.452 + clear * 0.327 + up * 0.122
    shadow = np.array([0.311, 0.267, 0.449], np.float32)
    bounce = np.array([1.743, 0.891, 0.694], np.float32)
    core = np.array([4.23, 2.24, 0.726], np.float32)
    t = map01(glow, 0.016, 1.114) * 0.846 + warmth * 0.215
    col = shadow + (bounce - shadow) * t[:, None] + (core - bounce) * map01(glow, 0.706, 1.31)[:, None]
    edge = map01(lit, 0.552, 0.989) * map01(key, -0.12, 0.762) * 0.933
    col += edge[:, None] * np.array([1.39, 0.76, 0.364], np.float32)
    low = np.array([1.451, 0.703, 0.532], np.float32)
    moisture = (base * 0.83 + 0.151) * atmosphere
    col = low + (col - low) * moisture[:, None]
    color = np.concatenate((col * SET.get("mistlight", 1.0), np.ones((len(col), 1), np.float32)), axis=1)
    data = mesh(name, p * scale, f)
    data.color_attributes.new("Skylight", "FLOAT_COLOR", "POINT").data.foreach_set("color", color.ravel())
    return data


def place(data, a, d, h=0, factor=1):
    k = radians(a)
    ob = link(bpy.data.objects.new(data.name, data), SKY)
    ob.location = (sin(k) * d, cos(k) * d, h)
    ob.rotation_euler.z = -k
    ob.scale = (factor,) * 3
    ob.visible_shadow = False
    ob.visible_diffuse = False
    ob.visible_volume_scatter = False
    return ob


def build():
    cloud_material()
    primary = [
        (-251, 39, 109, 91, 57, 35),
        (-184, 17, 145, 77, 58, 57),
        (-165, 24, 193, 62, 52, 67),
        (-139, 16, 234, 56, 48, 53),
        (-127, 29, 267, 48, 47, 47),
        (-92, 19, 254, 26, 28, 32),
        (-94, 18, 201, 56, 59, 44),
        (-80, 7, 146, 83, 54, 57),
        (-54, 19, 173, 45, 41, 38),
        (-33, 31, 143, 61, 31, 35),
        (32, 57, 117, 69, 48, 35),
        (26, 11, 102, 101, 54, 29),
        (-93, 18, 95, 152, 54, 38),
        (-23, -19, 119, 49, 49, 40),
        (134, 45, 94, 82, 45, 24),
        (170, 47, 121, 33, 37, 25),
        (203, 58, 97, 56, 44, 23),
        (-121, -16, 231, 34, 35, 34),
        (-149, -2, 262, 22, 31, 23),
        (-179, -38, 173, 37, 32, 38),
        (-223, -38, 153, 29, 31, 27),
        (-96, -28, 187, 33, 35, 39),
        (-121, -37, 155, 28, 35, 31),
        (-39, -15, 154, 28, 36, 29),
        (-58, -52, 119, 49, 29, 33),
        (-95, -37, 134, 42, 64, 41),
        (-158, -82, 118, 69, 35, 35),
        (-132, -97, 133, 26, 33, 29),
        (96, 34, 117, 31, 19, 19),
        (-155, -8, 218, 24, 29, 26),
        (-106, -11, 244, 14, 32, 29),
        (-99, 17, 275, 27, 31, 29),
    ]
    support = [
        (-48, 47, 96, 83, 36, 44),
        (-86, 42, 135, 37, 42, 38),
        (-28, 14, 136, 43, 36, 41),
        (34, 4, 112, 76, 59, 37),
        (90, 28, 88, 77, 34, 30),
        (-88, 0, 82, 108, 36, 32),
    ]
    n = SET["detail"]
    mass = bank("High anvils", primary, 604, n, 4.5, 1)
    place(mass, 0, 4500, -54, 0.998)
    bank2 = bank("Fair weather", support, 611, max(0, n - 1), 4.34, 0.919)
    for j, (a, d, h, s) in enumerate(
        [
            (-28, 4610, -125, 0.889),
            (-54, 4710, 45, 1.23),
            (-114, 3812, 40, 1),
            (-152, 3572, -63, 1.18),
            (129, 4628, 110, 1.51),
            (56, 4534, -36, 1.078),
            (22.3, 4326, -58, 0.819),
        ]
    ):
        place(bank2, a, d, h, s)
    for a, d, h, s in [(84, 4206, 9, 0.793), (175, 4451, -316, 1.14), (-83, 4622, -83, 1.165)]:
        place(mass, a, d, h, s)
