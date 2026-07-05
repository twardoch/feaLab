# this_file: tests/test_import.py
"""Smoke tests: the package imports without HarfBuzz installed."""

from __future__ import annotations


def test_package_imports() -> None:
    import feaLab

    assert isinstance(feaLab.__version__, str)


def test_hb_render_imports_without_harfbuzz() -> None:
    # The `sh`/HarfBuzz imports are guarded, so this must not raise.
    from feaLab import hb_render

    assert hasattr(hb_render, "HarfBuzzRenderer")


def test_scripts_module_imports_without_harfbuzz() -> None:
    from feaLab import hb_scripts3

    assert hasattr(hb_scripts3, "updateLanguageSystemsInFea")
