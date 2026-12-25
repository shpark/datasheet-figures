# Datasheet Figures

A small HTML, CSS and JavaScript library for engineering manuals. Inline SVG keeps labels selectable and diagrams printable. Every example works offline. The optional script adds a movable measurement cursor.

**[Download the examples](https://github.com/shpark/datasheet-figures/archive/refs/heads/main.zip)** and open `index.html` in a browser. Try switching themes and moving the cursor with the arrow keys.

[![Gallery of a request and acknowledge waveform, an RC filter, its voltage step response and a timing sweep](preview.png)](index.html)

## Add a figure

Copy [figures.css](figures.css) into your project and load it once. Copy a figure from [index.html](index.html) or start here.

```html
<link rel="stylesheet" href="figures.css">
<figure class="ds" style="--ds-width:380px">
<div class="ds-scroll" tabindex="0" role="region" aria-label="Enable signal">
<svg viewBox="0 0 380 88" role="img" aria-labelledby="en-title" aria-describedby="en-desc">
<title id="en-title">Enable pulse</title>
<desc id="en-desc">Enable rises, stays high for 5 ns, then returns low.</desc>
<path d="M16 68H86L94 32H286L294 68H364"/>
<text x="190" y="21" text-anchor="middle">5 ns</text>
</svg>
</div>
<figcaption>The enable pulse lasts 5 ns between edge midpoints.</figcaption>
</figure>
```

Match `--ds-width` to the SVG viewBox width in pixels. Only the plot scrolls on small screens. Print scales it down to fit. Give each instance unique IDs, including pattern and marker references.

For mdBook, add the stylesheet to `additional-css` under `[output.html]`. Include the figure fragment alone with `{{#include figures/enable.html}}` on its own line. Keep blank lines outside the fragment. Verify the resulting chapter and combined print page.

## Design rules

| Element | Convention |
| --- | --- |
| Labels | 14 px system sans, 12 px secondary. Use real text and tspan for indices. Allow 10–11 px only for dense grid annotations after checking readability. |
| Lines | 1.6 px primary paths, 1 px rules. Use square blocks, zigzag resistors, junction dots and sloped timing edges. |
| Meaning | Explain dashed guides, shading and hatching. Pair optional fault color with a symbol. Keep the caption accurate in either theme. |
| Plots | Compute from data or a formula. Label units. Include essential values in the description. |
| Interaction | Supply a useful initial drawing. Keep controls outside the SVG and support the keyboard. |

The stylesheet scopes drawing rules to `.ds`. Use `.ds-label`, `.ds-small`, `.ds-rule`, `.ds-guide`, `.ds-grid`, `.ds-shade`, `.ds-solid` and `.ds-fault` on SVG elements. Set `--ds-paper` and `--ds-ink` together on a parent for a theme. They fall back to mdBook's `--bg` and `--fg`. Override `--ds-muted`, `--ds-grid` and `--ds-fault` as needed. Faults default to the current ink.

## Optional cursor

Load [figures.js](figures.js) after the markup. Call `DatasheetFigures.bindCursor(figureElement)` once per interactive figure. It connects one range input and output to one SVG group with `data-ds-cursor`. Horizontal position equals `data-ds-origin` plus the input value times `data-ds-step`, in viewBox units. Set `data-ds-unit` for the readout. The function reveals the hidden `data-ds-controls` container and returns a listener cleanup function. See the first example for the full markup.

## Authoring and tests

[SKILL.md](skills/datasheet-figures/SKILL.md) contains the portable authoring and review instructions. Copy the `skills/datasheet-figures` folder into your agent's skills directory or reference the file directly.

Edit [build_examples.py](build_examples.py) and run `python3 build_examples.py` to regenerate the gallery. Python is only needed for regeneration. To check the gallery with Node.js and Playwright, run these commands from the project root.

```sh
npm install --no-save --package-lock=false playwright
npx playwright install chromium
node tests/gallery.cjs
```

Pass `--snapshot` to refresh the README image. The checks cover offline loading, accessible name and description references, unique IDs, narrow and wide layouts, print sizing, theme changes, cursor movement and the static fallback.

[MIT license](LICENSE)
