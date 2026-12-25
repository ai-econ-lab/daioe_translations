"""Tests for code normalization and translation workbook loading."""

from pathlib import Path

import openpyxl
import polars as pl
import pytest

from daioe_translations.lookup import load_translation_map, normalize_code_expr
from daioe_translations.taxonomy import LEVELS, TAXONOMIES


@pytest.mark.parametrize(
    ("value", "digits", "expected"),
    [
        ("0110 Militärer", 4, "0110"),
        ("  11 Chefer ", 2, "11"),
        ("110", 4, "0110"),
        ("Militärer", 4, None),
        ("Yrke 11", 2, None),
        ("", 1, None),
        (None, 4, None),
    ],
)
def test_normalize_code(value: str | None, digits: int, expected: str | None) -> None:
    """Leading digits are extracted and padded; anything else becomes null."""
    df = pl.DataFrame({"code": [value]}, schema={"code": pl.String})

    assert df.select(normalize_code_expr("code", digits)).item() == expected


def test_normalize_code_accepts_integers() -> None:
    """Codes that Excel stores as numbers are padded like text codes."""
    df = pl.DataFrame({"code": [110]})

    assert df.select(normalize_code_expr("code", 4)).item() == "0110"


@pytest.mark.parametrize("taxonomy", TAXONOMIES)
def test_load_translation_map(tmp_path: Path, taxonomy: str) -> None:
    """Every level is read from its own sheet, below any preamble rows."""
    spec = TAXONOMIES[taxonomy]
    workbook = openpyxl.Workbook()
    for level in LEVELS:
        sheet = workbook.create_sheet(spec.sheet_name(level))
        for _ in range(spec.skip_rows):
            sheet.append(["Preamble"])
        sheet.append(["code", "title"])
        sheet.append([int("1" * level), f"Title {level}"])
        sheet.append([0, "Armed forces"])
    map_path = tmp_path / "titles.xlsx"
    workbook.save(map_path)

    assert load_translation_map(map_path, taxonomy) == {
        1: {"1": "1 Title 1", "0": "0 Armed forces"},
        2: {"11": "11 Title 2", "00": "00 Armed forces"},
        3: {"111": "111 Title 3", "000": "000 Armed forces"},
        4: {"1111": "1111 Title 4", "0000": "0000 Armed forces"},
    }


def test_load_translation_map_cleans_titles(tmp_path: Path) -> None:
    """Titles are trimmed, and rows without a code or a title are ignored."""
    workbook = openpyxl.Workbook()
    for level in LEVELS:
        sheet = workbook.create_sheet(TAXONOMIES["ssyk96"].sheet_name(level))
        sheet.append(["code", "title"])
        sheet.append([int("1" * level), " Architects "])
        sheet.append([int("2" * level), None])
        sheet.append([int("3" * level), "  "])
        sheet.append([None, "Title without a code"])
    map_path = tmp_path / "titles.xlsx"
    workbook.save(map_path)

    assert load_translation_map(map_path, "ssyk96") == {
        1: {"1": "1 Architects"},
        2: {"11": "11 Architects"},
        3: {"111": "111 Architects"},
        4: {"1111": "1111 Architects"},
    }
