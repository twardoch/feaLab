# this_file: Lib/feaLab/__init__.py
"""feaLab: tools for OpenType Layout features and the AFDKO FEA language."""

from __future__ import annotations

try:
    from feaLab._version import __version__
except ImportError:  # pragma: no cover - source checkout without build metadata
    __version__ = "0.0.0.dev0"

from feaLab.hb_scripts3 import (
    charScript,
    getIsoToOtScriptMap,
    isoScript,
    otScript,
    otScripts,
    updateLanguageSystemsInFea,
)

__all__ = [
    "__version__",
    "charScript",
    "getIsoToOtScriptMap",
    "isoScript",
    "otScript",
    "otScripts",
    "updateLanguageSystemsInFea",
]
