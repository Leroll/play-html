"""Eye-height Cycles panoramas for a fixed-station, offline harbour walk. Never save the .blend."""

import argparse
from base64 import b64encode
from math import pi
from pathlib import Path
import sys

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True
EYE = 1.65
UP = Vector((0, 0, 1))


def stations(scene):
    bridge = scene.objects["The crossing"].matrix_world
    boat = scene.objects["Northbound"].matrix_world
    # Approximations only. Measure actual tread, paving and deck heights before rendering.
    return {
        "gate": bridge @ Vector((-48.73, -0.15, 25.08)),
        "bridge": bridge @ Vector((-3.62, -1.98, 22.58)),
        "steps": Vector((54.11, 159.51, 16.25)),
        "pier": Vector((30.085, 146.339, 1.112)),
        "bow": boat @ Vector((0.541, 2.805, 0.92)),
    }


def observer(scene, key, point):
    deps = bpy.context.evaluated_depsgraph_get()
    hit, foot, _, _, ob, _ = scene.ray_cast(deps, point + UP * 0.509, -UP, distance=0.981)
    if not hit or abs(foot.z - point.z) > 0.34:
        raise ValueError("Review ground at " + key)
    print(key, "standing on", ob.name, tuple(round(v, 3) for v in foot), flush=True)
    return foot + UP * EYE


def main():
    from project import cycles_device

    scene = bpy.context.scene
    if not bpy.app.background or not bpy.data.filepath or "First Watch" not in scene.name:
        raise RuntimeError("Open the First Watch .blend in a new background process")
    scene.frame_set(1)
    for m in scene.timeline_markers:
        m.camera = None
    places = stations(scene)
    p = argparse.ArgumentParser()
    p.add_argument("--preview", action="store_true")
    p.add_argument("--cpu", action="store_true")
    p.add_argument("--places", choices=tuple(places), nargs="+", default=list(places))
    args = p.parse_args(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else [])
    cameras = {key: observer(scene, key, places[key]) for key in args.places}
    eye = bpy.data.cameras.new("Eye level")
    eye.type = "PANO"
    eye.panorama_type = "EQUIRECTANGULAR"
    eye.clip_start, eye.clip_end = 0.024, 19000
    cam = bpy.data.objects.new("Eye level", eye)
    scene.collection.objects.link(cam)
    # The central meridian faces world +Y. Heading increases clockwise towards the east.
    cam.rotation_euler = (pi / 2, 0, 0)
    scene.camera = cam

    # Suppress the lens vignette on a spherical image. Retain the same tone mapping and colours.
    nodes = scene.compositing_node_group
    glow = next(n for n in nodes.nodes if n.bl_idname == "CompositorNodeGlare")
    hue = next(n for n in nodes.nodes if n.bl_idname == "CompositorNodeHueSat")
    nodes.links.new(glow.outputs["Image"], hue.inputs["Image"])
    glow.inputs["Size"].default_value = 0.205

    r, cy = scene.render, scene.cycles
    r.resolution_x = 2048 if args.preview else 8192
    r.resolution_y = r.resolution_x // 2
    r.resolution_percentage = 100
    r.use_motion_blur = False
    r.use_persistent_data = True
    r.image_settings.file_format = "JPEG"
    r.image_settings.quality = 95
    cycles_device(cy, args.cpu)
    cy.samples = 8 if args.preview else 64
    cy.use_adaptive_sampling = not args.preview
    cy.adaptive_min_samples = 8
    cy.adaptive_threshold = 0.009
    folder = ROOT / "drafts" / "lookout"
    folder.mkdir(exist_ok=True, parents=True)
    dest = (folder if args.preview else ROOT / "out") / "views"
    if args.preview:
        viewer = ROOT / "panorama.html"
        if viewer.is_file():
            (folder / "panorama.html").write_bytes(viewer.read_bytes())
    dest.mkdir(exist_ok=True, parents=True)
    for key, xyz in cameras.items():
        cam.location = xyz
        bpy.context.view_layer.update()
        path = folder / (key + ".jpg")
        r.filepath = str(path)
        bpy.ops.render.render(write_still=True)
        # A local script provides an image URL without requiring local-file access via fetch.
        encoded = b64encode(path.read_bytes()).decode("ascii")
        (dest / ("look-" + key + ".js")).write_text(
            f'window.firstWatchLook("{key}","data:image/jpeg;base64,{encoded}");\n'
        )


if __name__ == "__main__":
    main()
