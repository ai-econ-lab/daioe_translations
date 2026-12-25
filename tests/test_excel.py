"""Tests for reading Excel sheets."""

import math
from pathlib import Path

import openpyxl
import polars as pl

from daioe_translations.excel import read_excel


def test_blank_cells(tmp_path: Path) -> None:
    """Blank text becomes null, and blank numbers stay NaN."""
    workbook = openpyxl.Workbook()
    workbook.active.append(["label", "score"])
    workbook.active.append(["11 Politiker", None])
    workbook.active.append([None, 0.5])
    path = tmp_path / "data.xlsx"
    workbook.save(path)

    df = read_excel(path)

    assert df.schema == {"label": pl.String, "score": pl.Float64}
    assert df["label"].to_list() == ["11 Politiker", None]
    assert math.isnan(df["score"][0])
    assert df["score"][1] == 0.5
