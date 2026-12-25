# play-html

Single-file interactive HTML worlds, mini-games, and visual experiments. Everything runs directly in the browser with zero build or install.

[Open the gallery](https://leroll.github.io/play-html/)

| Project | Play | Source |
| --- | --- | --- |
| Sunset Coast (Jul–Dec 2026) | [Explore five Three.js sunsets](https://leroll.github.io/play-html/sunset-coast/) | [`sunset-coast/`](sunset-coast/) |

## Run locally

From the repository root, start a static server with Python 3.

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

Open [the local gallery](http://127.0.0.1:8000/) and select a project. In Sunset Coast, run 01 loads Three.js and OrbitControls from jsDelivr. Runs 02–05 work offline.

## Credits

Sunset Coast uses Three.js under the MIT License. See the [Three.js notice](sunset-coast/README.md#threejs-notice) and the original notices in the demo files.
