"""
DataLoaderAgent
Responsibility: Load, validate, and profile the uploaded CSV.
Returns a cleaned DataFrame and a metadata profile dict.

Author: Virothi Sai Yeswanth
"""

import pandas as pd
import numpy as np


class DataLoaderAgent:
    """Loads CSV data and returns a rich data profile."""

    def load(self, filepath: str):
        """
        Load a CSV file, infer column types, and build a metadata profile.
        Returns: (DataFrame, profile_dict)
        """
        df = pd.read_csv(filepath)

        # Drop fully-empty columns / rows
        df.dropna(how="all", axis=1, inplace=True)
        df.dropna(how="all", axis=0, inplace=True)

        # Try to parse date-like columns
        for col in df.columns:
            if df[col].dtype == object:
                try:
                    converted = pd.to_datetime(df[col], infer_datetime_format=True)
                    df[col] = converted
                except Exception:
                    pass

        # Classify each column
        col_types = {}
        for col in df.columns:
            if pd.api.types.is_datetime64_any_dtype(df[col]):
                col_types[col] = "datetime"
            elif pd.api.types.is_numeric_dtype(df[col]):
                col_types[col] = "numeric"
            else:
                col_types[col] = "categorical"

        # Missing value info
        missing = {
            col: int(df[col].isna().sum())
            for col in df.columns
            if df[col].isna().sum() > 0
        }

        # Build profile
        profile = {
            "rows": len(df),
            "columns": len(df.columns),
            "column_names": list(df.columns),
            "column_types": col_types,
            "missing_values": missing,
            "total_missing": int(df.isna().sum().sum()),
            "duplicate_rows": int(df.duplicated().sum()),
            "memory_kb": round(df.memory_usage(deep=True).sum() / 1024, 1),
            "numeric_column_count": sum(1 for t in col_types.values() if t == "numeric"),
            "categorical_column_count": sum(1 for t in col_types.values() if t == "categorical"),
            "datetime_column_count": sum(1 for t in col_types.values() if t == "datetime"),
        }

        return df, profile
