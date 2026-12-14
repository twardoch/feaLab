# Changelog

All notable changes to this project are documented here.
This project follows [Semantic Versioning](https://semver.org/) with git tags.

## [Unreleased]

### Changed

- **Python 3 migration.** `hb_render.py` was Python 2 (`unicode()`, `%`
  formatting, `type() ==`); it now runs on Python 3.9+ with full type hints.
- **Modern packaging.** Replaced `setup.py` with `pyproject.toml` using
  hatchling + hatch-vcs, so the version comes from the git `vX.Y.Z` tag. The
  console script `hb_render` is preserved.
- **Lazy HarfBuzz binding.** `hb_scripts3.py` no longer imports `harfbuzz`
  (harfpy) at module load, so the package — and its `.fea` `languagesystem`
  rewriting — imports and works even where harfpy is not installed. The
  deprecated `from fontTools.misc.py23 import *` was removed (`byteord` →
  `ord`).
- Rewrote the README and Jekyll docs (now the JustTheDocs remote theme) to
  follow the project style guide.

### Added

- **Test suite** (`tests/`): 11 pytest cases covering `languagesystem`
  round-trips (order, de-duplication, idempotency, feature-code preservation),
  the no-op writers, and import-without-HarfBuzz smoke tests.
- **CI** (`.github/workflows/ci.yml`): ruff + ruff-format + mypy + pytest on
  Python 3.9–3.13.
- **Release workflow** (`.github/workflows/release.yml`): tag-triggered build,
  PyPI trusted publishing, and GitHub release.
- Type hints and explanatory docstrings across all modules, aimed at readers
  who know Python but not OpenType.
- Project icon at `docs/assets/icon.png`.

### Fixed

- `hb_render` warnings now name the right tool (`hb-shape` vs `hb-view`).
- Missing-tool paths raise or warn cleanly instead of `NameError` on the
  unguarded `hb_shape` / `hb_view` symbols.

## [0.3.0] - Previous release

### Features

- HarfBuzz renderer wrapper (`hb_render.py`) for `hb-view` and `hb-shape`.
- `hb_scripts3.py` for Unicode ↔ OpenType script-tag conversion and
  `languagesystem` updates.
- Placeholder no-op writers for kern and mark features.
- Documentation generation via pdoc; macOS installation helper.
