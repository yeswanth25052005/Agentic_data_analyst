"""
ReportAgent
Responsibility: Synthesise all analysis findings into a structured
executive report with natural language insights.

Author: Virothi Sai Yeswanth
"""


class ReportAgent:
    """Generates an executive summary from the orchestrator's aggregated results."""

    def generate(self, profile: dict, analysis_results: dict, tasks: list) -> dict:
        sections = []

        # ── Data Overview ────────────────────────────────────────────── #
        sections.append({
            "heading": "📊 Data Overview",
            "content": (
                f"The uploaded dataset contains {profile['rows']:,} rows and "
                f"{profile['columns']} columns. "
                f"Column breakdown: {profile['numeric_column_count']} numeric, "
                f"{profile['categorical_column_count']} categorical, "
                f"and {profile['datetime_column_count']} datetime column(s). "
                + (f"There are {profile['total_missing']} missing value(s) across the dataset. "
                   if profile['total_missing'] > 0 else "The dataset has no missing values. ")
                + (f"{profile['duplicate_rows']} duplicate row(s) were detected."
                   if profile['duplicate_rows'] > 0 else "No duplicate rows were found.")
            )
        })

        # ── Statistical Insights ──────────────────────────────────────── #
        if "statistical_summary" in analysis_results:
            stats = analysis_results["statistical_summary"].get("data", {})
            insights = []
            for col, s in stats.items():
                spread = "high" if s["std"] / (abs(s["mean"]) + 1e-9) > 0.5 else "low"
                insights.append(
                    f"{col}: mean = {s['mean']:,.2f}, range [{s['min']:,.2f} – {s['max']:,.2f}], "
                    f"std dev = {s['std']:,.2f} ({spread} variability)."
                )
            sections.append({
                "heading": "📈 Statistical Insights",
                "content": " ".join(insights)
            })

        # ── Correlation Findings ────────────────────────────────────────#
        if "correlation_analysis" in analysis_results:
            pairs = analysis_results["correlation_analysis"].get("top_pairs", [])
            if pairs:
                top = pairs[0]
                insight = (
                    f"The strongest relationship is between '{top['col1']}' and '{top['col2']}' "
                    f"(r = {top['value']:.2f}, {top['strength']} {top['direction']} correlation). "
                )
                if len(pairs) > 1:
                    sec = pairs[1]
                    insight += (
                        f"'{sec['col1']}' and '{sec['col2']}' also show a "
                        f"{sec['strength']} {sec['direction']} correlation (r = {sec['value']:.2f})."
                    )
                sections.append({
                    "heading": "🔗 Correlation Findings",
                    "content": insight
                })

        # ── Categorical Distribution ────────────────────────────────────#
        if "distribution_analysis" in analysis_results:
            dist_data = analysis_results["distribution_analysis"].get("data", {})
            lines = []
            for col, info in dist_data.items():
                lines.append(
                    f"'{col}' has {info['unique_count']} unique categories; "
                    f"the most common value is '{info['most_common']}'."
                )
            if lines:
                sections.append({
                    "heading": "🏷️ Categorical Insights",
                    "content": " ".join(lines)
                })

        # ── Time Series ────────────────────────────────────────────────#
        if "time_series_analysis" in analysis_results:
            ts_data = analysis_results["time_series_analysis"]
            series = ts_data.get("series", {})
            lines = []
            for col, info in series.items():
                direction = "upward" if info["trend"] == "increasing" else "downward"
                lines.append(
                    f"'{col}' shows an {direction} trend with a "
                    f"{abs(info['pct_change']):.1f}% change over the period. "
                    f"Peak activity was in {info['peak_month']}."
                )
            if lines:
                sections.append({
                    "heading": "📅 Time Series Trends",
                    "content": " ".join(lines)
                })

        # ── Outlier Summary ────────────────────────────────────────────#
        if "outlier_detection" in analysis_results:
            outlier_data = analysis_results["outlier_detection"].get("data", {})
            high = [c for c, v in outlier_data.items() if v["severity"] == "high"]
            low = [c for c, v in outlier_data.items() if v["severity"] == "low" and v["count"] > 0]
            clean = [c for c, v in outlier_data.items() if v["count"] == 0]
            parts = []
            if high:
                parts.append(f"High outlier rate detected in: {', '.join(high)} — review recommended.")
            if low:
                parts.append(f"Minor outliers in: {', '.join(low)}.")
            if clean:
                parts.append(f"No outliers detected in: {', '.join(clean)}.")
            sections.append({
                "heading": "⚠️ Outlier Analysis",
                "content": " ".join(parts) if parts else "Outlier analysis complete."
            })

        # ── Recommendations ─────────────────────────────────────────── #
        recs = self._recommendations(profile, analysis_results)
        sections.append({"heading": "💡 Recommendations", "content": recs})

        return {
            "title": "Executive Analysis Report",
            "sections": sections,
            "tasks_executed": tasks,
            "agent_count": 4,
        }

    def _recommendations(self, profile, analysis_results) -> str:
        recs = []

        if profile["total_missing"] > 0:
            recs.append("Handle missing values using imputation (mean/median) or removal before further modelling.")

        if profile["duplicate_rows"] > 0:
            recs.append("Remove duplicate rows to prevent bias in downstream analysis.")

        if "correlation_analysis" in analysis_results:
            pairs = analysis_results["correlation_analysis"].get("top_pairs", [])
            strong = [p for p in pairs if p["strength"] == "strong"]
            if strong:
                recs.append(
                    f"Strong correlations detected — consider dimensionality reduction "
                    f"(e.g. PCA) to address multicollinearity before building ML models."
                )

        if "outlier_detection" in analysis_results:
            high_outlier_cols = [
                c for c, v in analysis_results["outlier_detection"].get("data", {}).items()
                if v["severity"] == "high"
            ]
            if high_outlier_cols:
                recs.append(
                    f"Apply Winsorization or log-transformation to "
                    f"{', '.join(high_outlier_cols)} to reduce outlier impact."
                )

        recs.append("Use Power BI or Tableau to build an interactive dashboard from these findings.")
        recs.append("Consider time-based cross-validation if building predictive models on this data.")

        return " | ".join(recs) if recs else "Dataset is clean and ready for modelling."
