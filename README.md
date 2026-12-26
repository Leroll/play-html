# play-html

Interactive HTML worlds, 3D viewers, mini-games, and visual experiments. Everything runs directly in the browser with zero build or install.

[![The First Watch — click to compare clay vs. Cycles render in browser](first-watch/preview.jpg)](https://leroll.github.io/play-html/first-watch/)

*▲ Click the image to explore **The First Watch** live in your browser — drag the clay-vs-render split slider across 24 cameras, look around in 360° from 5 viewpoints, or orbit 4 real-time WebGL 2 meshes.*

**[Open the interactive gallery →](https://leroll.github.io/play-html/)**

## Projects

| Project | Live Demo | Source |
| --- | --- | --- |
| **The First Watch** (Dec 2026 · Blender + Cycles · 8.45M polys) | [Explore in browser →](https://leroll.github.io/play-html/first-watch/) | [`first-watch/`](first-watch/) |
| **Sunset Coast** (Jul–Dec 2026 · 5 models · single-file Three.js) | [Play in browser →](https://leroll.github.io/play-html/sunset-coast/) | [`sunset-coast/`](sunset-coast/) |

## The First Watch · Procedural 3D Pipeline

The same coastal strait theme pushed out of a 2-line prompt into a full procedural **Blender + Cycles** pipeline (`8.45M` polygons, `1,623` objects, `105` materials, `0` image textures):

- **[24 Views & Clay Split](https://leroll.github.io/play-html/first-watch/)** — drag between uniform clay geometry and Cycles render across 24 cameras from Frame 1
- **[360° Panoramas](https://leroll.github.io/play-html/first-watch/panorama.html)** — first-person spherical views at `1.65 m` eye level from 5 stations
- **[Live 3D Meshes](https://leroll.github.io/play-html/first-watch/models.html)** — orbit the Colossus, Courier, Northbound Sloop, and Harbor excerpt in WebGL 2

## Sunset Coast · 5-Month Timeline

Same 2-line Three.js prompt across 5 isolated runs (Jul → Dec 2026). Click the timeline below to jump into any version and orbit around it live.

[![Five Three.js sunsets timeline — click to play](sunset-coast/timeline.jpg)](https://leroll.github.io/play-html/sunset-coast/)

## Run locally

- Every demo inside `sunset-coast/demos/` is a standalone single HTML file—**double-click any `.html` file to open it directly in your browser**, with no server or build step needed (runs `02–05` work completely offline; run `01` loads Three.js from jsDelivr).
- Every viewer inside `first-watch/` (`index.html`, `panorama.html`, `models.html`) works directly when opened alongside its `views/` folder.

To serve the entire multi-project gallery locally without browser local-file iframe restrictions:

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

Then open [http://127.0.0.1:8000/](http://127.0.0.1:8000/).

## Credits

- **The First Watch**: Colossus face sculpted over Paul Kotelevets' CC0 `Head - Planar` mesh from the official [Blender Human Base Meshes](https://www.blender.org/download/demo-files/#assets) (v1.4.1).
- **Sunset Coast**: Uses Three.js under the MIT License. See the [Three.js notice](sunset-coast/README.md#threejs-notice) and the original notices in the demo files.
