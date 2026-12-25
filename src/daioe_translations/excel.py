"""Read Excel sheets into Polars."""

from pathlib import Path
from typing import Any

import pandas as pd
import polars as pl


def read_excel(path: Path, **options: Any) -> pl.DataFrame:
    """
    Read an Excel sheet into a Polars frame, passing options on to pandas.

    Blank cells become null.
    """
    pdf = pd.read_excel(path, **options)

    # Going through a dict avoids a pyarrow dependency
    return pl.DataFrame(
        {
            col: [None if pd.isna(value) else value for value in values]
            for col, values in pdf.to_dict(orient="list").items()
        }
    )
