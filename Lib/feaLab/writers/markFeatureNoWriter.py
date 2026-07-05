# this_file: Lib/feaLab/writers/markFeatureNoWriter.py
"""A no-op mark/mkmk feature writer for ufo2ft-style feature compilation.

Drop this in where ufo2ft expects a ``MarkFeatureWriter`` to suppress the
automatic ``mark`` and ``mkmk`` features — useful when the font already ships
hand-written mark attachment that the automatic one would overwrite.
"""

from __future__ import annotations

from collections.abc import Iterable
from typing import Any


class MarkFeatureWriter:
    """A feature writer whose ``write`` always produces no mark features."""

    def __init__(
        self,
        font: Any,
        anchorList: Iterable[str] = (),
        mkmkAnchorList: Iterable[str] = (),
        ligaAnchorList: Iterable[str] = (),
    ) -> None:
        """Accept (and ignore) the font and anchors, matching the interface."""
        pass

    def write(self, doMark: bool = False, doMkmk: bool = False) -> str:
        """Return an empty string, so no ``mark``/``mkmk`` feature is emitted."""
        return ""
