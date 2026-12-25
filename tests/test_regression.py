"""Check that the real data still produces the committed output files."""

from pathlib import Path

import pytest

from daioe_translations.taxonomy import TAXONOMIES
from daioe_translations.translate import process_taxonomy
from main import ORIGINAL_DIR, OUTPUT_DIR, TRANSLATION_DIR


@pytest.mark.parametrize("taxonomy", TAXONOMIES)
def test_output_matches_committed_csv(tmp_path: Path, taxonomy: str) -> None:
    """The generated CSV is identical, byte for byte, to the committed one."""
    process_taxonomy(taxonomy, ORIGINAL_DIR, TRANSLATION_DIR, tmp_path)

    filename = f"daioe_{taxonomy}_translated.csv"
    generated = (tmp_path / filename).read_bytes()
    # A plain bool keeps pytest from diffing two large files on failure
    is_identical = generated == (OUTPUT_DIR / filename).read_bytes()
    assert is_identical, f"{filename} differs from the committed file"
