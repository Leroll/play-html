"""Inspect a saved First Watch .blend without executing any code embedded in it. Never save changes."""

from pathlib import Path
import argparse
from math import degrees
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True


def require(ok, context):
    if not ok:
        raise RuntimeError(context)


def vertices(ob, matrix):
    data = np.empty(len(ob.data.vertices) * 3, dtype=np.float32)
    ob.data.vertices.foreach_get("co", data)
    m = np.asarray(matrix, dtype=np.float32)
    return data.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]


def report(scene):
    require(bpy.app.background and bpy.data.filepath, "Open the .blend with blender -b first")
    require("First Watch" in scene.name, "Not a First Watch project")
    require(not bpy.data.libraries, "Unexpected external link")
    images = [img.name for img in bpy.data.images if img.source in {"FILE", "MOVIE", "SEQUENCE", "TILED"}]
    require(not images, f"Unexpected images {images}")
    require(
        not bpy.data.movieclips and not bpy.data.cache_files and not bpy.data.sounds, "External media present"
    )
    require(not any(t.use_module for t in bpy.data.texts), "An embedded script is set to autorun")
    require(not bpy.utils.blend_paths(absolute=True, packed=False), "The scene references outside assets")
    require(
        (scene.frame_start, scene.frame_end, scene.render.fps) == (1, 456, 24), "Timeline length or fps changed"
    )
    require(
        scene.frame_current == 1 and scene.camera.name.startswith("01"), "The opening composition is not active"
    )
    print(
        "Build",
        bpy.app.version_string,
        "objects",
        len(scene.objects),
        "materials",
        len(bpy.data.materials),
        "unique mesh faces",
        sum(len(m.polygons) for m in bpy.data.meshes),
        "cameras",
        len(bpy.data.cameras),
        "image textures",
        len(images),
        flush=True,
    )
    print(
        "Active camera",
        scene.camera.name,
        "format",
        scene.render.resolution_x,
        scene.render.resolution_y,
        scene.render.resolution_percentage,
        "%",
        scene.render.filepath,
        flush=True,
    )
    print(
        "View",
        [
            (a.spaces.active.region_3d.view_perspective, a.spaces.active.shading.color_type)
            for a in bpy.context.screen.areas
            if a.type == "VIEW_3D"
        ],
        flush=True,
    )
    dg = bpy.context.evaluated_depsgraph_get()
    for key in ["Aren  /  first guardian", "Courier"]:
        root = scene.objects[key]
        z = []
        for child in root.children_recursive:
            if child.type != "MESH":
                continue
            ob = child.evaluated_get(dg)
            co = vertices(ob, ob.matrix_world)
            z.append(co[:, 2].max())
        print(
            key,
            "top",
            round(float(max(z)), 3),
            "over sea level,",
            round(float(max(z)) - root.location.z, 3),
            "above base",
            flush=True,
        )
    ob = next(o for o in scene.objects if o.name.startswith("Ripple field"))
    mod = next(q for q in ob.modifiers if q.type == "NODES")
    require(
        any(
            n.type == "OBJECT_INFO" and n.inputs["Object"].default_value == scene.objects["Northbound"]
            for n in mod.node_group.nodes
        ),
        "Wake has lost its hull reference",
    )
    require(mod.show_render and mod.show_viewport, "Water disabled")
    return mod


def crossing(scene):
    # The ocean is not needed for the roof clearance. Suppress only its live modifier
    # while checking the ship's evaluated vertices against the evaluated stone.
    dg = bpy.context.evaluated_depsgraph_get()
    candidates = [o for o in scene.objects if o.name.startswith("Arch  /  ")]
    arc = min(candidates, key=lambda ob: abs(float(ob.name.split("/")[-1])))
    tree = BVHTree.FromObject(arc, dg)
    inv = arc.matrix_world.inverted()
    bounds = vertices(arc.evaluated_get(dg), inv @ arc.matrix_world)
    half = float(np.abs(bounds[:, 1]).max())
    span = float(np.abs(bounds[:, 0]).max())
    require(3 < half < 3.5 and span > 18, "Check the central arch")
    center = tree.ray_cast((0, 0, 0), (0, 0, 1), 40)[0]
    print(
        "Central arch", arc.name, "centre height", round(center.z, 3), "depth", round(2 * half, 3), flush=True
    )
    keel = scene.objects["Northbound"]
    parts = [o for o in keel.children_recursive if o.type == "MESH" and o.name != "Spindrift"]
    minimum = {}
    frames = []
    samples = 0
    up = Vector((0, 0, 1))
    cuts = []
    previous = None
    last = (0.0, 0.0, 0.0)
    max_step = 0.0
    for f in range(scene.frame_start, scene.frame_end + 1):
        scene.frame_set(f)
        cam = scene.camera
        if previous == cam.name:
            delta = max(abs(x - y) for x, y in zip(last, cam.rotation_euler))
            require(delta < 0.04, f"Camera spins before frame {f}")
            max_step = max(max_step, delta)
        else:
            cuts.append(f)
        previous = cam.name
        last = cam.rotation_euler.copy()
        if abs((inv @ keel.matrix_world.translation).y) > half + 9:
            continue
        for child in parts:
            ob = child.evaluated_get(dg)
            pts = vertices(ob, inv @ ob.matrix_world)
            pts = pts[np.abs(pts[:, 1]) < half - 1.0e-4]
            if len(pts) == 0:
                continue
            require(np.max(np.abs(pts[:, 0])) < 15.0, "Ship outside the central fairway")
            if not frames or frames[-1] != f:
                frames.append(f)
            # A vertical ray from below the keel tests the first arch surface,
            # even if an edit places the mast tip above the deck.
            for x, y, z in pts.tolist():
                hit = tree.ray_cast((x, y, -4.0), up, 38.0)[0]
                if hit is None:
                    continue
                samples += 1
                gap = hit.z - z
                if child.name not in minimum or gap < minimum[child.name][0]:
                    minimum[child.name] = (gap, f)
    require(cuts == [1, 109, 205, 289, 361], f"Unexpected cuts {cuts}")
    require(len(minimum) == len(parts), f"Missing parts in the arch test {minimum.keys()}")
    require(len(frames) > 70 and min(g for g, f in minimum.values()) > 0, "Clearance test failed")
    print("First frame of each shot", cuts, "max angular step", round(degrees(max_step), 3), "deg", flush=True)
    print(
        "Ship under bridge",
        frames[0],
        frames[-1],
        len(frames),
        "frames,",
        samples,
        "vertex samples",
        flush=True,
    )
    for name, (distance, f) in sorted(minimum.items(), key=lambda x: x[1]):
        print("Clearance", name, round(distance, 3), "m, frame", f, flush=True)


def audit(scene, mod):
    mod.show_viewport = False
    try:
        crossing(scene)
    finally:
        scene.frame_set(1)
        mod.show_viewport = True
        bpy.context.view_layer.update()


def clay(scene):
    # Override materials in memory to show the actual surface contours.
    for ob in scene.objects:
        if ob.type == "MESH" and (
            ob.display_type == "WIRE" or any(m and m.name == "Apricot sky" for m in ob.data.materials)
        ):
            ob.hide_render = True
    porcelain = bpy.data.materials.new("Proof  /  clay")
    porcelain.use_nodes = True
    bsdf = porcelain.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.561, 0.558, 0.555, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.811
    scene.view_layers[0].material_override = porcelain
    for lamp in bpy.data.lights:
        lamp.color = (1.0, 0.96, 0.923)
        lamp.energy *= 0.763
    scene.world = bpy.data.worlds.new("Proof  /  soft north light")
    scene.world.use_nodes = True
    sky = scene.world.node_tree.nodes.get("Background")
    sky.inputs["Color"].default_value = (0.379, 0.491, 0.691, 1.0)
    sky.inputs["Strength"].default_value = 0.734
    scene.compositing_node_group = None
    scene.view_settings.exposure = -0.12


def gallery(scene, args):
    from project import cycles_device

    dst = ROOT / ("drafts" if args.preview else "out") / "views"
    dst.mkdir(parents=True, exist_ok=True)
    r = scene.render
    r.resolution_percentage = 100
    r.resolution_x = args.width
    r.resolution_y = round(r.resolution_x * 9 / 16)
    r.image_settings.file_format = "JPEG"
    r.image_settings.quality = 98
    r.use_persistent_data = True
    r.use_motion_blur = False
    cy = scene.cycles
    cycles_device(cy, args.cpu)
    cy.samples = args.samples
    cy.use_adaptive_sampling = cy.samples >= 24
    cy.adaptive_min_samples = max(4, cy.samples // 6)
    scene.frame_set(1)
    for marker in scene.timeline_markers:
        marker.camera = None
    for neutral, views in [(False, args.views), (True, args.clay)]:
        if not views:
            continue
        if neutral:
            clay(scene)
        for name in views:
            cam = scene.objects.get(name)
            require(cam and cam.type == "CAMERA" and name.isalnum(), "Expected a static camera name")
            scene.camera = cam
            bpy.context.view_layer.update()
            r.filepath = str(dst / (name + ("-clay" if neutral else "") + ".jpg"))
            bpy.ops.render.render(write_still=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--views", nargs="+")
    parser.add_argument("--clay", nargs="+")
    parser.add_argument("--width", type=int, default=1920)
    parser.add_argument("--samples", type=int, default=32)
    parser.add_argument("--preview", action="store_true")
    parser.add_argument("--cpu", action="store_true")
    parser.add_argument("--check", action="store_true")
    options = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else [])
    scene = bpy.context.scene
    mod = report(scene)
    if options.check or not (options.views or options.clay):
        audit(scene, mod)
    if options.views or options.clay:
        gallery(scene, options)


if __name__ == "__main__":
    main()
