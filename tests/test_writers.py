# this_file: tests/test_writers.py
"""The no-op feature writers must always emit empty features."""

from __future__ import annotations

from feaLab.writers.kernFeatureNoWriter import KernFeatureWriter
from feaLab.writers.markFeatureNoWriter import MarkFeatureWriter


def test_kern_no_writer_emits_nothing() -> None:
    writer = KernFeatureWriter(font=object())
    assert writer.write() == ""
    assert writer.write(linesep="\r\n") == ""


def test_mark_no_writer_emits_nothing() -> None:
    writer = MarkFeatureWriter(font=object(), anchorList=["top"])
    assert writer.write() == ""
    assert writer.write(doMark=True, doMkmk=True) == ""
