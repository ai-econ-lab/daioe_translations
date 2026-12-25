"""Check that the real data still produces the committed output files."""

from pathlib import Path

import polars as pl
import pytest
from polars.testing import assert_frame_equal

from daioe_translations.taxonomy import TAXONOMIES
from daioe_translations.translate import process_taxonomy
from main import ORIGINAL_DIR, OUTPUT_DIR, TRANSLATION_DIR


@pytest.mark.parametrize("taxonomy", TAXONOMIES)
def test_output_matches_committed_file(tmp_path: Path, taxonomy: str) -> None:
    """The generated data is identical to the committed data."""
    process_taxonomy(taxonomy, ORIGINAL_DIR, TRANSLATION_DIR, tmp_path)

    # Compare the data, since the bytes can change between Polars versions
    filename = f"daioe_{taxonomy}_translated.parquet"
    assert_frame_equal(
        pl.read_parquet(tmp_path / filename),
        pl.read_parquet(OUTPUT_DIR / filename),
        check_exact=True,
    )
