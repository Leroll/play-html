"""Self-contained project setup and render device selection for the command-line tools."""

import bpy


def cycles_device(cy, cpu=False):
    cy.device = "CPU"
    if cpu:
        return
    pref = bpy.context.preferences.addons["cycles"].preferences
    for backend in ("METAL", "OPTIX", "HIP", "CUDA"):
        try:
            devices = pref.get_devices_for_type(backend)
            if not any(d.type == backend for d in devices):
                continue
            pref.compute_device_type = backend
            for d in devices:
                d.use = d.type == backend
            cy.device = "GPU"
            print("Using", backend, flush=True)
            return
        except (TypeError, RuntimeError):
            continue


NOTE = """THE FIRST WATCH

Press F12 to render the active view. Frame 1 is the main composition. Metric units, 24 fps timeline.
The project opens in Material Solid viewport shading; switch to Rendered view for lighting, and use F12 for final bloom and color grading.
Preview resolution percentage and sample count are saved for quick inspection. For the full 8K still, set 7680 x 4320, 100%, 128 samples, adaptive threshold 0.007, min 21 samples, and disable motion blur.
All assets use native meshes, keyframes, shape keys, Geometry Nodes, and procedural shaders (no external scripts or image textures required after build).

Five camera cuts are bound to timeline markers. To lock a custom camera, save a copy and remove the timeline camera markers, then select a camera and press Ctrl + Numpad 0.

    1-108    Cliff      Push past the red cloak toward the strait
  109-204    Pursuit    Low waterline tracking toward the main arch
  205-288    Watcher    Rising from the sea to the colossus face
  289-360    Crossing   Reverse bow shot passing beneath the arch
  361-456    Harbor     Pulling wide over citadel, bridge, and statue

Key Outliner objects:
Courier                  Red-cloaked knight and gear
Aren  /  first guardian  43.8 m sword-bearing colossus
Northbound               Keyframed sailing sloop
The crossing             Sea bridge (origin at waterline under main arch)
Ripple field             Geometry Nodes sea reading sloop position and heading
coast                    Primary still camera
hero0 / 35 / 90 / 180    Orbit views around the courier
boat / bow / stern       Sloop Frame 1 cameras
monument / portrait      Colossus full and close-up cameras

Colossus face sculpted over Paul Kotelevets' CC0 Head - Planar base mesh
from Blender Studio Human Base Meshes v1.4.1:
https://www.blender.org/download/demo-files/#assets
"""


def save_project(scene, path):
    # Start in the camera but leave a useful pivot on the town if the user orbits.
    for area in bpy.context.screen.areas:
        if area.type != "VIEW_3D":
            continue
        sp = area.spaces.active
        sp.clip_start, sp.clip_end = 0.05, 16000
        sp.camera = scene.camera
        region = sp.region_3d
        region.view_distance = 164
        region.view_location = (2.0, 163.0, 21.0)
        region.view_rotation = scene.camera.rotation_euler.to_quaternion()
        region.view_perspective = "CAMERA"
        region.view_camera_zoom = 20.0
        sp.overlay.show_overlays = False
        sp.shading.type = "SOLID"
        sp.shading.color_type = "MATERIAL"
        sp.shading.show_object_outline = False
        sp.shading.show_cavity = True
        sp.shading.cavity_type = "SCREEN"
        sp.shading.background_type = "VIEWPORT"
        sp.shading.background_color = (0.227, 0.361, 0.634)
    note = bpy.data.texts.new("README  ·  First Watch")
    note.write(NOTE)
    note.use_module = False
    bpy.context.preferences.filepaths.save_version = 0
    r, cy = scene.render, scene.cycles
    before = (
        r.resolution_percentage,
        cy.samples,
        cy.adaptive_threshold,
        cy.adaptive_min_samples,
        r.image_settings.color_depth,
    )
    r.resolution_percentage = min(100, max(1, round(192000 / r.resolution_x)))
    cy.samples = min(cy.samples, 32)
    cy.adaptive_threshold = 0.0125
    cy.adaptive_min_samples = 5
    r.image_settings.color_depth = "8"
    r.filepath = "//renders/watch-"
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True)
    (
        r.resolution_percentage,
        cy.samples,
        cy.adaptive_threshold,
        cy.adaptive_min_samples,
        r.image_settings.color_depth,
    ) = before
