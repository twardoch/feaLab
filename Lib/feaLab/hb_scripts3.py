#!/usr/bin/env python3
# this_file: Lib/feaLab/hb_scripts3.py
"""Convert between Unicode (ISO 15924) and OpenType script tags.

A glyph's script has two names. Unicode calls Cyrillic ``Cyrl`` (ISO 15924);
OpenType calls it ``cyrl`` (and sometimes splits a script across several tags,
e.g. Devanagari's old ``deva`` and new ``dev2``). Getting a font's
``languagesystem`` lines right means translating between the two, and this
module does exactly that by asking HarfBuzz.

It uses the `harfpy <https://github.com/ldo/harfpy>`_ ctypes bindings, so
HarfBuzz must be installed (``brew install harfbuzz`` on macOS). The import is
lazy: functions that need HarfBuzz load it on first call, so the rest of the
module — notably the ``languagesystem`` parsing in
:func:`updateLanguageSystemsInFea` — imports and works without it.

The underlying tag tables live in HarfBuzz itself:
https://github.com/harfbuzz/harfbuzz/blob/main/src/hb-ot-tag.cc
"""

from __future__ import annotations

import re
from typing import Any

import fontTools.unicodedata as ud

__version__ = "1.0"

# HarfBuzz handles, resolved lazily by _hb() so the module imports without it.
_hb: Any = None
_hbu: Any = None


def _harfbuzz() -> Any:
    """Import and cache the ``harfbuzz`` module, or raise a clear error.

    Returns:
        The imported ``harfbuzz`` module.

    Raises:
        RuntimeError: if the ``harfbuzz`` (harfpy) bindings are not installed.
    """
    global _hb, _hbu
    if _hb is None:
        try:
            import harfbuzz as hb
        except ImportError as exc:  # pragma: no cover - depends on env
            raise RuntimeError(
                "The 'harfbuzz' (harfpy) bindings are required for script "
                "conversion. Install HarfBuzz and: pip install harfbuzz"
            ) from exc
        _hb = hb
        _hbu = hb.UnicodeFuncs.get_default()
    return _hb


def _getTag(s: str) -> int:
    """Turn a 4-letter script string into a HarfBuzz tag integer."""
    tag_bytes = s.ljust(4)[:4].encode()
    return _harfbuzz().HB.TAG(tag_bytes)


def isoScript(s: str) -> str:
    """Return the ISO 15924 script tag for an OpenType script tag.

    Args:
        s: an OpenType script tag such as ``"cyrl"`` or ``"dev2"``.

    Returns:
        The ISO 15924 tag (e.g. ``"Cyrl"``), or ``"Zyyy"`` (Common) if unknown.
    """
    hb = _harfbuzz()
    tag = _getTag(s)
    rtag = hb.script_to_iso15924_tag(hb.hb.hb_ot_tag_to_script(tag))
    if rtag == 0:
        return "Zyyy"
    return hb.tag_to_string(rtag)


def otScripts(s: str) -> list[str]:
    """Return the OpenType script tags for a script.

    Args:
        s: an ISO 15924 or OpenType script tag.

    Returns:
        The OpenType tags for the script, most-specific first (e.g.
        ``["dev2", "deva"]``), or ``["DFLT"]`` for uncased/common scripts.
    """
    hb = _harfbuzz()
    s = isoScript(s)
    if s in ("Zinh", "Zyyy", "Zzzz"):
        return ["DFLT"]
    tag = _getTag(s)
    scripts = [hb.tag_to_string(t) for t in hb.ot_tags_from_script(tag)]
    if scripts[1] == "DFLT":
        return scripts[:1]
    return scripts


def otScript(s: str) -> str:
    """Return the single most-specific OpenType script tag for a script."""
    return otScripts(s)[0]


def charScript(char: str) -> str:
    """Return the OpenType script tag of a single character's script."""
    hb = _harfbuzz()
    code = ord(char)
    return hb.tag_to_string(_hbu.script(code))


def getIsoToOtScriptMap() -> dict[str, list[str]]:
    """Build a map from every known ISO 15924 tag to its OpenType tags."""
    return {iso: otScripts(iso) for iso in ud.Scripts.NAMES.keys()}


def updateLanguageSystemsInFea(
    feaText: str = "",
    ftFont: Any = None,
    unicodes: list[int] | None = None,
) -> str:
    """Rewrite the ``languagesystem`` block of an FEA file.

    Strips the existing ``languagesystem`` statements, works out which scripts
    the font actually covers (from ``ftFont``'s cmap and/or an explicit
    ``unicodes`` list), and prepends a clean, de-duplicated, sorted block —
    always led by ``DFLT dflt`` and ``latn dflt`` — to the remaining feature
    code.

    Args:
        feaText: the FEA source to rewrite.
        ftFont: an optional ``fontTools.ttLib.TTFont`` whose cmap supplies the
            covered code points.
        unicodes: an optional explicit list of code points to include. Passing
            neither ``ftFont`` nor ``unicodes`` only normalizes the existing
            ``languagesystem`` lines and needs no HarfBuzz.

    Returns:
        The rewritten FEA text.
    """
    if unicodes is None:
        unicodes = []
    if ftFont:
        unicodes = []
        tCmap = ftFont["cmap"]
        cmap = tCmap.getcmap(3, 10)
        if not cmap:
            cmap = tCmap.getcmap(3, 1)
        if not cmap:
            cmap = tCmap.getcmap(0, 3)
        if not cmap:
            cmap = tCmap.getcmap(3, 0)
        if cmap:
            unicodes = cmap.cmap.keys()

    feaLines = []
    langsyses = []
    for line in feaText.splitlines():
        langsys = None
        for script, lang in re.findall(
            r"^.*?languagesystem\s+([A-Za-z]{4})\s+([A-Z]+|dflt)\s*;", line
        ):
            langsys = (script, lang)
        if langsys:
            langsyses.append(langsys)
        else:
            feaLines.append(line)
    for u in unicodes:
        langsyses.append((otScript(charScript(chr(u))), "dflt"))
    # DFLT and latn must come first; the rest follow de-duplicated and sorted.
    langsysesFirst = [("DFLT", "dflt"), ("latn", "dflt")]
    rest = sorted(set(langsyses) - set(langsysesFirst))
    langsysLines = [
        f"languagesystem {script} {lang};" for script, lang in langsysesFirst + rest
    ]
    return "\n".join(langsysLines + feaLines)


if __name__ == "__main__":
    # print(isoScript('dev2'))
    # print(otScript('DFLT'))
    # print(otScript('Zzzz'))
    # print(otScript('Zyyy'))
    # print(otScript('Zinh'))
    # print(otScript('Latn'))
    # print(otScript('dev2'))
    # print(otScript('Grek'))
    # print(otScript('deva'))
    # print(charScript('আ'))
    # print(ud.script('আ'))
    print(getIsoToOtScriptMap())

    fea = """
languagesystem DFLT dflt;
languagesystem latn dflt;
languagesystem latn PLK;
languagesystem cyrl dflt;
languagesystem cyrl SRB;
# Comment
feature smcp {
  sub a by a.sc;
} smcp;
"""
    print(updateLanguageSystemsInFea(feaText=fea, unicodes=[0x010A, 0x20AC, 0x063C]))
