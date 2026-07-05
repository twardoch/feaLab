#!/usr/bin/env python3
# this_file: Lib/feaLab/hb_render.py
"""Render and shape text with HarfBuzz from Python.

``HarfBuzzRenderer`` drives the ``hb-shape`` and ``hb-view`` command-line
tools that ship with HarfBuzz. ``hb-shape`` reports the glyphs, positions and
advances that a font produces for a run of text; ``hb-view`` draws that run to
SVG, PNG or PDF. This class hands them their many flags in a readable way and
returns parsed results.

The tools are invoked through the `sh <https://sh.readthedocs.io/>`_ module,
so HarfBuzz must be installed and on ``PATH`` (``brew install harfbuzz`` on
macOS). See <https://github.com/harfbuzz/harfbuzz>.
"""

from __future__ import annotations

import json
import os.path
import sys
import warnings
from typing import Any

try:
    from sh import hb_shape
except ImportError:
    hb_shape = None  # type: ignore[assignment]
    warnings.warn("`hb-shape` not found. Run: brew install harfbuzz", stacklevel=2)

try:
    from sh import hb_view

    HB_VIEW = True
except ImportError:
    hb_view = None  # type: ignore[assignment]
    HB_VIEW = False

__version__ = "1.0"


class HarfBuzzRenderer:
    """Class to call the HarfBuzz `hb-view` or `hb-shape` tools via the `sh` module.

    Attributes:
        best_shaper (str):
            default HB shaper after hb.updateShapers(), otherwise 'ot'

        all_shapers (list):
            all available HB shapers after hb.updateShapers()

        os_shaper (str):
            default native platform HB shaper after hb.updateShapers()

        use_shapers (list):
            list of shapers for HB to try, used to call `hb-view` or `hb-shape`

        output_format (str):
            output format for `hb-view` / hb.toImage()
            can be 'svg' | 'png' | 'pdf' | 'ansi' | 'ps' | 'eps'
            default: 'svg'

        font_file (str):
            path to font file

        face_index (int):
            if font file is a TTC, the TTC sub-fontindex, otherwise 0

        font_size (int):
            the font size in pt to to use with `hb-shape` or `hb-view`
            default: 0 (means 'upem')

        text (unicode):
            input text as Unicode

        direction (str):
            text shaping direction
            can be: 'ltr' | 'rtl' | 'ttb' | 'btt' | 'auto'
            default: 'auto'

        script (str):
            ISO 15924 tag (not OpenType Script tag) for shaping, or 'auto'
            default: 'auto'

        language (str):
            ISO language tag (not OpenType LangSys tag) for shaping
            default: 'en'

        features (list):
            Features can be enabled or disabled, either globally or limited to
            specific character ranges.  The format for specifying feature settings
            follows.  All valid CSS font-feature-settings values other than 'normal'
            and 'inherited' are also accepted, though, not documented below.

            The range indices refer to the positions between Unicode characters,
            unless the --utf8-clusters is provided, in which case range indices
            refer to UTF-8 byte indices. The position before the first character
            is always 0.

            The format is Python-esque.  Here is how it all works:
                Syntax:       Value:    Start:    End:

            Setting value:
                "kern"        1         0         $         # Turn feature on
                "+kern"       1         0         $         # Turn feature on
                "-kern"       0         0         $         # Turn feature off
                "kern=0"      0         0         $         # Turn feature off
                "kern=1"      1         0         $         # Turn feature on
                "aalt=2"      2         0         $         # Choose 2nd alternate

            Setting index:
                "kern[]"      1         0         $         # Turn feature on
                "kern[:]"     1         0         $         # Turn feature on
                "kern[5:]"    1         5         $         # Turn feature on, partial
                "kern[:5]"    1         0         5         # Turn feature on, partial
                "kern[3:5]"   1         3         5         # Turn feature on, range
                "kern[3]"     1         3         3+1       # Turn feature on, single char

            Mixing it all:
                "aalt[3:5]=2" 2         3         5         # Turn 2nd alternate on for range

            Example: hb.features=["aalt[3:5]=2","+kern","-liga"]

        bot (bool):
            Treat text as beginning_of_paragraph
        eot (bool):
            Treat text as end_of_paragraph
        text_before (unicode):
            Set text context before each line
        text_after (unicode):
            Set text context after each line
        preserve_default_ignorables (bool):
            Preserve Default_Ignorable characters, default: False
        utf8_clusters (bool):
            Use UTF8 byte indices, not char indices, default: False
        cluster_level (int):
            Cluster merging level: 0 | 1 | 2, default: 0
        normalize_glyphs (bool):
            Rearrange glyph clusters in nominal order
        num_iterations (int):
            Run shaper N times (default: 1)
        use_glyph_indexes (bool)
            Output glyph indices instead of names, like --no_glyph_names in `hb-*`
            default: False

        annotate (bool)
            Annotate output in hb.toImage()
            default: False
        background (str)
            Set background color '#rrggbb' | '#rrggbbaa' in hb.toImage()
            default: '#ffffff'
        foreground (str)
            Set foreground color '#rrggbb' | '#rrggbbaa' in hb.toImage()
            default: '#000000'
        line_space (int)
            add line gap between lines in units in hb.toImage()
            default: 0
        margin (list or int)
            Margin around output in hb.toImage()
            as one number or list of one to four numbers e.g. [16, 16, 16, 16]
            default: 16

    """

    def __init__(
        self,
        font_file: str | None = None,
        face_index: int = 0,
        text: str = "",
    ) -> None:
        """Initialize the HarfBuzzRenderer() object.

        Args:
            font_file: the path to the font file
            face_index: the face index in a TTC file, 0 if non-TTC
            text: Unicode text string to shape or render
        """
        self.best_shaper = "ot"
        self.all_shapers = [self.best_shaper]
        self.os_shaper = self.best_shaper

        self.use_shapers = [self.best_shaper]

        self.font_file = font_file
        self.face_index = face_index
        self.font_size = 0

        self.text = text

        self.direction = "auto"
        self.language = "en"
        self.script = "auto"
        self.features: list[str] = []

        self.bot = False
        self.eot = False
        self.text_before = ""
        self.text_after = ""

        self.preserve_default_ignorables = False
        self.utf8_clusters = False
        self.cluster_level = 0
        self.normalize_glyphs = False
        self.num_iterations = 1
        self.use_glyph_indexes = False  # Output glyph indices instead of names

        self.annotate = False
        self.background = "#ffffff"  # rrggbb / rrggbbaa
        self.foreground = "#000000"  # rrggbb / rrggbbaa
        self.line_space = 0  # extra gap between lines, in font units
        # One value, or up to four (top, right, bottom, left), in font units.
        self.margin: int | list[int] = [16, 16, 16, 16]

    def updateShapers(self) -> None:
        """Ask ``hb-shape`` which shapers this HarfBuzz build offers.

        Fills ``all_shapers`` with the full list and picks ``os_shaper`` (the
        native platform shaper) and ``best_shaper``. On a build without the
        cross-platform ``ot`` shaper, ``best_shaper`` falls back to the native
        one.
        """
        if hb_shape is None:
            warnings.warn("`hb-shape` not available", stacklevel=2)
            return
        self.all_shapers = str(hb_shape(list_shapers=True)).splitlines()
        if sys.platform.startswith("win32"):
            if (
                "directwrite" in self.all_shapers
                and "uniscribe" not in self.all_shapers
            ):
                self.os_shaper = "directwrite"
            elif "uniscribe" in self.all_shapers:
                self.os_shaper = "uniscribe"
        elif sys.platform.startswith("darwin"):
            if "coretext" in self.all_shapers:
                self.os_shaper = "coretext"
        if "ot" not in self.all_shapers:
            self.best_shaper = self.os_shaper

    def openFont(self, font_file: str, face_index: int = 0) -> None:
        """Load a new font file, warning (and clearing state) if it is missing.

        Args:
            font_file: path to the font file
            face_index: the face index in a TTC file, 0 if non-TTC
        """
        if os.path.exists(font_file):
            self.font_file = font_file
            self.face_index = face_index
        else:
            warnings.warn(f"Cannot open {font_file}", stacklevel=2)
            self.font_file = None
            self.face_index = 0

    def _hb_shape(self, **kwargs: Any) -> Any:
        """Call ``hb-shape`` through the `sh` module.

        Args:
            **kwargs: passed from ``toJson()``; each ``option_name=value``
                becomes an ``--option-name=value`` flag.

        Returns:
            The ``sh.RunningCommand`` for the invocation.
        """
        if hb_shape is None:
            raise RuntimeError("`hb-shape` not available; install HarfBuzz")
        return hb_shape(**kwargs)

    def _hb_view(self, **kwargs: Any) -> Any:
        """Call ``hb-view`` through the `sh` module.

        Args:
            **kwargs: passed from ``toImage()``; each ``option_name=value``
                becomes an ``--option-name=value`` flag.

        Returns:
            The ``sh.RunningCommand`` for the invocation.
        """
        if hb_view is None:
            raise RuntimeError("`hb-view` not available; install HarfBuzz")
        return hb_view(**kwargs)

    def toJson(self, text: str | None = None) -> list[dict[str, Any]] | None:
        """Shape ``text`` with ``hb-shape`` and return the glyph run.

        Args:
            text: text to shape; falls back to ``self.text``.

        Returns:
            The parsed ``hb-shape`` JSON (one dict per glyph), or ``None`` if
            HarfBuzz reported an error.

        Example:
            >>> hb.toJson(text="Hello")  # doctest: +SKIP
            [
                {'g': 'H', 'cl': 0, 'dx': 0, 'dy': 0, 'ay': 0, 'ax': 741},
                {'g': 'e', 'cl': 1, 'dx': 0, 'dy': 0, 'ay': 0, 'ax': 421},
                ...
            ]
        """
        text = text if text else self.text
        self.text = text
        hb_in = text.encode("utf-8")
        hb_out = self._hb_shape(
            _encoding="UTF-8",
            _in=hb_in,
            bot=self.bot,
            cluster_level=self.cluster_level,
            direction=self.direction,
            eot=self.eot,
            face_index=self.face_index,
            features=",".join(self.features),
            font_file=self.font_file,
            font_size="upem" if self.font_size == 0 else self.font_size,
            language=self.language,
            no_glyph_names=self.use_glyph_indexes,
            normalize_glyphs=self.normalize_glyphs,
            num_iterations=self.num_iterations,
            output_format="json",
            preserve_default_ignorables=self.preserve_default_ignorables,
            script=self.script,
            shapers=",".join(self.use_shapers),
            show_extents=False,
            show_text=False,
            show_unicode=False,
            text_after=self.text_after,
            text_before=self.text_before,
            utf8_clusters=self.utf8_clusters,
        )
        if hb_out.stderr:
            warnings.warn(
                f"`hb-shape` returned an error: {hb_out.stderr!r}", stacklevel=2
            )
            return None
        return json.loads(str(hb_out.stdout))

    def _toImage(
        self,
        text: str | None = None,
        output_format: str = "svg",
        font_size: int | None = None,
        output_file: str | bool = False,
    ) -> str | bytes | None:
        """Draw ``text`` with ``hb-view`` in the requested format.

        Args:
            text: text to render; falls back to ``self.text``.
            output_format: 'svg' | 'png' | 'pdf' | 'ansi' | 'ps' | 'eps'
            font_size: font size to use; 0 means 'upem'; ``None`` reuses
                ``self.font_size``.
            output_file: path to write to, or ``False`` to return the buffer.

        Returns:
            ``None`` if ``hb-view`` is unavailable or errored; otherwise the
            rendered buffer (SVG text, or PNG/PDF bytes), or the output file
            path when ``output_file`` was given and the file was created.
        """
        if not HB_VIEW:
            warnings.warn("`hb-view` not available", stacklevel=2)
            return None
        else:
            if font_size == 0:
                self.font_size = 0
                font_size = "upem"  # type: ignore[assignment]
            elif font_size:
                self.font_size = font_size
            else:
                font_size = self.font_size
            text = text if text else self.text
            self.text = text
            hb_in = text.encode("utf-8")
            hb_out = self._hb_view(
                _encoding="UTF-8",
                _in=hb_in,
                annotate=self.annotate,
                background=self.background,
                bot=self.bot,
                cluster_level=self.cluster_level,
                direction=self.direction,
                eot=self.eot,
                face_index=self.face_index,
                features=",".join(self.features),
                font_file=self.font_file,
                font_size=font_size,
                foreground=self.foreground,
                language=self.language,
                line_space=self.line_space,
                margin=self.margin
                if isinstance(self.margin, int)
                else " ".join(str(i) for i in self.margin),
                no_glyph_names=self.use_glyph_indexes,
                normalize_glyphs=self.normalize_glyphs,
                num_iterations=self.num_iterations,
                output_file=output_file if output_file else False,
                output_format=output_format,
                preserve_default_ignorables=self.preserve_default_ignorables,
                script=self.script,
                shapers=",".join(self.use_shapers),
                show_extents=False,
                show_text=False,
                show_unicode=False,
                text_after=self.text_after,
                text_before=self.text_before,
                utf8_clusters=self.utf8_clusters,
            )
            if hb_out.stderr:
                warnings.warn(
                    f"`hb-view` returned an error: {hb_out.stderr!r}", stacklevel=2
                )
                return None
            if output_file:
                output_path = os.path.realpath(str(output_file))
                if os.path.exists(output_path):
                    return output_path
                else:
                    warnings.warn(
                        f"`hb-view` did not create file: {output_path}", stacklevel=2
                    )
                    return None
            else:
                return hb_out.stdout

    def toSVG(
        self,
        text: str | None = None,
        font_size: int | None = None,
        output_file: str = "",
    ) -> str | bytes:
        """Render ``text`` to SVG.

        Args:
            text: text to render; falls back to ``self.text``.
            font_size: font size to use; ``None`` reuses ``self.font_size``.
            output_file: path to write to, or ``""`` to return the SVG buffer.

        Returns:
            The SVG content (or output path), or ``""`` on error.
        """
        data = self._toImage(
            text=text, font_size=font_size, output_file=output_file, output_format="svg"
        )
        return data if data else ""

    def toPNG(
        self,
        text: str | None = None,
        font_size: int | None = None,
        output_file: str = "",
    ) -> str | bytes:
        """Render ``text`` to PNG.

        Args:
            text: text to render; falls back to ``self.text``.
            font_size: font size to use; ``None`` reuses ``self.font_size``.
            output_file: path to write to, or ``""`` to return the PNG buffer.

        Returns:
            The PNG buffer (or output path), or ``""`` on error.
        """
        data = self._toImage(
            text=text, font_size=font_size, output_file=output_file, output_format="png"
        )
        return data if data else ""

    def toPDF(
        self,
        text: str | None = None,
        font_size: int | None = None,
        output_file: str = "",
    ) -> str | bytes:
        """Render ``text`` to PDF.

        Args:
            text: text to render; falls back to ``self.text``.
            font_size: font size to use; ``None`` reuses ``self.font_size``.
            output_file: path to write to, or ``""`` to return the PDF buffer.

        Returns:
            The PDF buffer (or output path), or ``""`` on error.
        """
        data = self._toImage(
            text=text, font_size=font_size, output_file=output_file, output_format="pdf"
        )
        return data if data else ""


def main() -> None:
    """CLI entry point: ``hb_render font_file [text] [font_size]``.

    Shapes and renders the given text with the given font and prints the SVG.
    """
    if len(sys.argv) > 1:
        hb = HarfBuzzRenderer()
        hb.openFont(sys.argv[1])
        hb.text = sys.argv[2] if len(sys.argv) > 2 else "O"
        hb.font_size = int(sys.argv[3]) if len(sys.argv) > 3 else 20
        print(hb.toSVG())
    else:
        print("hb_render font_file [text] [font_size]")


if __name__ == "__main__":
    main()
