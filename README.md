# 🤖 Agentic AI Data Analyst

A multi-agent AI system that autonomously analyses CSV datasets using a **ReAct (Reason + Act)** agentic architecture. Built with Python 3.12, Flask, Pandas, and Matplotlib.

**Author:** Virothi Sai Yeswanth  
**Internship:** Agentic AI – Summer 2024

---

## 🏗️ Architecture

```
User (CSV Upload)
       │
       ▼
┌─────────────────────────────────────────────┐
│            Flask API  (app.py)              │
└───────────────────┬─────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────────┐
│         Orchestrator  (orchestrator.py)     │
│                                             │
│  OBSERVE → REASON → ACT → SYNTHESIZE       │
│                                             │
│  ┌──────────────┐  ┌──────────────────────┐│
│  │DataLoaderAgent│  │   AnalysisAgent      ││
│  │ Load & Profile│  │ statistical_summary  ││
│  └──────────────┘  │ correlation_analysis  ││
│                    │ distribution_analysis ││
│  ┌──────────────┐  │ time_series_analysis  ││
│  │  ReportAgent  │  │ outlier_detection     ││
│  │ExecutiveSummary│  └──────────────────────┘│
│  └──────────────┘                           │
│                    ┌──────────────────────┐ │
│                    │VisualizationAgent    │ │
│                    │ Histograms, Heatmap  │ │
│                    │ Box plots, Scatter   │ │
│                    └──────────────────────┘ │
└─────────────────────────────────────────────┘
                    │
                    ▼
         JSON Results → Frontend
```

### Agentic Pattern — ReAct Loop
| Step | Agent | Action |
|------|-------|--------|
| **OBSERVE** | DataLoaderAgent | Load CSV, detect column types, profile data |
| **REASON** | Orchestrator | Examine profile, decide which tools to activate |
| **ACT** | AnalysisAgent + VisualizationAgent | Execute analysis tools |
| **SYNTHESIZE** | ReportAgent | Aggregate findings into executive report |

---

## 📁 Project Structure

```
agentic_data_analyst/
├── app.py                   # Flask application entry point
├── config.py                # App configuration
├── orchestrator.py          # ReAct agentic loop controller
├── agents/
│   ├── __init__.py
│   ├── data_loader.py       # CSV loading & profiling agent
│   ├── analysis.py          # Statistical analysis agent (5 tools)
│   ├── visualization.py     # Chart generation agent
│   └── report.py            # Executive report synthesis agent
├── templates/
│   └── index.html           # Frontend UI
├── static/
│   ├── style.css            # Styling
│   ├── script.js            # Frontend logic
│   └── sample_sales.csv     # Demo dataset (300 rows)
├── sample_data/
│   └── sample_sales.csv     # Same demo dataset
├── uploads/                 # Temp folder (auto-created, gitignored)
├── requirements.txt
├── .gitignore
└── README.md
```

---

## 🚀 Local Setup (VS Code)

### Prerequisites
- Python 3.12 installed
- VS Code with Python extension

### Step-by-step

```bash
# 1. Clone or unzip the project
cd agentic_data_analyst

# 2. Create virtual environment
python -m venv venv

# 3. Activate (Windows)
venv\Scripts\activate

# 3. Activate (Mac / Linux)
source venv/bin/activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Run the app
python app.py
```

Open your browser at: **http://localhost:5000**

---

## 🧪 Usage

1. Open **http://localhost:5000**
2. Upload any CSV file — or use the **sample_sales.csv** download link
3. Click **Run Agent Pipeline**
4. Watch the agent activity log in real-time
5. View charts, statistics, correlation matrix, and executive report

---

## 📊 Analysis Tools

| Tool | Description |
|------|-------------|
| `statistical_summary` | Mean, std, min/max, quartiles for all numeric columns |
| `correlation_analysis` | Pearson correlation matrix + top correlated pairs |
| `distribution_analysis` | Value counts & percentages for categorical columns |
| `time_series_analysis` | Monthly aggregation + trend detection |
| `outlier_detection` | IQR-based outlier detection with severity rating |

---

## 🌐 Pushing to GitHub

### First time setup

```bash
# Install Git from https://git-scm.com/
git init
git add .
git commit -m "Initial commit: Agentic AI Data Analyst"

# On GitHub: create new repo (no README), then:
git remote add origin https://github.com/YOUR_USERNAME/agentic-data-analyst.git
git branch -M main
git push -u origin main
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.12, Flask 3.0 |
| Data Analysis | Pandas 2.2, NumPy 1.26 |
| Visualisation | Matplotlib 3.9 |
| Frontend | HTML5, CSS3, Vanilla JS |
| Architecture | Multi-Agent System (ReAct) |

---

## 📝 License
MIT — free to use and modify.
