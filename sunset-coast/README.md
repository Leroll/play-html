# Sunset Coast · Five Three.js sunsets

One medieval coast, five interactive scenes. Each run started in a separate empty directory and produced one HTML file. Drag to look around, then scroll or pinch to zoom. Try narrowing the window in run 05 and watch the castle, knight and ship change position.

[![Five Three.js sunsets timeline — click to play in browser](timeline.jpg)](https://leroll.github.io/play-html/sunset-coast/)

*▲ Click the image to play all 5 scenes live in your browser ([open switcher](https://leroll.github.io/play-html/sunset-coast/)).*

## The five runs

| Run | Model release | Model | Reasoning tier | Three.js |
| --- | --- | --- | --- | --- |
| [01](demos/01-gpt-5.6-sol-xhigh.html) | Jul 2026 | GPT-5.6 Sol | xhigh | r169 via jsDelivr |
| [02](demos/02-gpt-6.0-astra.html) | Sep 2026 | GPT-6.0 Astra | xhigh | r160 inline |
| [03](demos/03-gpt-6.2-astra-v2.html) | Nov 2026 | GPT-6.2 Astra | xhigh | r160 inline |
| [04](demos/04-gpt-6.3-astra-xhigh.html) | Dec 2026 | GPT-6.3 Astra | xhigh | r170 inline |
| [05](demos/05-gpt-6.3-astra-persistent.html) | Dec 2026 | GPT-6.3 Astra | persistent | r178 inline |

The dates refer to model releases. Each row shows one selected output. Run 05 changed **both** the reasoning tier and the prompt relative to run 04. The comparison cannot separate the effect of persistent reasoning from the effect of asking for repeated visual review.

## Base prompt

All five runs received the same two lines in Chinese.

```text
使用three.js 做一个中古世界风格的落日海边的场景，得到一个单独的html文件
不要参考之前做的任何类似的东西。
```

**English translation**

> Use Three.js to create a medieval seaside scene at sunset and deliver it as a single HTML file.<br>
> Do not refer to anything similar you’ve made before.

## Extra instruction for run 05

> 请自主决定艺术方向、构图、表现手法和完成标准。持续打磨，直至得到你自己认为最好的版本。请在浏览器中实际观看作品，多轮截图、审视、修改、再渲染，比较方案并保留效果最好的版本。不要在第一个能运行的版本停下。以你自己的审美判断何时继续优化已难以带来实质提升，再完成最终验收。

**English translation**

> Choose the art direction, composition, techniques and criteria for completion yourself. Keep refining the work until you have the best version you think you can make. View it in a browser. Take screenshots, review, revise and render again over several rounds. Compare alternatives and keep the best one. Go beyond the first working version. Use your own aesthetic judgment to decide when further refinements are unlikely to make a meaningful difference, then do a final review.

## Run locally

Every file in `demos/` is a standalone single HTML file—**double-click any `.html` file to open it directly in a WebGL 2 browser**, with no server required. Run 01 fetches Three.js and OrbitControls from jsDelivr; runs 02–05 work completely offline.

If you want to run the 5-scene switcher (`index.html`) locally (which embeds the demos in an `<iframe>` and hides their text overlays), start any local static server from the repository root so browser local-file cross-origin rules don't block the switcher:

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

Then open [http://127.0.0.1:8000/sunset-coast/](http://127.0.0.1:8000/sunset-coast/) (defaults to run 05; append `#01`–`#05` to link to a specific scene). **Open standalone** opens the unmodified original file with its own interface.

## GitHub Pages

Open the [live timeline](https://leroll.github.io/play-html/sunset-coast/) or return to the [play-html gallery](https://leroll.github.io/play-html/). The switcher loads the five scenes from the adjacent `demos/` directory.

## Three.js notice

[Three.js](https://github.com/mrdoob/three.js) is distributed under the [MIT License](https://github.com/mrdoob/three.js/blob/r178/LICENSE). Copyright © 2010–2025 three.js authors. The embedded releases retain their original copyright and permission notices in the individual HTML files.
