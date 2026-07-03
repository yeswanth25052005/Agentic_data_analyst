"""
VisualizationAgent
Responsibility: Generate matplotlib charts and return them as base64 PNG strings
so the frontend can render them directly without saving to disk.

Author: Virothi Sai Yeswanth
"""

import io
import base64
import matplotlib
matplotlib.use("Agg")  # Non-interactive backend (required for Flask)
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd

PALETTE = ["#4F8EF7", "#34C988", "#F7934F", "#E95B6E", "#9B7FE8", "#F7D94F"]
BG = "#F8FAFC"
GRID = "#E2E8F0"


def _fig_to_b64(fig) -> str:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=120, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    buf.seek(0)
    return base64.b64encode(buf.read()).decode("utf-8")


class VisualizationAgent:
    """Generates a suite of charts tailored to the data types present."""

    def generate(self, df, numeric_cols, categorical_cols, datetime_cols, session_id):
        charts = []

        # 1. Histogram for each numeric column (max 4)
        for col in numeric_cols[:4]:
            charts.append(self._histogram(df, col))

        # 2. Bar charts for categorical columns (max 2)
        for col in categorical_cols[:2]:
            charts.append(self._bar_chart(df, col))

        # 3. Correlation heatmap
        if len(numeric_cols) >= 2:
            charts.append(self._heatmap(df, numeric_cols))

        # 4. Time-series line chart
        if datetime_cols and numeric_cols:
            charts.append(self._time_series(df, datetime_cols[0], numeric_cols[:2]))

        # 5. Box plots for outlier visualisation
        if numeric_cols:
            charts.append(self._boxplot(df, numeric_cols[:6]))

        # 6. Scatter matrix (if 2-4 numeric cols)
        if 2 <= len(numeric_cols) <= 4:
            charts.append(self._scatter(df, numeric_cols))

        return [c for c in charts if c]  # remove any None

    # ── Individual chart helpers ─────────────────────────────────────── #

    def _histogram(self, df, col):
        try:
            fig, ax = plt.subplots(figsize=(6, 4), facecolor=BG)
            ax.set_facecolor(BG)
            data = df[col].dropna()
            ax.hist(data, bins=20, color=PALETTE[0], edgecolor="white", linewidth=0.5)
            ax.set_title(f"Distribution of {col}", fontsize=13, fontweight="bold", pad=12)
            ax.set_xlabel(col)
            ax.set_ylabel("Frequency")
            ax.yaxis.grid(True, color=GRID, linewidth=0.7)
            ax.set_axisbelow(True)
            ax.spines[["top", "right"]].set_visible(False)
            # Annotate mean
            mean_val = data.mean()
            ax.axvline(mean_val, color=PALETTE[3], linewidth=1.8, linestyle="--",
                       label=f"Mean: {mean_val:.2f}")
            ax.legend(fontsize=9)
            return {"title": f"Distribution — {col}", "image": _fig_to_b64(fig), "type": "histogram"}
        except Exception as e:
            return None

    def _bar_chart(self, df, col):
        try:
            vc = df[col].value_counts().head(10)
            fig, ax = plt.subplots(figsize=(6, 4), facecolor=BG)
            ax.set_facecolor(BG)
            bars = ax.bar(range(len(vc)), vc.values,
                          color=PALETTE[:len(vc)], edgecolor="white")
            ax.set_xticks(range(len(vc)))
            ax.set_xticklabels(vc.index, rotation=30, ha="right", fontsize=9)
            ax.set_title(f"Distribution of {col}", fontsize=13, fontweight="bold", pad=12)
            ax.set_ylabel("Count")
            ax.yaxis.grid(True, color=GRID, linewidth=0.7)
            ax.set_axisbelow(True)
            ax.spines[["top", "right"]].set_visible(False)
            for bar, val in zip(bars, vc.values):
                ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.3,
                        str(val), ha="center", va="bottom", fontsize=8)
            return {"title": f"Bar Chart — {col}", "image": _fig_to_b64(fig), "type": "bar"}
        except Exception:
            return None

    def _heatmap(self, df, numeric_cols):
        try:
            corr = df[numeric_cols].corr()
            n = len(numeric_cols)
            fig, ax = plt.subplots(figsize=(max(5, n), max(4, n - 1)), facecolor=BG)
            ax.set_facecolor(BG)
            im = ax.imshow(corr.values, cmap="RdYlGn", vmin=-1, vmax=1, aspect="auto")
            plt.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
            ax.set_xticks(range(n))
            ax.set_yticks(range(n))
            ax.set_xticklabels(numeric_cols, rotation=35, ha="right", fontsize=9)
            ax.set_yticklabels(numeric_cols, fontsize=9)
            for i in range(n):
                for j in range(n):
                    val = corr.values[i, j]
                    ax.text(j, i, f"{val:.2f}", ha="center", va="center",
                            fontsize=8, color="black" if abs(val) < 0.7 else "white")
            ax.set_title("Correlation Heatmap", fontsize=13, fontweight="bold", pad=12)
            return {"title": "Correlation Heatmap", "image": _fig_to_b64(fig), "type": "heatmap"}
        except Exception:
            return None

    def _time_series(self, df, date_col, numeric_cols):
        try:
            fig, ax = plt.subplots(figsize=(8, 4), facecolor=BG)
            ax.set_facecolor(BG)
            for i, col in enumerate(numeric_cols):
                ts = df.set_index(date_col)[col].resample("ME").sum().dropna()
                if len(ts) < 2:
                    continue
                ax.plot(ts.index, ts.values, color=PALETTE[i], linewidth=2,
                        marker="o", markersize=4, label=col)
            ax.set_title("Time Series Trend", fontsize=13, fontweight="bold", pad=12)
            ax.set_ylabel("Value")
            ax.yaxis.grid(True, color=GRID, linewidth=0.7)
            ax.set_axisbelow(True)
            ax.spines[["top", "right"]].set_visible(False)
            ax.legend(fontsize=9)
            fig.autofmt_xdate()
            return {"title": "Time Series Trend", "image": _fig_to_b64(fig), "type": "line"}
        except Exception:
            return None

    def _boxplot(self, df, numeric_cols):
        try:
            data = [df[col].dropna().values for col in numeric_cols]
            fig, ax = plt.subplots(figsize=(max(6, len(numeric_cols) * 1.2), 4), facecolor=BG)
            ax.set_facecolor(BG)
            bp = ax.boxplot(data, patch_artist=True, notch=False,
                            medianprops=dict(color="white", linewidth=2))
            for patch, color in zip(bp["boxes"], PALETTE * 10):
                patch.set_facecolor(color)
                patch.set_alpha(0.8)
            ax.set_xticks(range(1, len(numeric_cols) + 1))
            ax.set_xticklabels(numeric_cols, rotation=25, ha="right", fontsize=9)
            ax.set_title("Box Plot — Outlier Visualisation", fontsize=13, fontweight="bold", pad=12)
            ax.yaxis.grid(True, color=GRID, linewidth=0.7)
            ax.set_axisbelow(True)
            ax.spines[["top", "right"]].set_visible(False)
            return {"title": "Box Plot", "image": _fig_to_b64(fig), "type": "box"}
        except Exception:
            return None

    def _scatter(self, df, numeric_cols):
        try:
            x_col, y_col = numeric_cols[0], numeric_cols[1]
            fig, ax = plt.subplots(figsize=(6, 4), facecolor=BG)
            ax.set_facecolor(BG)
            ax.scatter(df[x_col], df[y_col], alpha=0.5, color=PALETTE[1],
                       edgecolors="white", linewidth=0.4, s=40)
            ax.set_xlabel(x_col)
            ax.set_ylabel(y_col)
            ax.set_title(f"{x_col} vs {y_col}", fontsize=13, fontweight="bold", pad=12)
            ax.yaxis.grid(True, color=GRID, linewidth=0.7)
            ax.xaxis.grid(True, color=GRID, linewidth=0.7)
            ax.set_axisbelow(True)
            ax.spines[["top", "right"]].set_visible(False)
            # Trend line
            try:
                m, b = np.polyfit(df[x_col].dropna(), df[y_col].dropna(), 1)
                x_line = np.linspace(df[x_col].min(), df[x_col].max(), 100)
                ax.plot(x_line, m * x_line + b, color=PALETTE[3], linewidth=1.5,
                        linestyle="--", label="Trend")
                ax.legend(fontsize=9)
            except Exception:
                pass
            return {"title": f"Scatter — {x_col} vs {y_col}", "image": _fig_to_b64(fig), "type": "scatter"}
        except Exception:
            return None
