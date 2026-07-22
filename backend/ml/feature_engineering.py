import pandas as pd
import numpy as np
from .mutual_information import compute_mutual_information
from .contamination import contains_contamination


def build_features(df: pd.DataFrame, target_column: str | None = None, return_report: bool = False):
    orig = df.copy()
    cleaned = orig.copy()

    # Normalize empty strings to NaN and drop rows that are entirely empty
    cleaned = cleaned.replace(r'^\s*$', np.nan, regex=True)
    cleaned = cleaned.dropna(how="all")

    # Drop columns that are almost entirely empty (e.g., >90% missing)
    missing_frac = cleaned.isnull().mean()
    cols_to_keep = missing_frac[missing_frac < 0.9].index.tolist()
    if target_column in cleaned.columns and target_column not in cols_to_keep:
        cols_to_keep.append(target_column)
    dropped_90pct_cols = [c for c in cleaned.columns if c not in cols_to_keep]
    cleaned = cleaned.loc[:, cols_to_keep]

    # Aggressive drop: remove columns with very high missingness (>50%)
    missing_frac = cleaned.isnull().mean()
    high_missing = [column for column in missing_frac[missing_frac > 0.5].index if column != target_column]
    if high_missing:
        cleaned = cleaned.drop(columns=high_missing)

    # Drop object columns with extremely high cardinality (likely IDs)
    obj_cols = cleaned.select_dtypes(include=['object']).columns.tolist()
    nrows = len(cleaned)
    high_card_cols = []
    for c in obj_cols:
        if c == target_column:
            continue
        try:
            ratio = cleaned[c].nunique(dropna=True) / max(1, nrows)
            if ratio > 0.9:
                high_card_cols.append(c)
        except Exception:
            continue
    if high_card_cols:
        cleaned = cleaned.drop(columns=high_card_cols)

    # Attempt to parse common date columns
    for dt_col in [c for c in cleaned.columns if 'date' in c.lower() and c != target_column]:
        try:
            cleaned[dt_col] = pd.to_datetime(cleaned[dt_col], errors='coerce')
        except Exception:
            pass

    # Coerce numeric-like columns to numeric where appropriate
    for col in cleaned.columns:
        if col == target_column:
            continue
        # try to coerce object columns that look numeric
        if cleaned[col].dtype == object:
            try:
                coerced = pd.to_numeric(cleaned[col], errors='coerce')
                # if many values became numeric (more than half), keep numeric coercion
                if coerced.notna().sum() / max(1, len(coerced)) > 0.5:
                    cleaned[col] = coerced
                    continue
            except Exception:
                pass
            # leave as object for categorical handling
            continue
        try:
            cleaned[col] = pd.to_numeric(cleaned[col], errors='coerce')
        except Exception:
            pass

    # Outlier handling: winsorize numeric columns at 3*IQR
    for col in cleaned.select_dtypes(include=[np.number]).columns:
        if col == target_column:
            continue
        try:
            q1 = cleaned[col].quantile(0.25)
            q3 = cleaned[col].quantile(0.75)
            iqr = q3 - q1
            if pd.isna(iqr) or iqr == 0:
                continue
            lower = q1 - 3 * iqr
            upper = q3 + 3 * iqr
            cleaned[col] = cleaned[col].clip(lower=lower, upper=upper)
        except Exception:
            continue

    # Fill numeric NaNs with median
    num_cols = cleaned.select_dtypes(include=[np.number]).columns
    for col in num_cols:
        if col == target_column:
            continue
        median = cleaned[col].median()
        if pd.notna(median):
            cleaned[col] = cleaned[col].fillna(median)

    # Fill categorical NaNs with mode (if available)
    for col in cleaned.select_dtypes(include=['object', 'category']).columns:
        if col == target_column:
            continue
        try:
            mode = cleaned[col].mode(dropna=True)
            if not mode.empty:
                cleaned[col] = cleaned[col].fillna(mode.iloc[0])
            else:
                cleaned[col] = cleaned[col].fillna('missing')
        except Exception:
            cleaned[col] = cleaned[col].fillna('missing')

    # For object/categorical columns: fill missing and convert to category codes
    import re
    email_re = re.compile(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+")
    phone_re = re.compile(r"\b(?:\+?\d{1,3}[-.\s]?)?(?:\(\d{2,4}\)|\d{2,4})[-.\s]?\d{3,4}[-.\s]?\d{3,4}\b")
    id_re = re.compile(r"\buser[_-]?\d{2,6}\b", flags=re.IGNORECASE)

    # Mask PII and then convert categorical columns to codes
    for col in cleaned.select_dtypes(include=[object]).columns:
        if col == target_column:
            continue
        # Fill missing
        cleaned[col] = cleaned[col].fillna('missing')
        # Mask common PII patterns
        try:
            cleaned[col] = cleaned[col].astype(str)
            cleaned[col] = cleaned[col].apply(lambda v: email_re.sub('<PII_EMAIL>', v))
            cleaned[col] = cleaned[col].apply(lambda v: phone_re.sub('<PII_PHONE>', v))
            cleaned[col] = cleaned[col].apply(lambda v: id_re.sub('<PII_ID>', v))
        except Exception:
            pass
        # Convert to category codes after masking
        cleaned[col] = cleaned[col].astype('category').cat.codes

    # Count duplicates before removing
    try:
        duplicates_before = int(cleaned.duplicated().sum())
    except Exception:
        duplicates_before = 0

    # Remove exact duplicate rows
    cleaned = cleaned.drop_duplicates()

    try:
        duplicates_after = int(cleaned.duplicated().sum())
    except Exception:
        duplicates_after = 0
    duplicates_removed = max(0, duplicates_before - duplicates_after)

    # Remove low-variance features (single unique value or almost constant)
    to_drop = []
    for col in cleaned.columns:
        if col == target_column:
            continue
        try:
            nunique = cleaned[col].nunique(dropna=True)
            if nunique <= 1:
                to_drop.append(col)
            else:
                # drop if unique ratio is very small (<1%) which can lead to overfitting
                if nunique / max(1, len(cleaned)) < 0.01:
                    to_drop.append(col)
        except Exception:
            continue
    low_variance_drops = list(set(to_drop)) if to_drop else []
    if to_drop:
        cleaned = cleaned.drop(columns=list(set(to_drop)))

    # Remove highly correlated numeric features (threshold 0.95)
    numeric_cols = [column for column in cleaned.select_dtypes(include=[np.number]).columns if column != target_column]
    if len(numeric_cols) > 1:
        corr = cleaned[numeric_cols].corr().abs()
        upper = corr.where(np.triu(np.ones(corr.shape), k=1).astype(bool))
        to_remove = set()
        for col in upper.columns:
            high = [r for r in upper.index if upper.at[r, col] > 0.95]
            for r in high:
                # choose which to drop: drop the one with lower variance
                try:
                    var_col = cleaned[col].var()
                    var_r = cleaned[r].var()
                    if pd.isna(var_col) or pd.isna(var_r):
                        to_remove.add(col)
                    else:
                        if var_col < var_r:
                            to_remove.add(col)
                        else:
                            to_remove.add(r)
                except Exception:
                    to_remove.add(col)
        if to_remove:
            correlated_drops = list(to_remove)
            cleaned = cleaned.drop(columns=list(to_remove))
        else:
            correlated_drops = []
    else:
        correlated_drops = []

    # build cleaning report
    try:
        total_missing = int(orig.replace(r'^\s*$', np.nan, regex=True).isnull().sum().sum())
    except Exception:
        total_missing = int(orig.isnull().sum().sum())

    features_removed = list(set(dropped_90pct_cols + high_card_cols + low_variance_drops + correlated_drops))

    report = {
        'initial_shape': (int(orig.shape[0]), int(orig.shape[1])),
        'final_shape': (int(cleaned.shape[0]), int(cleaned.shape[1])),
        'total_missing_values': total_missing,
        'duplicates_before': duplicates_before,
        'duplicates_removed': duplicates_removed,
        'features_removed_count': len(features_removed),
        'features_removed': features_removed,
        'dropped_90pct_cols': dropped_90pct_cols,
        'high_cardinality_cols': high_card_cols,
        'low_variance_drops': low_variance_drops,
        'correlated_drops': correlated_drops
    }

    # Add feature metrics
    # recompute numeric_cols after removals
    try:
        cleaned["leakage_mutual_info"] = compute_mutual_information(cleaned, target_column)
    except Exception:
        cleaned["leakage_mutual_info"] = 0
    try:
        cleaned["contamination_flag"] = contains_contamination(cleaned, target_column)
    except Exception:
        cleaned["contamination_flag"] = False

    # recompute final shape after adding metrics
    report['final_shape'] = (int(cleaned.shape[0]), int(cleaned.shape[1]))
    if return_report:
        return cleaned, report
    return cleaned
