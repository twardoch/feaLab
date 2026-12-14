# feaLab Plan

## What feaLab is

A pair of focused font-engineering tools:

- `hb_render` — a thin, readable Python wrapper over HarfBuzz's `hb-shape` and
  `hb-view` CLIs. It shapes text to a glyph run (JSON) and renders it to
  SVG/PNG/PDF.
- `hb_scripts3` — Unicode ↔ OpenType script-tag conversion, and a rewriter that
  regenerates the `languagesystem` block of an AFDKO `.fea` file to match the
  scripts a font actually covers.

Plus two no-op ufo2ft feature writers that suppress automatic kern/mark
generation.

## Done

- Migrated `hb_render` from Python 2 to typed Python 3.
- Moved packaging to `pyproject.toml` + hatchling + hatch-vcs (version from git
  tags), keeping the `hb_render` console script.
- Made the harfpy binding lazy so the package imports without it; dropped the
  deprecated `fontTools.misc.py23` import.
- Added a pytest suite, CI (ruff/mypy/pytest on 3.9–3.13), and a
  tag-triggered release workflow.
- Rewrote README and Jekyll docs; added a project icon.

## Next

### 1. In-process shaping

Swap the `sh` + CLI HarfBuzz path for `uharfbuzz`. This removes the external
binary requirement, makes output deterministic across HarfBuzz builds, and lets
the render tests run anywhere. Keep the current CLI wrapper behind a flag for
parity during the transition.

### 2. Fuller test coverage

Cover the HarfBuzz-dependent paths behind availability guards: real shaping in
`hb_render`, and the cmap-driven branch of `updateLanguageSystemsInFea`.

### 3. Feature writers

Decide the fate of the no-op writers. If ufo2ft still needs a "skip this
feature" hook, keep and document them; otherwise remove them.

### 4. Publish

Regenerate the API docs from the new code and publish the modernized release to
PyPI.
