import pandas as pd


def contains_contamination(df: pd.DataFrame, target_column: str | None = None) -> pd.Series:
    if not target_column or target_column not in df.columns:
        return pd.Series([False] * len(df), index=df.index)

    target_key = target_column.lower().replace(" ", "_")
    contamination_columns = [
        col for col in df.columns
        if col != target_column and target_key in col.lower().replace(" ", "_")
    ]
    flags = pd.Series([False] * len(df), index=df.index)
    for col in contamination_columns:
        flags |= df[col].notna()
    return flags
