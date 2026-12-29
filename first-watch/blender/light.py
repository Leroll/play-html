"""A physical sun, warm cloud bounce and procedural hemispheric sky."""

from math import sin, cos, radians
import bpy
from mathutils import Vector as V
from atelier import SET, link, Graph, Mesh, shader
from harbor import VIEW, CAMERAS, WALKER, HULL, STATUE, HERO_HEIGHT, Z, N, E


def camera(key, loc, aim, lens, shift=0):
    data = bpy.data.cameras.new(key + "  /  " + str(round(lens, 1)) + " mm")
    cam = link(bpy.data.objects.new(key, data), VIEW)
    cam.location = V(loc)
    cam.rotation_euler = (V(aim) - V(loc)).to_track_quat("-Z", "Y").to_euler()
    data.sensor_width = 36
    data.lens = lens
    data.shift_y = shift
    data.clip_start = 0.04
    data.clip_end = 19000
    data.passepartout_alpha = 1
    CAMERAS[key] = cam
    return cam


def sun(name, energy, color, axis, diameter, gloss=True, light=True):
    lamp = bpy.data.lights.new(name, "SUN")
    lamp.energy = energy
    lamp.angle = radians(diameter)
    lamp.color = color
    ob = link(bpy.data.objects.new(name, lamp), VIEW)
    ob.visible_glossy = gloss
    ob.visible_diffuse = light
    ob.visible_transmission = light
    ob.visible_volume_scatter = light
    ob.location = V(axis) * 28
    ob.rotation_euler = V(axis).to_track_quat("Z", "Y").to_euler()


def rig(s):
    pos = V((SET.get("x", 0), SET.get("y", 0), SET.get("z", 6.74)))
    yaw = radians(SET.get("yaw", 0))
    tilt = radians(SET.get("tilt", 0))
    s.camera = camera(
        "coast",
        pos,
        pos + V((sin(yaw) * cos(tilt), cos(yaw) * cos(tilt), sin(tilt))),
        SET.get("lens", 37.1),
        SET.get("shift", 0.088),
    )
    camera("water", (-6, 73, 1.72), (9, 180, 22), 28)
    camera("reef", (117, 303, 39), (6, 177, 23), 31)
    camera("port", (-57, 136, 21), (15, 173, 27), 32)
    camera("high", (-71, 28, 86), (4, 183, 16), 30)
    camera("town", (-6, 327, 49), (-65, 198, 24.8), 36)
    camera("court", (-108, 125, 35), (-63, 196, 27), 28)
    camera("terrace", (-42, 155, 94), (-64, 193, 18), 31)
    camera("bridge", (-23, 184.88, 21.7), (32, 187, 31), 26)
    camera("pier", (22, 142.67, 31), (46, 158, 12.67), 30)
    camera("foothold", (33, 149.6, 2.96), (49, 158.73, 15.0), 19.51)
    camera("apron", (34, 149, 37), (51, 172, 16), 39)
    camera("entrance", (-26, 174, 33), (-51, 190, 18), 33)
    camera("parade", (30.8, 186.92, 21.725), (50, 186, 17.9), 25)
    camera("west", (-20, 189, 21.39), (-56, 190, 25.7), 25)
    camera("arch", (4, 141, 3.8), (6, 187, 9.15), 25)
    h = STATUE + Z * 1.797 * HERO_HEIGHT + N * 1.23 - E * 1.71
    for deg in (0, 55, 90, 125, 180, 250, 310):
        a = radians(deg + 18.56)
        aim = STATUE + Z * 0.975 * HERO_HEIGHT
        unit = V((-sin(a), -cos(a), 0))
        camera("colossus" + str(deg), aim + unit * 93.7 - Z * 7, aim, 34)
        camera("face" + str(deg), h + unit * 25.4 - Z * 1.26, h, 43)
    camera("hilt", (29, 154, 55.8), (50.57, 175.5, 50.2), 68)
    camera("hand", (-3, 166, 55), (49.314, 175.0, 49.4), 115)
    camera("portrait", (20, 142, 39), (56, 180, 56.84), 43)
    camera("monument", (22, 98, 4), (61, 181, 39.2), 33)
    camera("landing", (23, 137, 3.03), STATUE + Z * 27.84, 23)
    camera("boat", HULL + V((-14.5, -24, 3.96)), HULL + V((0, 0, 5.45)), 34)
    camera("bow", HULL + V((-21.5, 14, 5.64)), HULL + V((0, 0, 5.69)), 34)
    camera("stern", HULL + V((21.3, -20, 3.59)), HULL + V((0, 0, 5.58)), 35)
    camera("reverse", HULL + V((16.3, 19.5, 4.35)), HULL + V((0, 0, 5.51)), 33)
    for deg in (0, 5, 35, 60, 90, 135, 180, 225, 270, 315):
        t = radians(deg + 16)
        c = WALKER + V((sin(t) * 5, -cos(t) * 5, 1.28))
        camera("hero" + str(deg), c, WALKER + V((-0.257, -0.13, 1.017)), 39.15)
    camera("visor", WALKER + V((1.12, 1.92, 1.47)), WALKER + V((0, 0, 1.57)), 54)
    azi = radians(SET.get("az", 1.93))
    alt = radians(SET.get("alt", 1.82))
    ray = V((sin(azi) * cos(alt), cos(azi) * cos(alt), sin(alt)))
    sun("Peach sun", SET.get("sun", 6.72), (1, 0.594, 0.269), ray, SET.get("spread", 1.68), False)
    sun("Sun glitter", SET.get("glit", 0.757), (1, 0.427, 0.107), ray, SET.get("beam", 1.32), True, False)
    sun(
        "Apricot on the stone",
        SET.get("side", 1.49),
        (1, 0.748, 0.508),
        (1, -0.374, 0.445),
        SET.get("angle", 7.5),
    )
    sun("Southern rim", SET.get("rim", 6.29), (1, 0.647, 0.279), (0.986, 0.8, 0.435), 3.1, False)
    lamp = bpy.data.lights.new("Cloud bounce  /  western sky", "AREA")
    lamp.shape = "DISK"
    lamp.size = SET.get("bounce_size", 12.2)
    lamp.energy = SET.get("bounce", 55580)
    lamp.color = (1, 0.662, 0.359)
    highlight = link(bpy.data.objects.new(lamp.name, lamp), VIEW)
    highlight.location = V((26.6, 194.64, 89.1))
    highlight.rotation_euler = (highlight.location - STATUE - Z * 29).to_track_quat("Z", "Y").to_euler()

    def kicker(label, energy, locus, destination, size, color=(1, 0.687, 0.27)):
        light = bpy.data.lights.new(label, "AREA")
        light.energy = energy
        light.size = size
        light.shape = "DISK"
        light.color = color
        ob = link(bpy.data.objects.new(label, light), VIEW)
        ob.location = V(locus)
        ob.rotation_euler = (ob.location - V(destination)).to_track_quat("Z", "Y").to_euler()

    kicker("Edge of dusk", SET.get("edge", 493), (-1.67, 15.96, 8.429), WALKER + Z, 1.63)
    kicker("Enamel bounce", SET.get("arm", 17.7), (-6.5, 9.494, 8.52), WALKER + Z * 1.4, 2.7, (0.471, 0.613, 1))
    kicker("Sunlit tips", SET.get("tips", 732), (-1.24, 15.06, 13.91), (-5.9, 13.08, 10.811), 2.7)
    kicker("Shaft above the court", SET.get("court_light", 18200), (-30, 173, 51), (-65, 173, 29), 13.25)
    kicker("Stone in the westering sun", SET.get("chisel", 4457), (24, 174, 54), STATUE + Z * 24, 9.8)
    w = bpy.data.worlds.new("High tide  /  Clear sky")
    s.world = w
    w.use_nodes = True
    g = Graph(w.node_tree)
    v = g.node("ShaderNodeTexCoord").outputs["Generated"]
    z = g.node("ShaderNodeSeparateXYZ", {0: v}).outputs[2]
    d = g.vm("DISTANCE", v, tuple(ray))
    sky = g.ramp(
        z,
        [
            (0, (1.264, 0.814, 0.566)),
            (0.034, (1.596, 0.626, 0.327)),
            (0.081, (0.994, 0.517, 0.475)),
            (0.147, (0.293, 0.421, 0.897)),
            (0.245, (0.136, 0.291, 0.868)),
            (0.35, (0.084, 0.184, 0.671)),
            (0.85, (0.029, 0.118, 0.341)),
        ],
        "B_SPLINE",
    )
    warmth = g.math("POWER", g.ramp01(d, 0.312, 0.002), 2.787)
    sky = g.mix(sky, (2.19, 0.943, 0.302), g.mul(warmth, 0.687))
    corona = g.math("POWER", g.ramp01(d, 0.108, 0.003), 3.52)
    sky = g.mix(sky, (3.37, 1.384, 0.225), corona, "ADD")
    disc = g.ramp01(d, 0.0118, 0.01094)
    sky = g.mix(sky, (13, 7.1, 1.821), disc, "ADD")
    lp = g.node("ShaderNodeLightPath")
    fill = g.vm(
        "SCALE",
        g.mix((0.272, 0.184, 0.197), (0.336, 0.481, 0.971), g.ramp01(z, -0.6, 0.72)),
        SET.get("fill", 0.635),
    )
    col = g.mix(fill, sky, g.math("MAXIMUM", lp.outputs["Is Camera Ray"], lp.outputs["Is Glossy Ray"]))
    node = g.node("ShaderNodeBackground", {0: col, 1: 1.0})
    g.arrange(g.node("ShaderNodeOutputWorld", {0: node.outputs[0]}))
    if SET.get("air", 0.000398):
        g, _ = shader("Salt air")
        co = g.geom()
        z = g.node("ShaderNodeSeparateXYZ", {0: co}).outputs[2]
        low = g.ramp01(z, 96, -5)
        density = g.mul(SET.get("air", 0.000398), g.mul(low, low))
        vol = g.node(
            "ShaderNodeVolumeScatter", {"Color": (0.611, 0.637, 0.92), "Density": density, "Anisotropy": 0.22}
        )
        g.finish(None, vol.outputs[0])
        fog = Mesh("Sea haze", VIEW)
        fog.box((0, 88, 51), (1000, 960, 110), "Salt air")
        fog.commit().display_type = "WIRE"


def finish(scene):
    cs = scene.view_settings
    cs.view_transform = "AgX"
    cs.look = "AgX - Medium High Contrast"
    cs.exposure = SET.get("ev", 0.05)
    group = bpy.data.node_groups.new("First Watch  /  Sunshine", "CompositorNodeTree")
    group.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    scene.compositing_node_group = group
    g = Graph(group)
    im = g.node("CompositorNodeRLayers").outputs["Image"]
    glow = g.node(
        "CompositorNodeGlare",
        {
            "Image": im,
            "Type": "Fog Glow",
            "Quality": "High",
            "Threshold": 1.85,
            "Strength": SET.get("bloom", 0.216),
            "Size": 0.344,
        },
    )
    frame = glow.outputs["Image"]
    xy = g.node("CompositorNodeImageCoordinates", {0: im}).outputs["Normalized"]
    radius = g.vm("DISTANCE", xy, (0.495, 0.55, 0.0))
    vig = g.math("SUBTRACT", 1.028, g.mul(SET.get("vig", 0.63), g.math("POWER", radius, 2.6)))
    frame = g.vm("SCALE", frame, vig)
    frame = g.node("CompositorNodeHueSat", {"Image": frame, "Saturation": SET.get("sat", 1.157)}).outputs[0]
    g.arrange(g.node("NodeGroupOutput", {0: frame}))
