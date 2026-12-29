"""Common dimensions, nautical heraldry, pigments and scene anchors. One unit is one metre."""

import bpy
from math import pi, cos, sin, radians
from mathutils import Vector as V, Matrix
from atelier import SET, M, link, shader, connect

VIEW = "01  ·  Lenses and lights"
LAND = "02  ·  Limestone coast"
CITY = "03  ·  The hill town"
BRIDGE = "04  ·  High bridge"
MONUMENT = "05  ·  The first watch"
SHIP = "06  ·  The returning boat"
MAN = "07  ·  The courier"
POINT = "08  ·  Cliff path"
GREEN = "09  ·  Sea pines"
WATER = "10  ·  Sound"
SKY = "11  ·  Trade winds"
CAMERAS = {}
ANCHORS = {}
SURF = []
TREES = []
# +Y leads from the grass terrace to the open sea.
GATE = V((6.28, 188.0, 0.0))
GATE_ANGLE = radians(-2.5)
WEST = V((-22.14, -6.778, 0.0))
STATUE = V((60.74, 180.2, 23.35))
HERO_HEIGHT = 22.39
WALKER = V((-4.04, 12.476, 5.40))
HULL = V((11.64, 138.0, 0.0))
Z = V((0, 0, 1))
E = V((1, 0, 0))
N = V((0, 1, 0))


def frame(p, yaw=0):
    return Matrix.Translation(p) @ Matrix.Rotation(yaw, 4, "Z")


def rgb(code):
    code = code.lstrip("#")

    def convert(u):
        return u / 12.92 if u <= 0.04045 else ((u + 0.055) / 1.055) ** 2.4

    return tuple(convert(int(code[i : i + 2], 16) / 255) for i in (0, 2, 4))


def pigment(name, code, second=None, scale=1, rough=0.75, metal=0, silk=0, glow=0, trans=0, bump=0, grain=3.0):
    color = rgb(code)
    g, ps = shader(name, color, rough, metal, **{"Sheen Weight": silk})
    if second:
        # Object-space brush variation travels with cloth and wood.
        co = g.node("ShaderNodeTexCoord").outputs["Object"]
        q = g.noise(co, scale, 3.1, 0.57, 0.24)
        color = g.mix(color, rgb(second), g.ramp01(q, 0.256, 0.738))
        connect(g.nt, ps.inputs["Base Color"], color)
    if bump:
        f = g.noise(g.node("ShaderNodeTexCoord").outputs["Object"], grain, 2.1, 0.52)
        connect(g.nt, ps.inputs["Normal"], g.bump(f, 0.23, bump))
    if glow:
        connect(g.nt, ps.inputs["Emission Color"], color)
        ps.inputs["Emission Strength"].default_value = glow
        M[name].cycles.emission_sampling = "NONE"
    surf = ps.outputs[0]
    if trans:
        other = g.node("ShaderNodeBsdfTranslucent", {0: color}).outputs[0]
        surf = g.node("ShaderNodeMixShader", {0: trans, 1: surf, 2: other}).outputs[0]
    g.finish(surf)
    return M[name]


def anchor(key, col, location, turn=0):
    node = link(bpy.data.objects.new(key, None), col)
    node.location = location
    node.rotation_euler.z = turn
    node.empty_display_size = 0.25
    ANCHORS[key] = node
    return node


def attach(ob, node):
    if ob:
        ob.parent = node
    return ob


def star(m, project, rx, ry, mat="Gilt", edge=None, offset=0):
    # Alternating short and long compass points, inlaid into the parameterized cloth.
    for i in range(16):
        a, b = i * pi / 8 + offset, (i + 1) * pi / 8 + offset

        def point(j, t):
            r = (1, 0.228, 0.724, 0.228)[j % 4]
            return (cos(t) * r * rx, sin(t) * r * ry)

        x0, y0 = point(i, a)
        x1, y1 = point(i + 1, b)

        def row(t, w):
            return project(t * ((1 - w) * x0 + w * x1), t * ((1 - w) * y0 + w * y1))

        n = 23
        m.grid(
            [[row(max(k, 0.0001) / n, v / 3) for v in range(4)] for k in range(n + 1)],
            mat if i % 2 or not edge else edge,
            True,
            False,
            True,
        )


def prepare():
    CAMERAS.clear()
    ANCHORS.clear()
    SURF.clear()
    TREES.clear()
    WALKER.xyz = V((SET.get("mx", -4.04), SET.get("my", 12.476), 5.40))
    HULL.xyz = V((SET.get("boatx", 11.64), SET.get("boaty", 138), 0.0))
    for n, a, b, s in [
        ("Lime", "e3c49b", "f9e2b7", 0.585),
        ("Cream", "f0d1a8", "ffedc4", 0.75),
        ("Stone", "c8a47c", "edca98", 0.62),
        ("Sunbleach", "e4cbab", "f8ecd7", 0.52),
        ("Buff", "b58e6f", "d4ae82", 0.54),
        ("Moulding", "f5d09d", "fff1cf", 0.82),
        ("Ochre", "c28457", "ecb27d", 0.79),
        ("Apricot", "df986b", "f8bd80", 0.75),
        ("Red clay", "903927", "d2532f", 1.1),
        ("Sienna", "a63c24", "e2612c", 0.96),
        ("Tile light", "da572b", "f78741", 0.89),
        ("Timber", "422b29", "744438", 1.26),
        ("Oak", "67382b", "985138", 0.8),
        ("Wood light", "a85836", "ca8248", 0.84),
    ]:
        pigment(n, a, b, s, bump=0.021, grain=2.4)
    pigment("Red", "ac0c22", "ec261e", 0.705, rough=0.62, silk=0.09, glow=0.11, trans=0.132)
    pigment("Ink", "1a2234", "302c36", 2.5)
    pigment("Gilt", "ffd468", "eb9632", 1.62, 0.296, 0.62, glow=0.152)
    pigment("Brass", "bb6827", "edb34e", 2, 0.371, 0.68, glow=0.04)
    pigment("Dark bronze", "4b3021", "90592f", 1.44, 0.41, 0.56)
    pigment("Iron", "202737", "383544", 0.61, 0.38, 0.51)
    pigment("Window", "33232a", "453333", 1.86)
    pigment("Glass", "213647", "375461", 1.13, 0.3, 0.21)
    pigment("Lamp", "ffbb5b", glow=3.4)
    pigment("Green door", "235056", "336665", 0.72)
    pigment("Terrace", "a78466", "dbaf81", 0.36, bump=0.05, grain=1.9)
