# The First Watch · Procedural Blender Pipeline

26 self-contained Python scripts built for **Blender 5.2 LTS + Cycles** (zero image textures, zero camera projections).

- **Interactive viewer**: [leroll.github.io/play-html/first-watch/](https://leroll.github.io/play-html/first-watch/)
- **20s Cycles short film**: [Watch on X](https://x.com/leroll_argmax/status/2137538119088095615) ([@leroll_argmax](https://x.com/leroll_argmax))

## Script Map

| Script | Role |
| --- | --- |
| `render.py` | Entry point: builds all geometry, shaders, lighting, animation, runs optional `--check`, saves `.blend`, and renders stills/frames |
| `audit.py` | **Spatial raycast audit**: 5,673 downward terrain ray checks across 1,891 walkable stations (gate → bridge → colossus + pier) |
| `verify.py` | **Automated scene verifier**: reopens the `.blend` with `--disable-autoexec` and verifies camera continuity, statue height, and 7.92 m minimum mast clearance across all 126 arch-crossing frames |
| `monument.py` | 43.8 m sword-bearing stone colossus (plinth, stairs, armor, cloak, greatsword, sculpted head) |
| `town.py`, `gate.py`, `harbor.py` | West island citadel, tiered terracotta roofs, fortified gate, and 20.35 m sea arch bridge |
| `sloop.py`, `pilgrim.py`, `cape.py` | Northbound sloop (hull, rigging, star sail, crew) and cliffside red-cloaked courier |
| `islands.py`, `headland.py`, `grove.py` | Sea cliffs, headlands, windswept coastal pines, cypresses, grass, and wildflowers |
| `sea.py`, `tide.py`, `weather.py`, `flock.py` | Geometry Nodes sea/wake driven by sloop transform, volumetric-style procedural clouds, and gulls |
| `light.py`, `sequence.py`, `film.py` | Sun/sky lighting, 55 cameras, 5-shot 456-frame animation keyframes, and FFmpeg assembly/inspection |
| `lookout.py`, `meshes.py` | 8K equirectangular 360° panorama renderer and compressed WebGL 2 mesh exporter |
| `atelier.py`, `land.py`, `project.py`, `head_mesh.py` | Shared mesh/shader node utilities, procedural noise, `.blend` packaging, and CC0 base-head extractor |

## Rebuild from Scratch

Requirements: **Blender 5.2 LTS**, Python 3.12, and FFmpeg. Run commands from the parent `first-watch/` directory.

```sh
# 1. Download Blender's official CC0 Human Base Meshes v1.4.1 and extract Head - Planar
mkdir -p drafts raw
curl --fail --location 'https://download.blender.org/demo/asset-bundles/human-base-meshes/human-base-meshes-bundle-v1.4.1.zip' --output drafts/base.zip
echo '811f43accbb31a88266d932f8f5563b2d13586fca0ba2693aad1f5fe582b3515  drafts/base.zip' | shasum -a 256 -c -
blender -b --factory-startup --disable-autoexec -P blender/head_mesh.py

# 2. Quick composition preview + 5,673-ray terrain walkability audit
blender -b --factory-startup --disable-autoexec -P blender/render.py -- --name review --width 1280 --samples 12 --check

# 3. Full-detail 8K render + standalone .blend export + automated 126-frame clearance verification
blender -b --factory-startup --disable-autoexec -P blender/render.py -- --name first-watch --width 7680 --samples 128 --detail 2 --save --check
blender -b --factory-startup --disable-autoexec out/first-watch.blend -P blender/verify.py -- --check

# 4. Render and assemble the 5-shot 24 fps film (456 frames)
blender -b --factory-startup --disable-autoexec out/first-watch.blend -P blender/film.py -- --range 1 456
python3 blender/film.py assemble
python3 blender/film.py inspect
```
