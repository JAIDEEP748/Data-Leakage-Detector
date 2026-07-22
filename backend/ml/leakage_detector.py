import numpy as np


def detect_leakage(df, duplicate_count: int = 0):
    leakage_score = 0.0
    reasons = []

    if "contamination_flag" in df.columns and df["contamination_flag"].any():
        leakage_score += 0.5
        reasons.append("Potential target leakage or contamination detected")

    if "leakage_mutual_info" in df.columns:
        avg_info = float(df["leakage_mutual_info"].mean())
        if avg_info > 0.5:
            leakage_score += 0.3
            reasons.append("High mutual information suggests strong correlation between features and target")
        elif avg_info > 0.2:
            leakage_score += 0.15
            reasons.append("Moderate mutual information between features and target")

    if duplicate_count > 0:
        leakage_score += 0.2
        reasons.append("Duplicate rows may indicate data leakage or reuse")

    leakage_score = min(leakage_score, 1.0)

    return {
        "leakage_score": leakage_score,
        "reasons": reasons
    }
