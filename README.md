# play-html

Single-file interactive HTML worlds, mini-games, and visual experiments. Everything runs directly in the browser with zero build or install.

[![Sunset Coast — click to play in browser](sunset-coast/preview.jpg)](https://leroll.github.io/play-html/sunset-coast/)

*▲ Click the image to play **Sunset Coast** live in your browser — drag to orbit, scroll or pinch to zoom, or narrow the window to watch the 3D layout rearrange for portrait screens.*

**[Open the interactive gallery →](https://leroll.github.io/play-html/)**

## Projects

| Project | Live Demo | Source |
| --- | --- | --- |
| **Sunset Coast** (Jul–Dec 2026 · 5 models) | [Play in browser →](https://leroll.github.io/play-html/sunset-coast/) | [`sunset-coast/`](sunset-coast/) |

## Sunset Coast · 5-Month Timeline

Same 2-line Three.js prompt across 5 isolated runs (Jul → Dec 2026). Click the timeline below to jump into any version and orbit around it live.

[![Five Three.js sunsets timeline — click to play](sunset-coast/timeline.jpg)](https://leroll.github.io/play-html/sunset-coast/)

## Run locally

From the repository root, start a static server with Python 3.

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

Open [the local gallery](http://127.0.0.1:8000/) and select a project. In Sunset Coast, run 01 loads Three.js and OrbitControls from jsDelivr. Runs 02–05 work offline.

## Credits

Sunset Coast uses Three.js under the MIT License. See the [Three.js notice](sunset-coast/README.md#threejs-notice) and the original notices in the demo files.
