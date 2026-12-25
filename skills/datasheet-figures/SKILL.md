---
name: datasheet-figures
description: Author or review offline technical figures for HTML and Markdown manuals using Datasheet Figures. Use for inline SVG timing diagrams, schematics, response curves and validation maps.
---

Find the host project's figure source and stylesheet. Preserve local renderer constraints. Edit the generator when it owns the drawing. If the library is absent, use the conventions below with the existing renderer or bring in figures.css from https://github.com/shpark/datasheet-figures when appropriate.

## Compose
- Identify one relationship a reader should be able to recover. Give actual values and units in a description, and explain the takeaway in a caption. Mark invented values as illustrative.
- For the library, use figure.ds with --ds-width equal to the viewBox width in pixels. Nest div.ds-scroll with tabindex="0", role="region" and aria-label, then inline svg with role="img". Give title and desc separate IDs referenced by aria-labelledby and aria-describedby. Put figcaption outside the scroll area.
- Prefix every ID and reference with a per-instance key, including patterns and markers. Check the combined print document. Avoid blank lines inside HTML figures when embedding in Markdown.
- Use currentColor on paper, 14 px system sans labels, 12 px secondary text, 1.6 px signals and 1 px guides. Keep labels selectable. Use tspan for indices. Widen cramped drawings before shrinking text. Prefer square blocks, straight connectors and plain arrowheads.
- Explain each dash, hatch or shade. Keep fault color optional and pair it with a symbol. Use theme-independent descriptions.

## Draw and check
Use zigzag resistors, junction dots and explicit terminals. Transmission lines can have rounded ends. Draw sloped digital transitions and measure delays at consistent crossings. Distinguish changing and unknown intervals in the key. Compute curves from a stated formula or data. Label both axes and mark selected samples separately from pass status.

Read the finished figure in light and dark themes and in print. Verify that arrowheads, labels and units fit, captions wrap, keyboard scrolling works on narrow screens and the takeaway survives without JavaScript. Check the rendered Markdown page as well as the source where applicable.
