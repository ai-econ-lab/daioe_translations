"""Tests for reading Excel sheets."""

from pathlib import Path

import openpyxl
import polars as pl
from polars.testing import assert_frame_equal

from daioe_translations.excel import read_excel


def test_blank_cells_become_null(tmp_path: Path) -> None:
    """Blank text and blank numbers are both read as null."""
    workbook = openpyxl.Workbook()
    workbook.active.append(["label", "score"])
    workbook.active.append(["11 Politiker", None])
    workbook.active.append([None, 0.5])
    path = tmp_path / "data.xlsx"
    workbook.save(path)

    expected = pl.DataFrame({"label": ["11 Politiker", None], "score": [None, 0.5]})
    assert_frame_equal(read_excel(path), expected)
