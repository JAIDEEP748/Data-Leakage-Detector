import pandas as pd


def find_duplicates(df: pd.DataFrame) -> dict:
    duplicate_mask = df.duplicated(keep=False)
    duplicate_count = int(duplicate_mask.sum())
    samples = []
    if duplicate_count > 0:
        samples = df[duplicate_mask].head(5).to_dict(orient="records")

    return {
        "duplicate_count": duplicate_count,
        "samples": samples
    }
