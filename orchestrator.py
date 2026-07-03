"""
Orchestrator - Core Agentic AI Controller
Implements a ReAct (Reason + Act) agentic loop:
  1. OBSERVE  - Load and profile the uploaded data
  2. REASON   - Decide which analysis tools to invoke
  3. ACT      - Execute selected agents/tools
  4. SYNTHESIZE - Generate final report from all findings

Author: Virothi Sai Yeswanth
"""

import time
from agents.data_loader import DataLoaderAgent
from agents.analysis import AnalysisAgent
from agents.visualization import VisualizationAgent
from agents.report import ReportAgent


class Orchestrator:
    """
    Central agent that coordinates specialist sub-agents.
    Decides the analysis plan dynamically based on data characteristics.
    """

    def __init__(self):
        self.data_loader_agent = DataLoaderAgent()
        self.analysis_agent = AnalysisAgent()
        self.visualization_agent = VisualizationAgent()
        self.report_agent = ReportAgent()
        self.agent_log = []

    # ------------------------------------------------------------------ #
    #  Logging helper                                                      #
    # ------------------------------------------------------------------ #
    def _log(self, agent: str, action: str, status: str = "✅ completed"):
        entry = {
            "agent": agent,
            "action": action,
            "status": status,
            "timestamp": time.strftime("%H:%M:%S"),
        }
        self.agent_log.append(entry)
        print(f"[{entry['timestamp']}] [{agent}] {action} — {status}")

    # ------------------------------------------------------------------ #
    #  Core reasoning step: build analysis plan from data profile          #
    # ------------------------------------------------------------------ #
    def _reason(self, profile: dict) -> dict:
        """
        Agentic reasoning: examine the data profile and decide which
        analysis tools to activate. Returns a structured plan.
        """
        col_types = profile.get("column_types", {})
        numeric_cols = [c for c, t in col_types.items() if t == "numeric"]
        categorical_cols = [c for c, t in col_types.items() if t == "categorical"]
        datetime_cols = [c for c, t in col_types.items() if t == "datetime"]

        tasks = []

        if numeric_cols:
            tasks.append("statistical_summary")
            tasks.append("outlier_detection")

        if len(numeric_cols) >= 2:
            tasks.append("correlation_analysis")

        if categorical_cols:
            tasks.append("distribution_analysis")

        if datetime_cols and numeric_cols:
            tasks.append("time_series_analysis")

        self._log(
            "Orchestrator",
            f"Reasoning complete → scheduled tasks: {tasks}",
            "🧠 reasoned",
        )

        return {
            "tasks": tasks,
            "numeric_cols": numeric_cols,
            "categorical_cols": categorical_cols,
            "datetime_cols": datetime_cols,
        }

    # ------------------------------------------------------------------ #
    #  Main pipeline                                                       #
    # ------------------------------------------------------------------ #
    def run(self, filepath: str, session_id: str) -> dict:
        self._log("Orchestrator", "Agentic pipeline started", "🚀 started")

        # ── STEP 1: OBSERVE ─────────────────────────────────────────── #
        self._log("DataLoaderAgent", "Loading and validating CSV file", "⏳ running")
        data, profile = self.data_loader_agent.load(filepath)
        self._log(
            "DataLoaderAgent",
            f"Loaded {profile['rows']:,} rows × {profile['columns']} columns",
        )

        # ── STEP 2: REASON ──────────────────────────────────────────── #
        self._log("Orchestrator", "Analysing data profile to build execution plan", "🧠 reasoning")
        plan = self._reason(profile)

        # ── STEP 3: ACT ─────────────────────────────────────────────── #
        analysis_results = {}
        for task in plan["tasks"]:
            self._log("AnalysisAgent", f"Executing tool → {task}", "⏳ running")
            result = self.analysis_agent.run_task(
                data,
                task,
                plan["numeric_cols"],
                plan["categorical_cols"],
                plan["datetime_cols"],
            )
            if result:
                analysis_results[task] = result
            self._log("AnalysisAgent", f"Tool '{task}' finished")

        # Visualizations
        self._log("VisualizationAgent", "Generating charts and visualizations", "⏳ running")
        charts = self.visualization_agent.generate(
            data,
            plan["numeric_cols"],
            plan["categorical_cols"],
            plan["datetime_cols"],
            session_id,
        )
        self._log("VisualizationAgent", f"Generated {len(charts)} charts")

        # ── STEP 4: SYNTHESIZE ──────────────────────────────────────── #
        self._log("ReportAgent", "Synthesising executive report from all findings", "⏳ running")
        report = self.report_agent.generate(profile, analysis_results, plan["tasks"])
        self._log("ReportAgent", "Executive report ready")

        self._log("Orchestrator", "Agentic pipeline complete ✓", "✅ done")

        return {
            "session_id": session_id,
            "profile": profile,
            "analysis": analysis_results,
            "charts": charts,
            "report": report,
            "agent_log": self.agent_log,
            "plan": plan["tasks"],
        }
