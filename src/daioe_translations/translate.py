"""Replace Swedish SSYK labels in DAIOE data with English ones."""

from pathlib import Path
from typing import NamedTuple

import pandas as pd
import polars as pl

from daioe_translations.lookup import load_translation_map, normalize_code_expr


class MatchStats(NamedTuple):
    """Number of rows with an SSYK code, and how many of them were translated."""

    matched: int
    total: int


def translate_frame(
    df: pl.DataFrame, taxonomy: str, translation_maps: dict[int, dict[str, str]]
) -> tuple[pl.DataFrame, dict[int, MatchStats]]:
    """
    Translate the SSYK columns of a frame.

    Values without a matching English title are kept, and levels without a column
    are skipped. Returns the translated frame and the match statistics per level.
    """
    stats = {}

    for level, mapping in translation_maps.items():
        col = f"{taxonomy}_{level}"
        if col not in df.columns:
            continue

        codes = df.select(normalize_code_expr(col, level)).to_series()
        stats[level] = MatchStats(
            matched=codes.is_in(list(mapping)).sum(),
            total=codes.count(),
        )
        df = df.with_columns(
            codes.replace_strict(mapping, default=df[col]).alias(col),
        )

    return df, stats


def process_taxonomy(
    taxonomy: str, original_dir: Path, translation_dir: Path, output_dir: Path
) -> None:
    """Read, translate, and save the DAIOE data for one SSYK taxonomy."""
    print(f"--- Translating {taxonomy.upper()} ---")

    input_path = original_dir / f"daioe_{taxonomy}.xlsx"
    if not input_path.exists():
        print(f"Error: {input_path} not found.")
        return

    # Reading with pandas keeps missing values as NaN in the CSV output
    df = pl.DataFrame(pd.read_excel(input_path).to_dict(orient="list"))
    translation_maps = load_translation_map(
        translation_dir / f"{taxonomy}_en.xlsx", taxonomy
    )
    df, stats = translate_frame(df, taxonomy, translation_maps)

    for level, (matched, total) in stats.items():
        print(
            f"  Level {level}: Matched {matched:4} / {total:4} "
            f"(Missing: {total - matched})"
        )

    output_path = output_dir / f"daioe_{taxonomy}_translated.csv"
    df.write_csv(output_path)
    print(f"Result saved to: {output_path}\n")
