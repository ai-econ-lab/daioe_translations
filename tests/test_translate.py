"""Tests for translating frames and processing taxonomies."""

from pathlib import Path

import polars as pl
import pytest
from polars.testing import assert_frame_equal

from daioe_translations.translate import MatchStats, process_taxonomy, translate_frame

MAPS = {1: {"1": "1 Managers"}, 2: {"01": "01 Officers", "11": "11 Legislators"}}


def test_translate_frame() -> None:
    """Matches are replaced, and everything else in the frame is unchanged."""
    df = pl.DataFrame(
        {
            "ssyk96_2": ["11 Politiker", "1 Officerare", "99 Okänt", "Okänt", None],
            "year": [2010, 2011, 2012, 2013, 2014],
        }
    )

    translated, stats = translate_frame(df, "ssyk96", MAPS)

    expected = pl.DataFrame(
        {
            "ssyk96_2": ["11 Legislators", "01 Officers", "99 Okänt", "Okänt", None],
            "year": [2010, 2011, 2012, 2013, 2014],
        }
    )
    assert_frame_equal(translated, expected)
    # Level 1 has no column, and only three values start with a code
    assert stats == {2: MatchStats(matched=2, total=3)}


def test_process_taxonomy_skips_missing_input(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """A missing original file is reported and nothing is written."""
    process_taxonomy("ssyk96", tmp_path, tmp_path, tmp_path)

    assert "daioe_ssyk96.xlsx not found" in capsys.readouterr().out
    assert list(tmp_path.iterdir()) == []
