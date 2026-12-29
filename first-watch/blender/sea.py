"""The sound: low swells, a pale shelf, and foam just where hull and rock touch water."""

from math import sin, cos, radians
from random import Random
import numpy as np
from atelier import Mesh, SET, connect, shader, array_grid, M
from harbor import WATER, SURF, HULL, rgb, pigment, ANCHORS
from tide import setup


def axis(a, b, h):
    rim = np.geomspace(h, 6600, 186).astype(np.float32)
    return np.r_[a - rim[::-1], np.linspace(a, b, round((b - a) / h) + 1, dtype=np.float32), b + rim]


def field(obj, key, values):
    a = obj.data.attributes.new(key, "FLOAT", "POINT")
    a.data.foreach_set("value", np.ascontiguousarray(values, dtype=np.float32).ravel())


def sat(x):
    return np.clip(x, 0, 1)


def surf(x, y):
    coast = np.zeros((len(y), len(x)), np.float32)
    shelf = np.zeros_like(coast)
    for px, py, a, b in SURF:
        i, j = np.searchsorted(x, [px - a - 8, px + a + 8])
        bottom, k = np.searchsorted(y, [py - b - 8, py + b + 8])
        if i >= j or bottom >= k:
            continue
        sl = np.s_[bottom:k, i:j]
        d = (np.hypot((x[i:j][None, :] - px) / a, (y[bottom:k][:, None] - py) / b) - 1) * min(a, b)
        coast[sl] = np.maximum(coast[sl], sat(1.0 - d * 0.49))
        shelf[sl] = np.maximum(shelf[sl], sat(1.0 - d / 7.7))
    return coast, shelf


def height(x, y):
    return SET.get("swell", 1) * (
        0.039 * np.sin(0.308 * x + 1.126 * y + 0.44 * np.sin(0.807 * x + 0.316 * y))
        + 0.024 * np.sin(0.337 * x - 0.624 * y + 1.48)
        + 0.013 * np.sin(1.3 * x + 3.753 * y + 0.681 * np.cos(0.76 * x))
        + 0.008 * np.sin(2.6 * x - 4.16 * y)
        + 0.011 * np.sin(0.776 * x - 2.214 * y)
    )


def material():
    g, ps = shader("Glass lagoon", rgb("087d81"), SET.get("water", 0.084), 0, IOR=1.338)
    co = g.geom()

    def read(k):
        return g.node("ShaderNodeAttribute", attribute_name=k).outputs["Fac"]

    salt = read("Salt")
    shelf = read("Shelf")
    moving = read("Wash")
    x, y, _ = g.node("ShaderNodeSeparateXYZ", {0: co}).outputs
    patch = g.noise(co, 0.046, 2.4, 0.46, 0.32)
    drift = g.node(
        "ShaderNodeVectorMath", {0: co, 1: (0.0, 0.0, 0.0)}, operation="ADD", label="Surface current"
    ).outputs["Vector"]
    stretched = g.vm("MULTIPLY", drift, (1.0, 2.91, 1.2))
    longer = g.vm("MULTIPLY", drift, (0.77, 2.22, 1.5))
    breeze = g.noise(longer, 0.79, 3, 0.51, 0.62)
    fine = g.noise(stretched, 2.12, 2.31, 0.53, 0.59)
    normal = g.bump(breeze, 0.49, SET.get("ripple", 0.144))
    normal = g.bump(fine, 0.28, 0.039, normal)
    connect(g.nt, ps.inputs["Normal"], normal)
    deep = g.mix(rgb("024455"), rgb("056771"), g.ramp01(patch, 0.28, 0.74))
    shallow = g.mix(rgb("008575"), rgb("1ec798"), g.ramp01(patch, 0.293, 0.653))
    base = g.mix(deep, shallow, shelf)
    ico = g.vm("ADD", g.vm("SCALE", co, 1.13), g.vm("SCALE", (0.511, 1.42, 0.67), breeze))
    cells = g.node("ShaderNodeTexVoronoi", {"Vector": ico, "Scale": 0.373}, feature="DISTANCE_TO_EDGE").outputs[
        "Distance"
    ]
    gleam = g.mul(g.ramp01(cells, 0.091, 0.002), g.mul(shelf, g.ramp01(fine, 0.37, 0.67)))
    base = g.mix(base, rgb("6cedbb"), g.mul(gleam, 0.24))
    connect(g.nt, ps.inputs["Base Color"], g.vm("SCALE", base, SET.get("albedo", 0.254)))
    connect(g.nt, ps.inputs["Emission Color"], base)
    ps.inputs["Emission Strength"].default_value = SET.get("teal", 0.115)
    M["Glass lagoon"].cycles.emission_sampling = "NONE"
    long = g.ramp01(y, 190, 880)
    connect(g.nt, ps.inputs["Roughness"], g.mix(SET.get("water", 0.084), 0.29, long))
    white = g.node(
        "ShaderNodeBsdfDiffuse",
        {"Color": (0.799, 0.939, 0.885), "Normal": g.bump(fine, 0.36, 0.083), "Roughness": 0.71},
    )
    swish = g.add(g.mul(breeze, 0.55), g.mul(fine, 0.45))
    ragged = g.add(g.mul(g.add(swish, -0.51), 1.326), g.mul(g.add(patch, -0.50), 0.462))
    outline = g.ramp01(g.add(salt, ragged), 0.719, 1.04)
    lace = g.mul(g.ramp01(g.add(salt, ragged), 0.43, 0.95), g.ramp01(cells, 0.083, 0))
    breakup = g.noise(drift, 0.636, 2, 0.541, 0.249)
    rim = g.math("MAXIMUM", outline, g.mul(lace, 0.94))
    rim = g.mul(rim, g.mix(0.107, 0.91, g.ramp01(g.add(breakup, g.mul(fine, 0.31)), 0.53, 0.784)))
    mist = g.ramp01(g.add(moving, g.mul(ragged, 1.88)), 0.363, 0.901)
    mist = g.mul(mist, g.ramp01(moving, 0.054, 0.31))
    blend = g.math("MAXIMUM", rim, mist)
    # Light dispersed inside clear, shallow water retains the lagoon's colour at a grazing angle.
    tint = g.mix(rgb("004c65"), rgb("04a795"), shelf)
    tint = g.mix(base, tint, 0.411)
    emerald = g.node("ShaderNodeEmission", {0: tint, 1: SET.get("lagoon", 1.083)})
    amount = g.mix(SET.get("undertow", 0.627), 0.147, g.ramp01(y, 129, 207))
    subsurface = g.node("ShaderNodeMixShader", {0: amount, 1: ps.outputs[0], 2: emerald.outputs[0]})
    frosted = g.node("ShaderNodeEmission", {0: (0.81, 0.913, 1.0), 1: 0.775})
    whitewater = g.node("ShaderNodeAddShader", {0: white.outputs[0], 1: frosted.outputs[0]})
    foam = g.node("ShaderNodeMixShader", {0: blend, 1: subsurface.outputs[0], 2: whitewater.outputs[0]})
    g.finish(foam.outputs[0])


def build():
    material()
    h = [0.342, 0.201, 0.128][SET["detail"]]
    a, b = axis(-109, 137, h), axis(-43, 273, h)
    coast, shelf = surf(a, b)
    x, y = np.meshgrid(a, b)
    z = np.zeros_like(x)
    shoal = sat((58 - np.hypot(x * 0.93, y + 0.918)) / 34)
    shelf = np.maximum(shelf * 0.724, shoal)
    ob = array_grid("Ripple field  /  all bearings", WATER, x, y, z, "Glass lagoon")
    field(ob, "Salt", coast)
    setup(ob)
    field(ob, "Shelf", shelf)
    if "Northbound" not in ANCHORS:
        return
    pigment("Wake beads", "dff9ec", glow=0.34, rough=0.45)
    m = Mesh("Spindrift", WATER)
    a = radians(SET.get("course", 15.5))
    rng = Random(293)
    for _ in range([244, 634, 1235][SET["detail"]]):
        t = rng.uniform(-5.2, 7)
        u = rng.choice([-1, 1]) * (1.96 * max(0, 1 - (t / 5.61) ** 2) ** 0.627 + 0.64 * rng.random())
        if t > -0.33:
            u += rng.choice([-1, 1]) * 0.147 * t
        x = HULL.x + u * cos(a) + t * sin(a)
        y = HULL.y + u * sin(a) - t * cos(a)
        z = height(x, y) + rng.uniform(0.05, 0.1) + rng.random() ** 3 * (0.57 if t < -2.5 else 0.23)
        r = 0.011 + 0.044 * rng.random() ** 2
        m.ellipsoid((x, y, z), (r, r * 0.81, r * 1.27), "Wake beads", 5, 3)
    spray = m.commit()
    boat = ANCHORS["Northbound"]
    spray.data.transform(boat.matrix_basis.inverted())
    spray.parent = boat
