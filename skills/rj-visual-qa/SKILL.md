---
name: rj-visual-qa
description: Use when a web interface was added, restyled or redesigned, before releasing UI changes, or when text overlaps, menus are see-through, layouts break on phones, one theme looks wrong, or animation makes a page feel slow.
license: MIT
---

# Visual QA

## Overview

**Look at it.** Reading CSS is not visual QA. If no browser can run, the result is `NOT RUN`.

## Matrix

Every distinct page type, as each relevant role, with populated data:

| Axis | Minimum |
|---|---|
| Width | 320, 390, 1366, 1920 px |
| Theme | Light **and** dark, both seen by eye |
| State | Empty, normal, overfull, error |
| Input | Mouse, keyboard only |
| Preference | Reduced motion, 200% zoom |

The narrowest width in the less-used theme is where the most faults hide.

## Open everything

A plain page screenshot misses whatever needs an action. Capture these open, over a busy page: menus, drawers, dialogs, dropdowns, tooltips, toasts, loading overlays, expanded rows, validation errors. Floating layers must be opaque enough that nothing behind them can be read through them.

## Automated probe

Paste [scripts/visual_probe.js](scripts/visual_probe.js) into the console, or evaluate it with a browser driver. It returns overlapping text, clipped text, horizontal overflow, unnamed controls, small tap targets and large empty gaps, along with `textBoxes`, the number of text boxes it examined. Zero examined means it checked nothing.

```js
const report = await page.evaluate(fs.readFileSync('scripts/visual_probe.js', 'utf8'));
```

The probe cannot see text in a canvas, poor taste or wrong content. It narrows the search. It does not replace looking.

## By eye

- Spacing between neighbours: tabs, buttons, label and value.
- Buttons fit their text. No tall or stretched buttons.
- No large empty areas, no one-word columns, no words broken letter by letter.
- Contrast on **every** surface, including coloured panels and selected cards.
- Missing images, wrong icons, charts with unreadable labels.
- After removing a decoration globally: visit the pages that needed it.

## Motion

Animation makes movement smooth. It must not make content arrive late.

- Never hide content that is already on screen in order to reveal it.
- Reveal only below the fold, about 300 ms or less, with no added delay.
- Measure the time until the first screen stops moving, before and after. Set a budget.
- Respect reduced motion.

## Report

List pages × widths × themes covered, with screenshots for every finding. Compare against the previous release to catch unintended changes.

## Common mistakes

- Reviewing one theme by eye and the other only by tool.
- Full-page screenshots that distort sticky elements. Confirm a fault in a real viewport before reporting it.
- Judging with three neat rows of sample data.
