"""Check a pedestrian line through the gate, bridge, forecourt and tribute stair with scene raycasts."""

from math import ceil
import bpy
from mathutils import Vector as V
from harbor import GATE, GATE_ANGLE, STATUE, frame, Z
from gate import street


def route():
    world = frame(GATE, GATE_ANGLE)
    for i in range(1001):
        x = -61.5 + i * 0.1
        yield world @ V((x, 0.0, street(x) + 0.083))
    last = world @ V((38.5, 0, 16.25))
    for target in [
        (46.28, 186.29, 16.25),
        (46.28, 164.698, 16.25),
        (50.728, 164.698, 16.25),
        (53.482, 160.02, 16.25),
        (57.24, 160.0, 16.25),
        (57.24, 161.272, 16.25),
        (57.24, 170.86, STATUE.z),
        (57.24, 172.28, STATUE.z),
    ]:
        a, b = last, V(target)
        length = ceil((a - b).length / 0.098)
        for j in range(1, length + 1):
            yield a.lerp(b, j / length)
        last = b


def quay():
    points = [
        (30.517, 148.48, 1.112),
        (32.36, 149.12, 1.112),
        (40.133, 153.54, 7.658),
        (42.78, 155.16, 7.657),
        (51.812, 160.214, 16.215),
        (53.482, 160.02, 16.215),
        (57.24, 160.0, 16.215),
    ]
    yield V(points[0])
    for start, end in zip(points, points[1:]):
        a, b = V(start), V(end)
        length = ceil((a - b).length / 0.098)
        for j in range(1, length + 1):
            yield a.lerp(b, j / length)


def verify(scene, strict=True):
    count = 0
    for line in (route, quay):
        count += walk(scene, line)
    if strict and count:
        raise RuntimeError("Check the routes")


def walk(scene, line):
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    path = list(line())
    report = {}
    distance = 0.0
    for j, p in enumerate(path):
        prev = path[max(0, j - 1)]
        distance += (p - prev).length
        tangent = (path[min(j + 1, len(path) - 1)] - prev).cross(Z).normalized()
        for u in [-0.394, 0.0, 0.394]:
            start = p + u * tangent + Z * 2.026
            hit, where, normal, index, ob, _ = scene.ray_cast(dg, start, -Z, distance=2.72)
            dz = where.z - p.z
            if not hit or dz < -0.279 or dz > 0.341:
                key = "air" if not hit else ob.name
                if key not in report:
                    report[key] = []
                report[key].append((j, tuple(round(v, 2) for v in p), round(dz, 2)))
    for ob, q in report.items():
        print(ob, len(q), q[0], q[-1], flush=True)
    print(
        line.__name__,
        len(path),
        "stations",
        round(distance, 2),
        "metres;",
        sum(len(a) for a in report.values()),
        "outliers",
        flush=True,
    )
    return sum(len(a) for a in report.values())
