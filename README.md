# Datasheet Figures

An HTML, CSS and JavaScript library for engineering manuals. The diagrams use inline SVG, work offline and print in monochrome.

![REQ rises at 1 ns and ACK rises at 4 ns, a delay of 3 ns.](samples/request-acknowledge.svg)

**[Browse 40 SVG and PNG pairs](samples/)** · **[Download the examples](https://github.com/shpark/datasheet-figures/archive/refs/heads/main.zip)**

Open `index.html` in the downloaded folder to move the timing cursor and switch themes.

<details>
<summary>RC low-pass filter</summary>

![A 1 kΩ resistor in series with the input and a 2 nF capacitor from the output to ground.](samples/rc.svg)

The resistor and capacitor set the time constant to 1 kΩ × 2 nF = 2 µs.

</details>

<details>
<summary>Voltage step response</summary>

![The RC filter output reaches 0.632 V after 2 µs and approaches 1 V.](samples/step.svg)

The dashed line marks the voltage after one time constant. The dots are 2 µs apart.

</details>

<details>
<summary>Timing and voltage sweep</summary>

![Nine delay settings pass at zero voltage offset. The selected point is at zero taps and zero offset.](samples/sweep.svg)

The shaded cells pass. P, M and F mark pass, marginal and fail. The ring marks the selected point.

</details>

## Add a figure

Copy [figures.css](figures.css) and the [fonts directory](fonts/) into your project. If your book already loads Open Sans, omit the first stylesheet. Copy a figure from [index.html](index.html) or start here.

```html
<link rel="stylesheet" href="fonts/open-sans.css">
<link rel="stylesheet" href="figures.css">
<figure class="ds" style="--ds-width:380px">
<div class="ds-scroll" tabindex="0" role="region" aria-label="Enable signal">
<svg viewBox="0 0 380 88" role="img" aria-labelledby="en-title" aria-describedby="en-desc">
<title id="en-title">Enable pulse</title>
<desc id="en-desc">Enable rises, stays high for 5 ns, then returns low.</desc>
<path d="M16 65H86L94 31H286L294 65H364"/>
<text x="190" y="20" text-anchor="middle">5 ns</text>
</svg>
</div>
<figcaption>The enable pulse lasts 5 ns between edge midpoints.</figcaption>
</figure>
```

Match `--ds-width` to the SVG viewBox width in pixels. Only the plot scrolls on small screens. Print scales it down to fit. Give each instance unique IDs, including pattern and marker references.

For mdBook, add the stylesheet to `additional-css` under `[output.html]`. Include the figure fragment alone with `{{#include figures/enable.html}}` on its own line. Keep blank lines outside the fragment. Verify the resulting chapter and combined print page.

## Design rules

Draw at the natural size of the content, with roughly 8 px of margin. The frame can be as narrow as the [vertical divider](samples/divider.svg) or as wide as the [reset sequence](samples/reset-release.svg). The [voltage plot](samples/voltage-floor.svg) uses a 590 × 316 frame, while the [eye diagram](samples/eye.svg) uses 685 × 287.

| Element | Convention |
| --- | --- |
| Labels | Open Sans at 14 px, with tabular numerals on axes. Reserve 12 px for subscripts and dense grid cells. Use semibold for block and state names. |
| Lines | Use 1.6 px signals and axes, 1 px ticks and guides, and light gray grid lines. Distinguish additional traces with dashes and dots. |
| Plots | Calculate points from data or a formula. Give axes units and label regions and measurements directly. Put the takeaway in the caption. |
| Timing | Use a 760 px frame with a shared time axis above the traces. Measure transitions at their midpoints. Draw dimension arrows beneath the signals. |
| Circuits | Use zigzag resistors, dots at joined wires and circles at terminals. Draw blocks with square corners and states as circles. |
| Interaction | Supply a useful static drawing. Put keyboard controls outside the SVG. |

The stylesheet scopes drawing rules to `.ds`. Use `.ds-label` for names, `.ds-num` for numbers, `.ds-small` for subscripts and `.ds-note` to keep a label legible over a grid. Use `.ds-rule`, `.ds-guide`, `.ds-grid`, `.ds-shade`, `.ds-solid`, `.ds-second` and `.ds-third` to style the geometry.

For light and dark themes, set `--ds-paper` and `--ds-ink` on a parent. They fall back to mdBook's `--bg` and `--fg`. The drawings use black, white and grays by default. Use `--ds-min` to override the minimum readable width if needed.

## Optional cursor

Load [figures.js](figures.js) after the markup. Call `DatasheetFigures.bindCursor(figureElement)` once per interactive figure. It connects one range input and output to one SVG group with `data-ds-cursor`. Horizontal position equals `data-ds-origin` plus the input value times `data-ds-step`, in viewBox units. Set `data-ds-unit` for the readout. The function reveals the hidden `data-ds-controls` container and returns a listener cleanup function. See the first example for the full markup.

## Authoring and tests

[SKILL.md](skills/datasheet-figures/SKILL.md) contains the portable authoring and review instructions. Copy the `skills/datasheet-figures` folder into your agent's skills directory or reference the file directly.

[layout.py](layout.py) provides drawing primitives, axes and waveform timing. [build_examples.py](build_examples.py) creates the gallery and four SVGs. [build_samples.py](build_samples.py) draws the remaining 36 examples and writes the sample index. Run these commands from the project root to rebuild the collection and test it with Chromium.

```sh
python3 build_examples.py
python3 build_samples.py
npm install --no-save --package-lock=false playwright
npx playwright install chromium
node tests/gallery.cjs
node tests/samples.cjs --export
```

Omit `--export` to check existing files without writing PNGs. The sample checks cover the index, embedded fonts, aspect ratios, label sizes, overlap and clipping. The gallery checks cover offline loading, accessible name and description references, unique IDs, narrow and wide layouts, print sizing, theme changes, cursor movement and the static fallback.

## License

The code and original drawings use the [MIT license](LICENSE). Open Sans v17 regular and semibold come from mdBook 0.5.4 under the [Apache License 2.0](fonts/OPEN-SANS-LICENSE.txt). The standalone SVGs embed the font weights they use. Include the font license when redistributing those files.
