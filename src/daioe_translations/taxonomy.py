"""Describe where each SSYK taxonomy keeps its English titles."""

from dataclasses import dataclass

# An SSYK code at level N has N digits.
LEVELS = (1, 2, 3, 4)


@dataclass(frozen=True)
class TaxonomySpec:
    """Layout of a translation workbook, which has one sheet per SSYK level."""

    sheet_pattern: str
    skip_rows: int

    def sheet_name(self, level: int) -> str:
        """Return the name of the sheet that holds the given level."""
        return self.sheet_pattern.format(level=level)


TAXONOMIES = {
    "ssyk96": TaxonomySpec(sheet_pattern="Level_{level}", skip_rows=0),
    "ssyk2012": TaxonomySpec(sheet_pattern="{level}-digit", skip_rows=3),
}
