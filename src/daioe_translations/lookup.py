"""Build lookup tables from SSYK codes to English labels."""

from pathlib import Path

import pandas as pd
import polars as pl

from daioe_translations.taxonomy import LEVELS, TAXONOMIES


def normalize_code_expr(col: str, digits: int) -> pl.Expr:
    """
    Return an expression that extracts a normalized SSYK code from a column.

    Takes the leading digits, ignoring surrounding whitespace, and pads them with
    zeros to the required length. Values without leading digits become null.
    """
    return (
        pl.col(col)
        .cast(pl.String)
        .str.strip_chars()
        .str.extract(r"^(\d+)", 1)
        .str.zfill(digits)
    )


def load_translation_map(map_path: Path, taxonomy: str) -> dict[int, dict[str, str]]:
    """
    Load the English labels for every level of a taxonomy.

    Returns a dictionary mapping each level to a lookup table (code -> "code Title").
    """
    spec = TAXONOMIES[taxonomy]
    translation_maps = {}

    for level in LEVELS:
        pdf = pd.read_excel(
            map_path,
            sheet_name=spec.sheet_name(level),
            skiprows=spec.skip_rows,
            usecols=[0, 1],
            names=["code", "title"],
        )

        # Going through a dict avoids a pyarrow dependency
        df = (
            pl.DataFrame(pdf.to_dict(orient="list"))
            .drop_nulls()
            .with_columns(code=normalize_code_expr("code", level))
            .filter(pl.col("code").is_not_null())
        )
        translation_maps[level] = {
            code: f"{code} {title}"
            for code, title in df.select("code", "title").iter_rows()
        }

    return translation_maps
