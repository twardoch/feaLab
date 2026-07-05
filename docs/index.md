---
title: Home
layout: default
---

# feaLab

![feaLab](./assets/icon.png){: style="max-width:220px" }

Two small tools for people who wrestle with OpenType Layout features and the
AFDKO `.fea` language.

- **`hb_render`** shapes and draws text the way HarfBuzz does, from Python. Ask
  it what glyphs a font produces for a word, or render that word to SVG, PNG or
  PDF — the same engine your browser and OS use.
- **`hb_scripts3`** fixes the `languagesystem` block of a `.fea` file. Point it
  at a font and it lists every script the font actually covers, translated from
  Unicode's names to OpenType's, de-duplicated and sorted.

## Install

```bash
brew install harfbuzz      # macOS; provides hb-shape / hb-view
pip install feaLab
```

Script-tag conversion also needs the harfpy bindings:

```bash
pip install "feaLab[scripts]"
```

## Shape text

```python
from feaLab.hb_render import HarfBuzzRenderer

hb = HarfBuzzRenderer()
hb.openFont("EBGaramond12-Regular.otf")
hb.features = ["+dlig"]
hb.toPNG(text="Office staff", font_size=72, output_file="office.png")
```

## Fix a languagesystem block

```python
from fontTools.ttLib import TTFont
from feaLab.hb_scripts3 import updateLanguageSystemsInFea

print(updateLanguageSystemsInFea(feaText=open("features.fea").read(),
                                 ftFont=TTFont("MyFont.ttf")))
```

See the [API notes](./pydocs/feaLab/) and the
[README](https://github.com/twardoch/feaLab#readme) for the full story.
