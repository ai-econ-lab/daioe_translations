"""Read Excel sheets into Polars."""

from pathlib import Path
from typing import Any

import pandas as pd
import polars as pl


def read_excel(path: Path, **options: Any) -> pl.DataFrame:
    """
    Read an Excel sheet into a Polars frame, passing options on to pandas.

    Blank text cells become null. Blank numbers stay NaN, which is how missing
    scores are written in the CSV output.
    """
    pdf = pd.read_excel(path, **options)

    # Going through a dict avoids a pyarrow dependency
    data = pdf.to_dict(orient="list")
    for col in pdf.select_dtypes(exclude="number").columns:
        data[col] = [None if pd.isna(value) else value for value in data[col]]

    return pl.DataFrame(data)
