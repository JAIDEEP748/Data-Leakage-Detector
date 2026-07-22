import numpy as np
import pandas as pd
from sklearn.feature_selection import mutual_info_classif, mutual_info_regression


def compute_mutual_information(df: pd.DataFrame, target_column: str | None = None) -> pd.Series:
    if not target_column or target_column not in df.columns or df.shape[1] < 2:
        return pd.Series([0.0] * len(df), index=df.index)

    X = df.drop(columns=[target_column])
    y = df[target_column]

    if y.nunique(dropna=True) < 2:
        return pd.Series([0.0] * len(df), index=df.index)

    X_numeric = X.select_dtypes(include=[np.number]).fillna(0)
    if X_numeric.shape[1] == 0:
        return pd.Series([0.0] * len(df), index=df.index)

    if not pd.api.types.is_numeric_dtype(y):
        y = pd.factorize(y.fillna("missing"))[0]
        is_classification = True
    else:
        y = y.fillna(y.median())
        # Few distinct numeric labels are generally classification targets.
        is_classification = y.nunique() <= min(20, max(2, len(y) // 10))

    if is_classification:
        mi = mutual_info_classif(X_numeric, y, discrete_features="auto", random_state=42)
    else:
        mi = mutual_info_regression(X_numeric, y, discrete_features="auto", random_state=42)
    avg_mi = np.mean(mi)
    return pd.Series([avg_mi] * len(df), index=df.index)
