---
name: datasheet-figures
description: Author or review offline technical figures for HTML and Markdown manuals using Datasheet Figures. Use for inline SVG timing diagrams, schematics, response curves and validation maps.
---

Find the host project's figure source and stylesheet. Preserve local renderer constraints. Edit the generator when it owns the drawing. If the library is absent, use the conventions below with the existing renderer or bring in figures.css and the fonts directory from https://github.com/shpark/datasheet-figures when appropriate.

## Compose
- Identify one relationship a reader should be able to recover. Give actual values and units in a description, and explain the takeaway in a caption. Mark invented values as illustrative.
- For the library, use figure.ds with --ds-width equal to the viewBox width in pixels. Nest div.ds-scroll with tabindex="0", role="region" and aria-label, then inline svg with role="img". Give title and desc separate IDs referenced by aria-labelledby and aria-describedby. Put figcaption outside the scroll area.
- Prefix every ID and reference with a per-instance key, including patterns and markers. Check the combined print document. Avoid blank lines inside HTML figures when embedding in Markdown.
- Draw in black and gray with currentColor. Use Open Sans 14 px for text and tick labels, 12 px for subscripts and dense cells, semibold for block and state names. Keep text selectable. Use tspan for indices.
- Fit the viewBox to the contents with about 8 px of padding. Allow up to 760 px of width. Select a frame per drawing. A voltage curve can use 590 × 316 while a two-trace waveform with one measurement can use 760 × 164.
- Draw primary lines at 1.6 px, ticks and guides at 1 px. Explain shaded areas, dashed lines and symbols. Keep captions accurate in either theme.

## Draw
Use square blocks and circular states. Draw 48 px zigzag resistors, dots at wire junctions and circles at terminals. Transmission lines can have rounded ends.

For digital signals use a top time axis, a 120 px label column, 24 px signal swings and 60 px row spacing. Draw transitions 8 px wide. Measure delays between edge midpoints. Put measurement arrows below the traces. Distinguish changing and unknown intervals in the key.

For plots, calculate points from a formula or data. Label axes with units, use tabular numbers and put measurements next to the data. The ds-note class clears the grid behind a label. Move the takeaway to the caption.

When comparing designs, reuse the same data, units, annotations, shapes and measurement points. Identify original figures separately from style redraws.

## Check
Read the finished figure in light and dark themes and in print. Verify that arrowheads, labels and units fit, captions wrap, keyboard scrolling works on narrow screens and the takeaway survives without JavaScript. Check the rendered Markdown page as well as the source where applicable.
