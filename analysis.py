"""
AnalysisAgent
Responsibility: Execute statistical analysis tools on the DataFrame.
Each tool corresponds to one task in the orchestrator's plan.

Author: Virothi Sai Yeswanth
"""

import pandas as pd
import numpy as np


class AnalysisAgent:
    """Runs modular statistical analysis tools."""

    def run_task(self, df, task: str, numeric_cols, categorical_cols, datetime_cols):
        dispatch = {
            "statistical_summary": self._statistical_summary,
            "correlation_analysis": self._correlation_analysis,
            "distribution_analysis": self._distribution_analysis,
            "time_series_analysis": self._time_series_analysis,
            "outlier_detection": self._outlier_detection,
        }
        fn = dispatch.get(task)
        if fn is None:
            return {}
        try:
            return fn(df, numeric_cols, categorical_cols, datetime_cols)
        except Exception as e:
            return {"error": str(e), "type": task}

    # ── Tools ──────────────────────────────────────────────────────── #

    def _statistical_summary(self, df, numeric_cols, *_):
        if not numeric_cols:
            return {}
        desc = df[numeric_cols].describe().round(3)
        result = {}
        for col in numeric_cols:
            result[col] = {
                "count": int(desc.loc["count", col]),
                "mean": round(float(desc.loc["mean", col]), 3),
                "std": round(float(desc.loc["std", col]), 3),
                "min": round(float(desc.loc["min", col]), 3),
                "25%": round(float(desc.loc["25%", col]), 3),
                "50%": round(float(desc.loc["50%", col]), 3),
                "75%": round(float(desc.loc["75%", col]), 3),
                "max": round(float(desc.loc["max", col]), 3),
            }
        return {"type": "statistical_summary", "title": "Statistical Summary", "data": result}

    def _correlation_analysis(self, df, numeric_cols, *_):
        if len(numeric_cols) < 2:
            return {}
        corr = df[numeric_cols].corr().round(3)
        pairs = []
        for i, c1 in enumerate(numeric_cols):
            for c2 in numeric_cols[i + 1:]:
                val = corr.loc[c1, c2]
                if not np.isnan(val):
                    strength = (
                        "strong" if abs(val) >= 0.7
                        else "moderate" if abs(val) >= 0.4
                        else "weak"
                    )
                    direction = "positive" if val > 0 else "negative"
                    pairs.append({
                        "col1": c1, "col2": c2,
                        "value": round(float(val), 3),
                        "strength": strength,
                        "direction": direction,
                    })
        pairs.sort(key=lambda x: abs(x["value"]), reverse=True)
        return {
            "type": "correlation_analysis",
            "title": "Correlation Analysis",
            "matrix": {r: {c: round(float(v), 3) for c, v in row.items()}
                       for r, row in corr.to_dict().items()},
            "top_pairs": pairs[:6],
        }

    def _distribution_analysis(self, df, _, categorical_cols, *__):
        if not categorical_cols:
            return {}
        distributions = {}
        for col in categorical_cols[:4]:
            vc = df[col].value_counts().head(10)
            pct = (vc / len(df) * 100).round(1)
            distributions[col] = {
                "counts": {str(k): int(v) for k, v in vc.items()},
                "percentages": {str(k): float(v) for k, v in pct.items()},
                "unique_count": int(df[col].nunique()),
                "most_common": str(vc.index[0]) if len(vc) > 0 else "N/A",
            }
        return {
            "type": "distribution_analysis",
            "title": "Categorical Distribution",
            "data": distributions,
        }

    def _time_series_analysis(self, df, numeric_cols, _, datetime_cols):
        if not datetime_cols or not numeric_cols:
            return {}
        date_col = datetime_cols[0]
        results = {}
        for num_col in numeric_cols[:2]:
            try:
                ts = df.set_index(date_col)[num_col].resample("ME").sum().dropna()
                if len(ts) < 2:
                    continue
                trend = "increasing" if ts.iloc[-1] > ts.iloc[0] else "decreasing"
                pct_change = round(float((ts.iloc[-1] - ts.iloc[0]) / ts.iloc[0] * 100), 1)
                results[num_col] = {
                    "trend": trend,
                    "pct_change": pct_change,
                    "peak_month": str(ts.idxmax().strftime("%b %Y")),
                    "data": {str(k.strftime("%Y-%m")): round(float(v), 2)
                             for k, v in ts.items()},
                }
            except Exception:
                continue
        return {
            "type": "time_series_analysis",
            "title": "Time Series Analysis",
            "date_column": date_col,
            "series": results,
        }

    def _outlier_detection(self, df, numeric_cols, *_):
        if not numeric_cols:
            return {}
        outliers = {}
        for col in numeric_cols:
            q1 = df[col].quantile(0.25)
            q3 = df[col].quantile(0.75)
            iqr = q3 - q1
            lower = q1 - 1.5 * iqr
            upper = q3 + 1.5 * iqr
            mask = (df[col] < lower) | (df[col] > upper)
            count = int(mask.sum())
            outliers[col] = {
                "count": count,
                "percentage": round(float(count / len(df) * 100), 2),
                "lower_bound": round(float(lower), 3),
                "upper_bound": round(float(upper), 3),
                "severity": "high" if count / len(df) > 0.05 else "low",
            }
        return {
            "type": "outlier_detection",
            "title": "Outlier Detection (IQR Method)",
            "data": outliers,
        }
