/* ── DOM refs ─────────────────────────────────────────────────────── */
const dropZone     = document.getElementById('dropZone');
const fileInput    = document.getElementById('fileInput');
const fileInfo     = document.getElementById('fileInfo');
const analyzeBtn   = document.getElementById('analyzeBtn');
const uploadSection  = document.getElementById('uploadSection');
const loadingSection = document.getElementById('loadingSection');
const resultsSection = document.getElementById('resultsSection');
const agentLog     = document.getElementById('agentLog');
const progressFill = document.getElementById('progressFill');
const resetBtn     = document.getElementById('resetBtn');

let selectedFile = null;

/* ── File selection ───────────────────────────────────────────────── */
dropZone.addEventListener('click', () => fileInput.click());

fileInput.addEventListener('change', () => {
  if (fileInput.files[0]) setFile(fileInput.files[0]);
});

dropZone.addEventListener('dragover', e => {
  e.preventDefault();
  dropZone.classList.add('drag-over');
});
dropZone.addEventListener('dragleave', () => dropZone.classList.remove('drag-over'));
dropZone.addEventListener('drop', e => {
  e.preventDefault();
  dropZone.classList.remove('drag-over');
  if (e.dataTransfer.files[0]) setFile(e.dataTransfer.files[0]);
});

function setFile(file) {
  if (!file.name.endsWith('.csv')) {
    alert('Please upload a CSV file.');
    return;
  }
  selectedFile = file;
  fileInfo.textContent = `✅ ${file.name}  (${(file.size / 1024).toFixed(1)} KB)`;
  fileInfo.classList.remove('hidden');
  analyzeBtn.disabled = false;
}

/* ── Run pipeline ─────────────────────────────────────────────────── */
analyzeBtn.addEventListener('click', runPipeline);

async function runPipeline() {
  if (!selectedFile) return;

  uploadSection.classList.add('hidden');
  loadingSection.classList.remove('hidden');
  agentLog.innerHTML = '';
  progressFill.style.width = '0%';

  simulateLog();

  const formData = new FormData();
  formData.append('file', selectedFile);

  try {
    const res  = await fetch('/analyze', { method: 'POST', body: formData });
    const data = await res.json();

    if (data.error) {
      alert('Error: ' + data.error);
      resetUI();
      return;
    }

    progressFill.style.width = '100%';
    setTimeout(() => renderResults(data), 400);
  } catch (err) {
    alert('Network error. Is the Flask server running?');
    resetUI();
  }
}

/* ── Fake log animation while waiting for server ──────────────────── */
const LOG_MSGS = [
  ['Orchestrator', 'Starting agentic pipeline…'],
  ['DataLoaderAgent', 'Loading and validating CSV…'],
  ['DataLoaderAgent', 'Profiling column types…'],
  ['Orchestrator', 'Reasoning about analysis plan…'],
  ['AnalysisAgent', 'Running statistical_summary…'],
  ['AnalysisAgent', 'Running correlation_analysis…'],
  ['AnalysisAgent', 'Running outlier_detection…'],
  ['VisualizationAgent', 'Generating charts…'],
  ['ReportAgent', 'Synthesising executive report…'],
];

function simulateLog() {
  let i = 0;
  const interval = setInterval(() => {
    if (i >= LOG_MSGS.length) { clearInterval(interval); return; }
    addLogEntry(LOG_MSGS[i][0], LOG_MSGS[i][1], '⏳ running');
    progressFill.style.width = `${Math.round((i + 1) / LOG_MSGS.length * 90)}%`;
    i++;
  }, 600);
}

function addLogEntry(agent, action, status) {
  const el = document.createElement('div');
  el.className = 'log-entry';
  const now = new Date().toTimeString().slice(0, 8);
  el.innerHTML = `
    <span class="agent-name">${agent}</span>
    <span class="log-action">${action}</span>
    <span class="log-time">${now}</span>`;
  agentLog.appendChild(el);
  agentLog.scrollTop = agentLog.scrollHeight;
}

/* ── Render results ───────────────────────────────────────────────── */
function renderResults(data) {
  loadingSection.classList.add('hidden');
  resultsSection.classList.remove('hidden');

  renderStats(data.profile);
  renderReport(data.report);
  renderAgentLog(data.agent_log);
  renderCharts(data.charts);
  renderAnalysis(data.analysis);

  resultsSection.scrollIntoView({ behavior: 'smooth' });
}

function renderStats(p) {
  const grid = document.getElementById('statsGrid');
  const cards = [
    { icon: '📄', value: p.rows.toLocaleString(), label: 'Total Rows' },
    { icon: '📋', value: p.columns, label: 'Columns' },
    { icon: '🔢', value: p.numeric_column_count, label: 'Numeric Cols' },
    { icon: '🏷️', value: p.categorical_column_count, label: 'Categorical Cols' },
    { icon: '⚠️', value: p.total_missing, label: 'Missing Values' },
    { icon: '🗂️', value: p.duplicate_rows, label: 'Duplicate Rows' },
  ];
  grid.innerHTML = cards.map(c => `
    <div class="stat-card">
      <div class="stat-icon">${c.icon}</div>
      <div class="stat-value">${c.value}</div>
      <div class="stat-label">${c.label}</div>
    </div>`).join('');
}

function renderReport(report) {
  const el = document.getElementById('reportContent');
  el.innerHTML = report.sections.map(s => `
    <div class="report-section">
      <h3>${s.heading}</h3>
      <p>${s.content}</p>
    </div>`).join('');
}

function renderAgentLog(logs) {
  const el = document.getElementById('finalAgentLog');
  el.innerHTML = logs.map(l => `
    <div class="log-final-row">
      <span class="agent">${l.agent}</span>
      <span>${l.action}</span>
      <span class="status-ok">${l.status}</span>
      <span class="ts">${l.timestamp}</span>
    </div>`).join('');
}

function renderCharts(charts) {
  const grid = document.getElementById('chartsGrid');
  if (!charts || !charts.length) {
    grid.innerHTML = '<p style="color:var(--muted)">No charts generated.</p>';
    return;
  }
  grid.innerHTML = charts.map(c => `
    <div class="chart-item">
      <div class="chart-title">${c.title}</div>
      <img src="data:image/png;base64,${c.image}" alt="${c.title}" loading="lazy"/>
    </div>`).join('');
}

function renderAnalysis(analysis) {
  const el = document.getElementById('analysisSection');
  let html = '';

  // Statistical summary table
  if (analysis.statistical_summary) {
    const data = analysis.statistical_summary.data;
    const cols = Object.keys(data);
    html += `
      <div class="card analysis-card">
        <h2>📈 Statistical Summary</h2>
        <table>
          <thead>
            <tr><th>Column</th><th>Count</th><th>Mean</th><th>Std Dev</th>
                <th>Min</th><th>Median</th><th>Max</th></tr>
          </thead>
          <tbody>
            ${cols.map(col => {
              const s = data[col];
              return `<tr>
                <td><strong>${col}</strong></td>
                <td>${s.count.toLocaleString()}</td>
                <td>${s.mean.toLocaleString()}</td>
                <td>${s.std.toLocaleString()}</td>
                <td>${s.min.toLocaleString()}</td>
                <td>${s['50%'].toLocaleString()}</td>
                <td>${s.max.toLocaleString()}</td>
              </tr>`;
            }).join('')}
          </tbody>
        </table>
      </div>`;
  }

  // Correlation top pairs
  if (analysis.correlation_analysis) {
    const pairs = analysis.correlation_analysis.top_pairs || [];
    html += `
      <div class="card analysis-card">
        <h2>🔗 Top Correlations</h2>
        <table>
          <thead><tr><th>Column A</th><th>Column B</th><th>r value</th><th>Strength</th><th>Direction</th></tr></thead>
          <tbody>
            ${pairs.map(p => `
              <tr>
                <td>${p.col1}</td><td>${p.col2}</td>
                <td><strong>${p.value}</strong></td>
                <td><span class="tag tag-${p.strength}">${p.strength}</span></td>
                <td>${p.direction}</td>
              </tr>`).join('')}
          </tbody>
        </table>
      </div>`;
  }

  // Outlier table
  if (analysis.outlier_detection) {
    const data = analysis.outlier_detection.data;
    const cols = Object.keys(data);
    html += `
      <div class="card analysis-card">
        <h2>⚠️ Outlier Detection</h2>
        <table>
          <thead><tr><th>Column</th><th>Outlier Count</th><th>Percentage</th><th>Lower Bound</th><th>Upper Bound</th><th>Severity</th></tr></thead>
          <tbody>
            ${cols.map(col => {
              const o = data[col];
              return `<tr>
                <td><strong>${col}</strong></td>
                <td>${o.count}</td>
                <td>${o.percentage}%</td>
                <td>${o.lower_bound}</td>
                <td>${o.upper_bound}</td>
                <td><span class="tag tag-${o.severity}">${o.severity}</span></td>
              </tr>`;
            }).join('')}
          </tbody>
        </table>
      </div>`;
  }

  el.innerHTML = html;
}

/* ── Reset ────────────────────────────────────────────────────────── */
resetBtn.addEventListener('click', resetUI);

function resetUI() {
  selectedFile = null;
  fileInput.value = '';
  fileInfo.classList.add('hidden');
  analyzeBtn.disabled = true;
  loadingSection.classList.add('hidden');
  resultsSection.classList.add('hidden');
  uploadSection.classList.remove('hidden');
  window.scrollTo({ top: 0, behavior: 'smooth' });
}
