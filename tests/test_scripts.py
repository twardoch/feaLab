# this_file: tests/test_scripts.py
"""Round-trip tests for FEA languagesystem rewriting.

These exercise the pure-Python path of ``updateLanguageSystemsInFea`` (no
``unicodes`` and no font), so they need neither HarfBuzz nor a font file.
"""

from __future__ import annotations

from feaLab.hb_scripts3 import updateLanguageSystemsInFea

SAMPLE_FEA = """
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


def test_dflt_and_latn_lead_the_block() -> None:
    out = updateLanguageSystemsInFea(feaText=SAMPLE_FEA)
    lines = out.splitlines()
    assert lines[0] == "languagesystem DFLT dflt;"
    assert lines[1] == "languagesystem latn dflt;"


def test_all_original_langsystems_are_preserved() -> None:
    out = updateLanguageSystemsInFea(feaText=SAMPLE_FEA)
    for langsys in (
        "languagesystem DFLT dflt;",
        "languagesystem latn dflt;",
        "languagesystem latn PLK;",
        "languagesystem cyrl dflt;",
        "languagesystem cyrl SRB;",
    ):
        assert langsys in out


def test_feature_code_survives_the_rewrite() -> None:
    out = updateLanguageSystemsInFea(feaText=SAMPLE_FEA)
    assert "feature smcp {" in out
    assert "sub a by a.sc;" in out
    assert "# Comment" in out


def test_langsystems_are_deduplicated() -> None:
    doubled = SAMPLE_FEA + "\nlanguagesystem cyrl SRB;\n"
    out = updateLanguageSystemsInFea(feaText=doubled)
    assert out.count("languagesystem cyrl SRB;") == 1


def test_rewrite_is_idempotent() -> None:
    once = updateLanguageSystemsInFea(feaText=SAMPLE_FEA)
    twice = updateLanguageSystemsInFea(feaText=once)
    assert once == twice


def test_empty_input_yields_default_langsystems() -> None:
    out = updateLanguageSystemsInFea(feaText="")
    assert "languagesystem DFLT dflt;" in out
    assert "languagesystem latn dflt;" in out
