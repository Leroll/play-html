# The First Watch

Procedural 3D coastal strait built in **Blender + Cycles** — **8.45M polygons**, **1,623 objects**, **105 materials**, and **0 image textures**.

[![The First Watch — drag clay vs. Cycles render in browser](preview.jpg)](https://leroll.github.io/play-html/first-watch/)

*▲ Click to open the interactive browser viewer: compare clay geometry vs. Cycles render across 24 cameras, look around in 360° from 5 viewpoints, or orbit the real-time WebGL 2 meshes. Watch the [20s Cycles short film on X](https://x.com/leroll_argmax/status/2137538119088095615) ([@leroll_argmax](https://x.com/leroll_argmax)).*

## Interactive Pages

- **[24 Views & Clay Split (`index.html`)](https://leroll.github.io/play-html/first-watch/)** — Drag the clay-vs-render divider across 24 fixed cameras from Frame 1.
- **[360° Panoramas (`panorama.html`)](https://leroll.github.io/play-html/first-watch/panorama.html)** — First-person spherical Cycles panoramas at eye level (`1.65 m`) from the West Gate, Sea Bridge, Colossus Steps, Harbor Pier, and Sloop Bow.
- **[Live 3D Meshes (`models.html`)](https://leroll.github.io/play-html/first-watch/models.html)** — Orbit the Colossus (`439.5k` tris), Courier (`183.1k` tris), Northbound Sloop (`98.1k` tris), and Strait & Harbor excerpt (`1.19M` tris) in WebGL 2 with Base Color / Clay switching.

## Procedural Blender Source (`blender/`)

The full Blender 5.2 LTS Python modeling, animation, rendering, and spatial verification pipeline is included in [`blender/`](blender/):

- **Scene assembly & geometry (`blender/render.py`, `monument.py`, `town.py`, `gate.py`, `sloop.py`, `pilgrim.py`, `sea.py`, `weather.py`, ...)** — Procedural mesh builders, Geometry Nodes wake/waves, and 105 Cycles shader graphs with zero image textures.
- **Walkable terrain raycast audit (`blender/audit.py`)** — Casts `5,673` downward rays across 1,891 stations (centerline + ±0.394 m shoulders) along the West Gate → Sea Bridge → Colossus stairs and Harbor Pier routes to verify continuous footing.
- **Animation & arch clearance verifier (`blender/verify.py`)** — Reopens the saved `.blend` with auto-execution disabled and checks camera cut continuity, figure heights, and every vertex of the sloop hull and rigging across all `126` arch-crossing frames (`7.92 m` minimum vertical mast clearance under the `20.35 m` main arch).
- **Short film & viewer exporters (`blender/sequence.py`, `film.py`, `lookout.py`, `meshes.py`)** — Keyframed 5-shot 456-frame film assembler, 8K spherical panorama renderer, and compressed WebGL 2 mesh exporter.

See [`blender/README.md`](blender/README.md) for rebuild commands.

## Scene Numbers

- **Geometry**: `8.45M` polygons · `1,623` objects · `105` procedural materials · `0` image textures or camera projections
- **Scale**: `43.8 m` sword-bearing colossus rising `67.2 m` above sea level; central sea bridge crown `20.35 m` above the waves
- **Spatial Audits**: `5,673` terrain ray checks along walkable routes; `7.92 m` minimum verified vertical mast clearance across all 126 bridge-crossing frames

## Credits

The colossus face is sculpted over Paul Kotelevets' CC0 `Head - Planar` mesh from the official [Blender Human Base Meshes](https://www.blender.org/download/demo-files/#assets) (v1.4.1).
