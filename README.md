# feaLab

Two small tools for people who wrestle with OpenType Layout features and the AFDKO `.fea` language.

- **`hb_render`** shapes and draws text the way HarfBuzz does, from Python. Ask it what glyphs a font produces for a word, or render that word to SVG, PNG or PDF — the same engine your browser and OS use, at your fingertips.
- **`hb_scripts3`** fixes the `languagesystem` block of a `.fea` file. Point it at a font and it lists every script the font actually covers, translated from Unicode's names to OpenType's, de-duplicated and sorted, with `DFLT dflt` and `latn dflt` always in front.

## Install

feaLab shells out to HarfBuzz's `hb-shape` and `hb-view`, so install HarfBuzz first:

```bash
brew install harfbuzz      # macOS
# or: apt install libharfbuzz-bin   (Debian/Ubuntu)
```

Then:

```bash
pip install feaLab
```

Script-tag conversion (`hb_scripts3`) also needs the [harfpy](https://github.com/ldo/harfpy) bindings:

```bash
pip install "feaLab[scripts]"
```

## Shape and render text

```python
from feaLab.hb_render import HarfBuzzRenderer

hb = HarfBuzzRenderer()
hb.openFont("EBGaramond12-Regular.otf")

# What does the font do with these letters?
print(hb.toJson(text="Office"))
# [{'g': 'O', 'cl': 0, 'ax': 618, ...}, {'g': 'f_f_i', 'cl': 1, ...}, ...]

# Turn on discretionary ligatures and draw it.
hb.features = ["+dlig"]
hb.toPNG(text="Office staff", font_size=72, output_file="office.png")
```

From the shell:

```bash
hb_render EBGaramond12-Regular.otf "Office" 72 > office.svg
```

## Fix a font's languagesystem block

```python
from fontTools.ttLib import TTFont
from feaLab.hb_scripts3 import updateLanguageSystemsInFea

fea = open("features.fea").read()
font = TTFont("MyFont.ttf")
print(updateLanguageSystemsInFea(feaText=fea, ftFont=font))
```

The rewrite reads the font's `cmap`, works out which scripts those code points belong to, and rebuilds the `languagesystem` lines to match — so your feature file declares exactly the scripts the font can actually set.

## No-op feature writers

When a font already carries hand-written `kern` or `mark` features, ufo2ft's automatic writers will overwrite them. Drop in `feaLab.writers.kernFeatureNoWriter.KernFeatureWriter` or `markFeatureNoWriter.MarkFeatureWriter` to tell the compiler to leave those features alone.

## License

Apache License 2.0. See [LICENSE.txt](./LICENSE.txt).
