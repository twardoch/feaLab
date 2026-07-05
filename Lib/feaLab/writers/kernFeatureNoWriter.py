# this_file: Lib/feaLab/writers/kernFeatureNoWriter.py
"""A no-op kern feature writer for ufo2ft-style feature compilation.

Drop this in where ufo2ft expects a ``KernFeatureWriter`` to suppress the
automatic ``kern`` feature entirely — useful when the font already ships a
hand-written ``kern`` feature that the automatic one would clobber.
"""

from __future__ import annotations

from typing import Any


class KernFeatureWriter:
    """A feature writer whose ``write`` always produces no kern feature."""

    def __init__(self, font: Any) -> None:
        """Accept (and ignore) the font, matching the writer interface."""
        pass

    def write(self, linesep: str = "\n") -> str:
        """Return an empty string, so no ``kern`` feature is emitted."""
        return ""
