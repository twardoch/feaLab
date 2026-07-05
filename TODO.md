# feaLab TODO

The Python 3 migration, packaging, tests, CI, and docs are done (see
CHANGELOG). What remains are larger, optional improvements.

## Code

- [ ] Replace the `sh` + command-line HarfBuzz dependency in `hb_render` with
      the in-process `uharfbuzz` bindings, so shaping needs no external binary.
- [ ] Add integration tests for `hb_render` that run only when `hb-shape` /
      `hb-view` are on PATH (skip otherwise), using the bundled EBGaramond font.
- [ ] Add a test for `updateLanguageSystemsInFea(ftFont=...)` gated on harfpy
      being installed, so the cmap-driven path is covered too.
- [ ] Implement real kern/mark feature writers, or delete the no-op stubs if
      ufo2ft's own writers now cover the "leave it alone" case.

## Docs

- [ ] Regenerate `docs/pydocs/` from the modernized code (the current pydocs
      predate the Python 3 rewrite).

## Distribution

- [ ] Confirm the PyPI project name and trusted-publishing config, then cut the
      first modernized release to PyPI.
