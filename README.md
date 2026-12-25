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

Every demo inside `sunset-coast/demos/` is a standalone single HTML file—**double-click any `.html` file to open it directly in your browser**, with no server or build step needed (runs `02–05` work completely offline; run `01` loads Three.js from jsDelivr).

If you also want to run the multi-scene switcher (`index.html`) locally without browser local-file iframe restrictions, serve the repository root with any static server:

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

Then open [http://127.0.0.1:8000/](http://127.0.0.1:8000/).

## Credits

Sunset Coast uses Three.js under the MIT License. See the [Three.js notice](sunset-coast/README.md#threejs-notice) and the original notices in the demo files.
