---
name: Football Analytics
description: A match predictor that reads like a teletext football page
colors:
  page: "oklch(13% 0.01 265)"
  line: "oklch(48% 0.03 265)"
  text: "oklch(97% 0.005 265)"
  quiet: "oklch(78% 0.02 265)"
  panel: "oklch(40% 0.2 264)"
  panel-dark: "oklch(27% 0.14 264)"
  answer: "oklch(93% 0.19 105)"
  label: "oklch(87% 0.13 200)"
  action: "oklch(84% 0.24 143)"
  error: "oklch(74% 0.17 25)"
typography:
  display:
    fontFamily: "Jersey 10, Archivo, sans-serif"
    fontSize: "3.75rem"
    fontWeight: 400
    lineHeight: 0.85
  answer:
    fontFamily: "Jersey 10, Archivo, sans-serif"
    fontSize: "6rem"
    lineHeight: 0.75
  body:
    fontFamily: "Archivo, Segoe UI, sans-serif"
    fontSize: "1rem"
    fontWeight: 400
    lineHeight: 1.5
rounded:
  all: "0"
components:
  predict-button:
    backgroundColor: "{colors.action}"
    textColor: "{colors.page}"
    rounded: "{rounded.all}"
    height: "48px"
  answer-panel:
    backgroundColor: "{colors.panel}"
    textColor: "{colors.text}"
    rounded: "{rounded.all}"
---

# Design System: Football Analytics

## Overview

**Creative North Star: "The teletext results page"**

Before the web, football results were read on teletext: a black page, a few pure colors, blocky numerals. The app takes its type, palette and mosaic blocks from there. The layout and the controls stay those of an ordinary web form. The values live in `frontend/src/index.css`.

## Colors

**The One Job Rule.** Each color means one thing: yellow (`answer`) is the answer and the focus ring, cyan (`label`) names a field or a link, green (`action`) is the main button, red (`error`) is an error, and blue (`panel`) is the ground of the answer.

White (`text`) is for reading, gray (`quiet`) for hints on the black page. On the blue panel all text is white or yellow.

## Typography

Jersey 10 is for the site name, the page heading and the predicted probability. Archivo is for everything else, with tabular figures for numbers.

## Layout

The content is at most 1024px wide. From 1024px the form and the answer panel stand side by side; below that the panel follows the form. Odds always stand in home, draw and away columns, also at 320px.

## Elevation & Depth

No shadows, gradients or blur. The solid blue panel separates the answer from the form.

## Shapes

Square corners. Fields and the secondary button have a 1px border.

## Components

- **Answer panel:** always visible, with three states: no prediction yet, error, prediction.
- **Mosaic bar:** the probability as 40 x 3 blocks (20 x 3 on phones) that light up in steps. It is the only animation and is off with reduced motion.
- **Field:** cyan label, gray influence percentage, 48px input. An invalid field gets a red border and a short message below it.

## Do's and Don'ts

- **Do** keep yellow for the answer.
- **Do** write labels in plain words, and explain betting terms where they are used.
- **Don't** add decorative icons, badges or rounded cards.
- **Don't** set body text, labels or inputs in Jersey 10.
- **Don't** present the value bet as advice.
