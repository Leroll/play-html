"""First Watch. Launch in background from this episode. See README for examples."""

import sys
import argparse
import time
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy  # noqa: E402
from atelier import SET, M, COLS, Graph, surface  # noqa: E402


def configure():
    if not bpy.app.background:
        raise RuntimeError("Use a new background Blender process.")
    p = argparse.ArgumentParser()
    p.add_argument("--width", type=int, default=1120)
    p.add_argument("--samples", type=int, default=10)
    p.add_argument("--detail", type=int, choices=(0, 1, 2), default=0)
    p.add_argument("--name", default="preview")
    p.add_argument("--view", default="coast", nargs="+")
    p.add_argument("--only", nargs="+")
    p.add_argument("--save", action="store_true")
    p.add_argument("--skip-render", action="store_true")
    p.add_argument("--check", action="store_true")
    p.add_argument("--frames", type=int, nargs="+")
    p.add_argument("--range", type=int, nargs=2)
    p.add_argument("--shutter", type=float, default=0.0, help="Motion blur exposure in frames")
    p.add_argument("--cpu", action="store_true")
    p.add_argument("--clay", action="store_true")
    p.add_argument("--crop", type=float, nargs=4)
    p.add_argument("--set", nargs="*", default=[])
    args = p.parse_args(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else [])
    if (
        not args.name
        or Path(args.name).name != args.name
        or "." in args.name
        or args.width < 16
        or args.samples < 1
    ):
        p.error("Expected a valid local filename stem, width >= 16, and positive sample count")
    if isinstance(args.view, str):
        args.view = [args.view]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    M.clear()
    COLS.clear()
    SET.clear()
    SET.update(vars(args))
    SET.update({k: float(v) for k, v in (a.split("=", 1) for a in args.set)})
    scene = bpy.context.scene
    scene.name = "First Watch  ·  The returning tide"
    scene.unit_settings.system = "METRIC"
    r = scene.render
    r.engine = "CYCLES"
    cy = scene.cycles
    from project import cycles_device

    cycles_device(cy, args.cpu)
    cy.samples = args.samples
    cy.use_denoising = True
    cy.denoiser = "OPENIMAGEDENOISE"
    cy.denoising_use_gpu = False
    cy.use_adaptive_sampling = cy.samples >= 24
    cy.adaptive_threshold = 0.007 if args.save else 0.014
    cy.adaptive_min_samples = max(4, args.samples // 6)
    cy.max_bounces = 5
    cy.diffuse_bounces = 2
    cy.glossy_bounces = 3
    cy.transmission_bounces = 3
    cy.transparent_max_bounces = 14
    cy.volume_bounces = 0
    cy.sample_clamp_indirect = 4.0
    cy.caustics_reflective = False
    cy.caustics_refractive = False
    cy.seed = 301
    r.resolution_percentage = 100
    r.resolution_x = args.width
    r.resolution_y = round(args.width * 9 / 16)
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGB"
    r.image_settings.color_depth = "16" if args.save else "8"
    r.image_settings.compression = 28
    r.compositor_device = "CPU"
    r.use_persistent_data = len(args.view) > 1 or args.frames is not None or args.range is not None
    r.fps = 24
    if args.shutter > 0:
        r.use_motion_blur = True
        r.motion_blur_shutter = args.shutter
    if args.crop:
        x, y, u, v = args.crop
        if not (0 <= x < u <= 1 and 0 <= y < v <= 1):
            p.error("--crop expected normalized left, top, right and bottom")
        r.use_border = r.use_crop_to_border = True
        r.border_min_x, r.border_min_y, r.border_max_x, r.border_max_y = x, 1 - v, u, 1 - y
    return scene, args


def main():
    import importlib
    import harbor
    import light

    t = time.time()
    scene, args = configure()
    harbor.prepare()
    light.rig(scene)
    for name in (
        "gate",
        "islands",
        "town",
        "monument",
        "sloop",
        "pilgrim",
        "cape",
        "headland",
        "grove",
        "sea",
        "weather",
        "flock",
    ):
        if args.only and name not in args.only:
            continue
        mod = importlib.import_module(name)
        mod.build()
        print(name, round(time.time() - t, 2), flush=True)
    light.finish(scene)
    if args.check:
        import audit

        audit.verify(scene)
    motion = args.save or args.frames or args.range
    if motion:
        import sequence

        sequence.build(scene)
        print("Animated", round(time.time() - t, 2), flush=True)
    print(
        "Built",
        len(scene.objects),
        "objects",
        sum(len(m.polygons) for m in bpy.data.meshes),
        "faces",
        flush=True,
    )
    if args.clay:
        for ob in scene.objects:
            if ob.display_type == "WIRE":
                ob.hide_render = True
        scene.view_layers[0].material_override = surface("Porcelain", (0.45, 0.421, 0.387))
    if not motion:
        scene.camera = harbor.CAMERAS[args.view[0]]
    target = ROOT / ("out" if args.save else "drafts") / args.name
    target.parent.mkdir(parents=True, exist_ok=True)
    bpy.context.view_layer.update()
    if args.save:
        for mat in M.values():
            if mat.node_tree:
                g = Graph(mat.node_tree, clear=False)
                g.arrange(next(n for n in g.nt.nodes if n.type == "OUTPUT_MATERIAL"))
        from project import save_project

        save_project(scene, target.with_suffix(".blend"))
    if args.skip_render:
        return
    if args.range or args.frames:
        for f in args.frames or range(args.range[0], args.range[1] + 1):
            scene.frame_set(f)
            print("Frame", f, scene.camera.name, round(time.time() - t, 2), flush=True)
            scene.render.filepath = str(target) + f"-{f:04}.png"
            bpy.ops.render.render(write_still=True)
        print("Finished", round(time.time() - t, 2), flush=True)
        return
    for i, v in enumerate(args.view):
        scene.camera = harbor.CAMERAS[v]
        scene.render.filepath = (
            str(target) + ("-" + v if i or (len(args.view) > 1 and not args.save) else "") + ".png"
        )
        bpy.context.view_layer.update()
        print("Rendering", v, round(time.time() - t, 2), flush=True)
        bpy.ops.render.render(write_still=True)
    print("Finished", round(time.time() - t, 2), flush=True)


if __name__ == "__main__":
    main()
