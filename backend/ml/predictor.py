import pandas as pd
import numpy as np
from .feature_engineering import build_features
from .leakage_detector import detect_leakage
from .duplicate_checker import find_duplicates


def analyze_leakage(dataset: pd.DataFrame, target_column: str | None = None) -> dict:
    if dataset.empty:
        return {
            "status": "error",
            "message": "Dataset is empty",
            "leakage_score": 0,
            "details": []
        }

    if target_column and target_column not in dataset.columns:
        raise ValueError("Selected target column was not found in the dataset")

    raw_duplicates = find_duplicates(dataset)
    cleaned_result = build_features(dataset, target_column=target_column, return_report=True)
    if isinstance(cleaned_result, tuple):
        cleaned, cleaning_report = cleaned_result
    else:
        cleaned = cleaned_result
        cleaning_report = {}
    leakage_info = detect_leakage(cleaned, raw_duplicates.get("duplicate_count", 0))

    summary = {
        "status": "success",
        "num_rows": int(cleaned.shape[0]),
        "num_columns": int(cleaned.shape[1]),
        "target_column": target_column,
        "duplicate_rows": int(raw_duplicates.get("duplicate_count", 0)),
        "leakage_score": float(leakage_info.get("leakage_score", 0.0)),
        "leakage_reasons": leakage_info.get("reasons", []),
        "duplicate_samples": raw_duplicates.get("samples", [])
    }
    # attach cleaning report if available
    if cleaning_report:
        summary['cleaning_report'] = cleaning_report
    return summary
