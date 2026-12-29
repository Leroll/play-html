"""Time-dependent sea built with native Geometry Nodes, also usable after saving without Python."""

from math import hypot, sqrt
import bpy
from atelier import Graph, SET
from harbor import ANCHORS


def ordered(nt, output):
    cost = {}

    def level(node):
        if node not in cost:
            cost[node] = 1 + max([level(link.from_node) for pin in node.inputs for link in pin.links] or [0])
        return cost[node]

    count = level(output)
    grid = {}
    for node, d in sorted(cost.items(), key=lambda q: -q[1]):
        node.location = ((d - count) * 221, grid.get(d, 441))
        grid[d] = node.location.y - (436 if node.type in {"OBJECT_INFO", "STORE_NAMED_ATTRIBUTE"} else 298)


def setup(ob):
    nt = bpy.data.node_groups.new("Lagoon  /  swell, hull and wake", "GeometryNodeTree")
    nt.interface.new_socket(name="Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    nt.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    mod = ob.modifiers.new("Sea state  /  follows Northbound", "NODES")
    mod.node_group = nt
    g = Graph(nt)
    src = g.node("NodeGroupInput").outputs[0]
    p = g.node("GeometryNodeInputPosition").outputs["Position"]
    x, y, _ = g.node("ShaderNodeSeparateXYZ", {0: p}).outputs
    seconds = g.mul(g.add(g.node("GeometryNodeInputSceneTime").outputs["Frame"], -1.0), 1 / 24.0)
    add, mul, op = g.add, g.mul, g.math

    def wave(kx, ky, amplitude, phase):
        # Airy wave dispersion for deep water. The offset is zero at the poster frame.
        omega = sqrt(9.81 * hypot(kx, ky))
        angle = add(add(mul(kx, x), mul(ky, y)), phase)
        return mul(amplitude, op("SINE", add(angle, mul(seconds, omega))))

    swell = g.node("ShaderNodeValue", label="Swell height").outputs[0]
    swell.default_value = SET.get("swell", 1.0)
    w1 = wave(0.308, 1.126, 0.039, mul(0.44, op("SINE", add(mul(0.807, x), mul(0.316, y)))))
    w2 = wave(0.337, -0.624, 0.024, 1.48)
    w3 = wave(1.3, 3.753, 0.013, mul(0.681, op("COSINE", mul(0.76, x))))
    w4 = wave(2.6, -4.16, 0.008, 0)
    w5 = wave(0.776, -2.214, 0.011, 0)
    sea = mul(add(add(w1, w2), add(w3, add(w4, w5))), swell)
    coast = g.ramp01(g.vm("DISTANCE", p, (0.0, 128.0, 0)), 520, 214)
    if "Northbound" in ANCHORS:
        info = g.node(
            "GeometryNodeObjectInfo",
            {"Object": ANCHORS["Northbound"]},
            label="The keel",
            transform_space="RELATIVE",
        )
        delta = g.vm("MULTIPLY", g.vm("SUBTRACT", p, info.outputs["Location"]), (1, 1, 0))

        def relative(v):
            axis = g.node(
                "FunctionNodeRotateVector", {"Vector": v, "Rotation": info.outputs["Rotation"]}
            ).outputs[0]
            return g.vm("DOT_PRODUCT", delta, axis)

        start = relative((1, 0, 0))
        t = relative((0, -1, 0))
        wash, displace = trailing_wake(g, start, t)
        sea = add(sea, displace)
        src = g.node(
            "GeometryNodeStoreNamedAttribute",
            {"Geometry": src, "Name": "Wash", "Value": wash},
            data_type="FLOAT",
            domain="POINT",
        ).outputs["Geometry"]
    offset = g.node("ShaderNodeCombineXYZ", {2: mul(sea, coast)}).outputs[0]
    sheet = g.node("GeometryNodeSetPosition", {"Geometry": src, "Offset": offset}).outputs["Geometry"]
    output = g.node("NodeGroupOutput", {0: sheet})
    ordered(nt, output)


def trailing_wake(g, u, t):
    add, mul, op = g.add, g.mul, g.math

    def square(a):
        return mul(a, a)

    def scale(a, b):
        return op("DIVIDE", a, b)

    def minus(a, b):
        return op("SUBTRACT", a, b)

    def pos(a):
        return op("MAXIMUM", 0.0, a)

    def gauss(f):
        return op("EXPONENT", mul(-1.0, square(f)))

    def smaller(a, b):
        return op("MINIMUM", a, b)

    def larger(a, b):
        return op("MAXIMUM", a, b)

    # A pair of diverging crests, a bow wave and a shorter strip of aerated water.
    u = minus(u, mul(0.00277, square(pos(add(t, -1)))))
    start = g.ramp01(t, -5.1, -1.55)
    curve = mul(2.016, op("POWER", pos(minus(1, square(mul(t, 1 / 5.67)))), 0.65))
    v = op("ABSOLUTE", u)
    along = mul(g.ramp01(t, -5.4, -3.69), g.ramp01(t, 5.41, 2.96))
    hull = mul(along, g.ramp01(minus(add(curve, 1.31), v), 0, 0.86))
    keel = pos(add(t, 5.04))
    k = minus(minus(add(v, -0.83), mul(0.538, start)), mul(0.206, keel))
    limit = mul(start, g.ramp01(t, 58, 7))
    width = add(0.382, mul(0.0137, keel))
    edge = gauss(scale(k, width))
    stripe = mul(0.816, gauss(scale(add(k, mul(1.33, width)), add(0.51, mul(0.44, width)))))
    blend = mul(g.ramp01(t, 1, 7), op("EXPONENT", mul(-0.088, pos(t))))
    froth = mul(blend, g.ramp01(scale(add(v, -1.0), add(2, mul(0.077, keel))), 1, 0))
    turbulent = larger(larger(hull, mul(mul(edge, limit), 1.331)), larger(mul(stripe, limit), mul(froth, 1.53)))
    return turbulent, add(mul(mul(edge, limit), 0.096), mul(hull, 0.074))
