"""Five continuous camera moves and wind-driven secondary motion. No frame-change callbacks."""

from math import pi, tau, sin, cos, tan, atan2, radians
import numpy as np
import bpy
from mathutils import Vector as V
from atelier import SET, lerp, M, COLS
from harbor import CAMERAS, ANCHORS, STATUE, HULL, BRIDGE, SHIP, MAN, WATER, POINT, Z, anchor, attach
from light import camera

FPS = 24
SECTIONS = [
    (1, 108, "01  ·  Across the water"),
    (109, 204, "02  ·  Making for port"),
    (205, 288, "03  ·  The first watch"),
    (289, 360, "04  ·  Through the arch"),
    (361, 456, "05  ·  Homeward"),
]
LAST = SECTIONS[-1][1]


def path(t):
    speed = SET.get("speed", 3.644)
    dec = speed * tan(radians(SET.get("course", 15.5)))
    curve = 0.02379
    dx = -dec * t + curve * t * t
    return HULL + V((dx, speed * t, 0)), atan2(dec - 2 * curve * t, speed)


def viewpoint(number, u, t):
    # All shots are defined in metres and recomposed around real locations in the same scene.
    boat, _ = path(t)
    if number == 0:
        m = u + 0.411 * u * (1 - u) * (2 * u - 1)
        pos = V((-2.863 * m, 8.681 * m, 6.74 - 0.135 * sin(pi * m) + 0.031 * m))
        angle = -0.021 * m
        aim = pos + V((sin(angle), cos(angle), 0.024 * m))
        return pos, aim, lerp(37.1, 33.2, m), lerp(0.088, 0.066, m)
    if number == 1:
        angle = lerp(0.588, 0.272, u)
        distance = lerp(26.22, 24.83, u)
        pos = boat + V((-sin(angle) * distance, -cos(angle) * distance, lerp(2.263, 4.183, u)))
        aim = boat + V((-1.941 - 1.487 * u, 1.466, 6.712 - 0.675 * u))
        return pos, aim, lerp(28.3, 29.4, u), 0.0
    if number == 2:
        pos = V((10.38 + 25.62 * u, 135.71 + 9.7 * u - 3.1 * sin(pi * u), 14.4 + 39.94 * u))
        aim = STATUE + V((-5.4, -1.569, 20.63 + 14.59 * u))
        return pos, aim, lerp(29.31, 38.7, u), 0.0
    if number == 3:
        pos = V((-8.117 + 14.713 * u, 211.78 - 0.513 * u, 1.735 + 2.397 * u))
        aim = boat + V((4.86 - 5.188 * u, -1.95, 9.133 - 3.264 * u))
        return pos, aim, 25.9 - 2.45 * u, 0
    a = lerp(-0.292, -0.089, u)
    r = lerp(116.36, 161.41, u)
    pos = V((5.0 + r * sin(a), 181 - r * cos(a), lerp(32.0, 46.0, u)))
    aim = V((2.5, 182.7, lerp(22.56, 21.4, u)))
    return pos, aim, lerp(25.34, 30.723, u), 0.0


def cinema(scene):
    for index, (begin, end, title) in enumerate(SECTIONS):
        cam = camera("shot" + str(index + 1), (0, 0, 0), (0, 1, 0), 36.0)
        cam.name = title
        marker = scene.timeline_markers.new(title, frame=begin)
        marker.camera = cam
        for f in range(begin, end + 1):
            u = (f - begin) / (end - begin)
            p, target, lens, shift = viewpoint(index, u, (f - 1) / FPS)
            cam.location = p
            # A southbound camera can change Euler representation almost every
            # frame. Choose the equivalent angles closest to the preceding key,
            # including between frames when Cycles samples the shutter interval.
            rot = (target - p).to_track_quat("-Z", "Y")
            last = cam.rotation_euler.copy()
            euler = rot.to_euler("XYZ", last) if f > begin else rot.to_euler()
            if f > begin and max(abs(x - y) for x, y in zip(last, euler)) > 0.04:
                raise RuntimeError(f"Camera discontinuity at frame {f}")
            cam.rotation_euler = euler
            cam.data.lens = lens
            cam.data.shift_y = shift
            cam.keyframe_insert("location", frame=f)
            cam.keyframe_insert("rotation_euler", frame=f)
            cam.data.keyframe_insert("lens", frame=f)
            cam.data.keyframe_insert("shift_y", frame=f)
    scene.frame_start = 1
    scene.frame_end = LAST
    scene.frame_set(1)
    scene.camera = CAMERAS["shot1"]


def sync(frames=3):
    for k in range(1, LAST + frames, frames):
        yield k, (k - 1) / FPS


def transform(ob, fn, props=("rotation_euler",)):
    for k, t in sync():
        fn(t)
        for prop in props:
            ob.keyframe_insert(prop, frame=k)


def pulse(data, name, fn, freq):
    # Two orthogonal modes create a travelling disturbance. Both are zero on the poster.
    n = len(data.data.vertices)
    packed = np.empty(n * 3, np.float32)
    data.data.vertices.foreach_get("co", packed)
    xyz = packed.reshape(-1, 3)
    if data.data.shape_keys is None:
        data.shape_key_add(name="Basis")
    for j in range(2):
        key = data.shape_key_add(name=name + ("  /  A" if j == 0 else "  /  B"), from_mix=False)
        key.slider_min = -2.0
        key.slider_max = 2.0
        d = fn(xyz[:, 0], xyz[:, 1], xyz[:, 2], pi * 0.5 * j)
        pts = xyz + np.stack(d, axis=1)
        key.data.foreach_set("co", np.asarray(pts, dtype=np.float32).ravel())
        for k, t in sync():
            a = t * tau * freq + 0.118 * sin(4.238 * t)
            key.value = (cos(a) - 1.0) if j == 0 else sin(a)
            key.keyframe_insert("value", frame=k)
        key.value = 0.0


def wind(x, y, z, q):
    h = np.clip((1.431 - z) * 0.62 - x * 0.354, 0.0, 1.0) ** 1.43
    g = np.sin(9.84 * x + 4.133 * z - 2.76 * y + q) * h
    p = np.sin(9.84 * x + 4.133 * z - 2.76 * y + q + 0.914) * h
    return 0.033 * p, 0.086 * g, 0.052 * p


def plume(x, y, z, q):
    h = np.clip(np.hypot(x, y + 0.032) * 1.51, 0, 1) ** 1.6
    a = 11.72 * x + 6.864 * y + q
    return h * 0.012 * np.sin(a), h * 0.026 * np.sin(a + 0.63), h * 0.049 * np.sin(a)


def grass(x, y, z, q):
    a = x * 1.66 + y * 1.127 + q + 0.47 * np.sin(2.1 * y - 0.91 * x)
    g = z * 0.0
    return 0.031 * np.sin(a), 0.01 * np.sin(a + 0.85), g + 0.011 * np.sin(a + 0.76)


def luff(x, y, z, q):
    h = np.clip((9.38 - z) * 0.322, 0.0, 1.0) * np.clip((z - 2.481) * 0.391, 0.0, 1.0)
    a = 1.287 * x - y + 0.435 * z + q
    v = 0.061 * h * np.sin(a)
    return v * 0.65, v * 0.747, v * 0.132


def pennant(x, y, z, q):
    h = np.clip(-x * 0.474, 0, 1) ** 1.283
    a = 5.63 * x + q
    return h * 0.043 * np.sin(a + 0.12), h * 0.171 * np.sin(a), h * 0.129 * np.sin(a + 0.576)


def lift(x, y, z, q):
    a = 2.87 * x + 4.15 * y + 6.3 * z + q
    h = 0.125 * np.clip(z * 4.4, 0.0, 1.0)
    return 0.6 * h * np.sin(a), -0.76 * h * np.sin(a + 0.4), h * np.sin(a + 1.681)


def hoist(x, y, z, q):
    h = np.clip((z.max() - z) / 9.7, 0.0, 1.0) ** 1.6
    a = q + 0.88 * z + x * 0.719
    return h * 0.137 * np.sin(a + 0.88), h * 0.26 * np.sin(a), h * 0.092 * np.sin(a - 0.273)


def courier():
    head = ANCHORS["Gaze"]
    r = head.rotation_euler.copy()

    def turn(t):
        head.rotation_euler.x = r.x + radians(1.231 * sin(t * 1.622) + 2.543 * sin(t * 0.711))
        head.rotation_euler.z = r.z + radians(6.41 * sin(0.991 * t) - 4.668 * sin(0.49 * t))

    transform(head, turn)
    # Weight remains planted in the feet. Small shoulder and head motion suggests breathing.
    above = attach(anchor("Breath", MAN, (0, 0, 0)), ANCHORS["Courier"])

    def breathe(t):
        above.location.z = 0.00405 * sin(t * 1.843)
        above.rotation_euler.x = 0.00256 * sin(t * 1.117)

    transform(above, breathe, ("location", "rotation_euler"))
    for ob in list(COLS[MAN].objects):
        if ob.name.startswith("Cloak"):
            pulse(ob, "Broad fold", wind, 0.78)
        if ob.name.startswith("Plume"):
            pulse(ob, "Soft tip", plume, 1.389)
        if ob.name.startswith(("Gaze", "Cloak", "Folded hood", "Vambrace", "Surcoat")):
            ob.parent = above
    for ob in COLS[POINT].objects:
        if ob.name.startswith("Pathside"):
            shade = np.empty(len(ob.data.vertices), np.float32)
            ob.data.attributes["Tip"].data.foreach_get("value", shade)
            base = np.clip(shade - 0.076, 0.0, 1.0) ** 1.48

            def meadow(x, y, z, q):
                return tuple(a * base for a in grass(x, y, z, q))

            pulse(ob, "Sea breeze", meadow, 0.612)
        if ob.name.startswith("Buttercups"):
            pulse(ob, "Sway", lambda x, y, z, q: tuple(0.492 * a for a in grass(x, y, z, q)), 0.612)


def nautical():
    boat = ANCHORS["Northbound"]

    def roll(t):
        p, yaw = path(t)
        boat.location = p + Z * (0.044 * sin(3.081 * t) + 0.019 * sin(4.388 * t))
        boat.rotation_euler = (0.0111 * sin(t * 2.841), 0.0287 * sin(t * 1.828) + 0.0087 * sin(t * 3.56), yaw)

    transform(boat, roll, ("location", "rotation_euler"))
    for ob in COLS[SHIP].objects:
        if ob.name.startswith("Swelling canvas"):
            pulse(ob, "Draft", luff, 0.713)
        if ob.name.startswith("Swallowtail"):
            pulse(ob, "Flag", pennant, 1.421)
    for ob in COLS[WATER].objects:
        if ob.name.startswith("Spindrift"):
            pulse(ob, "Lift", lift, 1.921)
    for ob in COLS[BRIDGE].objects:
        if ob.name.startswith("Compass banner"):
            pulse(ob, "Free edge", hoist, 0.547)
    tree = M["Glass lagoon"].node_tree
    for node in tree.nodes:
        if node.label == "Surface current":
            socket = node.inputs[1]
            for k, t in sync(8):
                socket.default_value = (0.255 * t, -0.342 * t, 0.149 * t)
                socket.keyframe_insert("default_value", frame=k)
            break


def flight():
    for j in range(3):
        ob = ANCHORS["Trade wind " + str(j + 1)]
        r = ob.rotation_euler.copy()
        start = ob.location.copy()
        v = [(2.01, 6.241), (0.685, 6.623), (0.281, 7.31)][j]

        def glide(t):
            ob.location = start + V(
                (
                    v[0] * t - 0.019 * t * t,
                    v[1] * t + 1.224 * sin(0.681 * t),
                    0.554 * sin(t * 1.046) + t * 0.367,
                )
            )
            ob.rotation_euler.y = 0.475 * r.y + 0.525 * r.y * cos(t * 0.724) + radians(9.981 * sin(0.814 * t))
            ob.rotation_euler.z = r.z * 0.72 + r.z * 0.28 * cos(t * 0.667)
            ob.rotation_euler.x = 0.029 * sin(1.73 * t)

        transform(ob, glide, ("location", "rotation_euler"))
        for wing in ob.children:
            if not wing.name.startswith("Gull  /  primaries"):
                continue
            s = 1 if wing.data.vertices[0].co.x > 0 else -1
            base = wing.rotation_euler.y

            def flap(t):
                amt = (0.5 + 0.5 * sin(1.263 * t + 1.678 * j)) ** 4.6
                wing.rotation_euler.y = base + s * (
                    0.058 * sin(t * 2.961) + amt * 0.387 * sin(t * (12.715 - 0.54 * j))
                )

            transform(wing, flap)


def build(scene):
    courier()
    nautical()
    flight()
    cinema(scene)
    scene.frame_set(1)
    bpy.context.view_layer.update()
