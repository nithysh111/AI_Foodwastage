"""Validate feature matrix before model inference."""

from __future__ import annotations

import math

import numpy as np
import pandas as pd


class FeatureValidationError(Exception):
    pass


def validate_model_features(df: pd.DataFrame, expected_features: list[str]) -> pd.DataFrame:
    expected_count = len(expected_features)
    received_count = len(df.columns)

    if received_count != expected_count:
        raise FeatureValidationError(
            f"Model requires {expected_count} features but received {received_count}."
        )

    missing = [f for f in expected_features if f not in df.columns]
    if missing:
        raise FeatureValidationError(f"Missing required features: {missing}")

    unexpected = [c for c in df.columns if c not in expected_features]
    if unexpected:
        raise FeatureValidationError(f"Unexpected feature columns: {unexpected}")

    ordered = df[expected_features].copy()

    for col in expected_features:
        if not pd.api.types.is_numeric_dtype(ordered[col]):
            try:
                ordered[col] = pd.to_numeric(ordered[col], errors="raise")
            except Exception as exc:
                raise FeatureValidationError(f"Feature '{col}' must be numeric.") from exc

    if ordered.isna().any().any():
        nan_cols = ordered.columns[ordered.isna().any()].tolist()
        raise FeatureValidationError(f"NaN values found in features: {nan_cols}")

    values = ordered.to_numpy(dtype=float)
    if not np.isfinite(values).all():
        raise FeatureValidationError("Infinite values found in feature matrix.")

    return ordered
