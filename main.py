"""Translate the SSYK labels in the DAIOE data files to English."""

from pathlib import Path

from daioe_translations.taxonomy import TAXONOMIES
from daioe_translations.translate import process_taxonomy

BASE_DIR = Path(__file__).resolve().parent
ORIGINAL_DIR = BASE_DIR / "01_original_data"
TRANSLATION_DIR = BASE_DIR / "02_translation_files"
OUTPUT_DIR = BASE_DIR / "03_translated_files"


def main() -> None:
    """Translate every supported taxonomy."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    for taxonomy in TAXONOMIES:
        process_taxonomy(taxonomy, ORIGINAL_DIR, TRANSLATION_DIR, OUTPUT_DIR)


if __name__ == "__main__":
    main()
