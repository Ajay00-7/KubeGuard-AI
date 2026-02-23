const API_BASE_URL = 'http://localhost:8000';

// DOM Elements
const e_val_cpu = document.getElementById('val-cpu');
const e_val_memory = document.getElementById('val-memory');
const e_val_restarts = document.getElementById('val-restarts');
const e_val_error = document.getElementById('val-error');
const e_trend_cpu = document.getElementById('trend-cpu');
const e_val_score = document.getElementById('val-score');
const e_score_bar = document.getElementById('score-bar');
const e_healing_body = document.getElementById('healing-body');
const e_anomalies_body = document.getElementById('anomalies-body');
const e_ai_status = document.getElementById('ai-model-status');
const e_page_title = document.getElementById('page-title');

// View Containers
const views = {
    'overview': document.getElementById('view-overview'),
    'anomalies': document.getElementById('view-anomalies'),
    'healing': document.getElementById('view-overview'), // Reusing overview for now to show table
    'settings': document.getElementById('view-settings')
};

// Nav Links
const navLinks = {
    'overview': document.getElementById('nav-overview'),
    'anomalies': document.getElementById('nav-anomalies'),
    'healing': document.getElementById('nav-healing'),
    'settings': document.getElementById('nav-settings')
};

// Navigation Logic
function switchView(viewName, title) {
    // Update Title
    e_page_title.textContent = title;

    // Hide all views & remove actives
    Object.keys(views).forEach(k => {
        if (views[k]) views[k].style.display = 'none';
        if (navLinks[k]) navLinks[k].classList.remove('active');
    });

    // Show target view & set active
    if (views[viewName]) {
        views[viewName].style.display = 'grid'; // because we use grid for dash
    }
    if (navLinks[viewName]) {
        navLinks[viewName].classList.add('active');
    }
}

navLinks['overview'].addEventListener('click', (e) => { e.preventDefault(); switchView('overview', 'Cluster Overview'); });
navLinks['anomalies'].addEventListener('click', (e) => { e.preventDefault(); switchView('anomalies', 'Anomaly History'); });
navLinks['healing'].addEventListener('click', (e) => { e.preventDefault(); switchView('healing', 'Auto-Healing Actions'); });
navLinks['settings'].addEventListener('click', (e) => { e.preventDefault(); switchView('settings', 'System Settings'); });

// Helper to format timestamps
function formatTime(isoString) {
    const d = new Date(isoString);
    return d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' });
}

async function fetchMetrics() {
    try {
        const res = await fetch(`${API_BASE_URL}/metrics`);
        const json = await res.json();
        if (json.status === 'success') {
            const data = json.data;
            e_val_cpu.textContent = `${data.cpu_usage_percent}%`;
            e_val_memory.textContent = `${data.memory_usage_percent}%`;
            e_val_restarts.textContent = data.pod_restarts;
            e_val_error.textContent = `${(data.error_rate * 100).toFixed(1)}%`;

            // Dynamic styling based on values
            if (data.cpu_usage_percent > 85) e_val_cpu.style.color = 'var(--accent-danger)';
            else if (data.cpu_usage_percent > 65) e_val_cpu.style.color = 'var(--accent-warning)';
            else e_val_cpu.style.color = '';
        }
    } catch (e) {
        console.error("Failed to fetch metrics", e);
    }
}

async function fetchAnomalies() {
    try {
        const res = await fetch(`${API_BASE_URL}/anomalies`);
        const json = await res.json();

        if (json.status === 'success' && json.data.length > 0) {
            // Get the most recent anomaly to represent the score
            const latest = json.data[0];
            const score = latest.anomaly_score.toFixed(2);
            e_val_score.textContent = score;

            // Score ranges from 0 to 1 usually
            const percentage = Math.min(Math.max(score * 100, 0), 100);
            e_score_bar.style.width = `${percentage}%`;

            if (score > 0.7) {
                e_ai_status.textContent = 'Anomaly Detected';
                e_ai_status.className = 'badge badge-danger';
                e_val_score.style.color = 'var(--accent-danger)';
            } else {
                e_ai_status.textContent = 'Healthy';
                e_ai_status.className = 'badge badge-success';
                e_val_score.style.color = 'var(--accent-success)';
            }

            // Populate Anomalies Table
            const tbody = document.getElementById('anomalies-body');
            if (tbody) {
                tbody.innerHTML = '';
                json.data.forEach(item => {
                    const tr = document.createElement('tr');
                    tr.innerHTML = `
                        <td>${formatTime(item.timestamp)}</td>
                        <td><strong>${item.service}</strong></td>
                        <td style="color: ${item.anomaly_score > 0.7 ? 'var(--accent-danger)' : 'var(--text-primary)'}">${item.anomaly_score.toFixed(2)}</td>
                        <td>${item.metrics.cpu}%</td>
                        <td>${item.metrics.memory}%</td>
                    `;
                    tbody.appendChild(tr);
                });
            }
        }
    } catch (e) {
        console.error("Failed to fetch anomalies", e);
    }
}

async function fetchHealingHistory() {
    try {
        const res = await fetch(`${API_BASE_URL}/healing-history`);
        const json = await res.json();

        if (json.status === 'success') {
            e_healing_body.innerHTML = '';
            json.data.forEach(item => {
                const tr = document.createElement('tr');
                const statusColor = item.status === 'success' ? 'var(--accent-success)' : 'var(--accent-danger)';
                tr.innerHTML = `
                    <td>${formatTime(item.timestamp)}</td>
                    <td><strong>${item.action.toUpperCase()}</strong></td>
                    <td><code>${item.target}</code></td>
                    <td style="color: ${statusColor}">${item.status}</td>
                `;
                e_healing_body.appendChild(tr);
            });
        }
    } catch (e) {
        console.error("Failed to fetch healing history", e);
    }
}

async function retrainModel() {
    const btn = document.getElementById('btn-retrain');
    btn.textContent = "Retraining...";
    btn.disabled = true;

    try {
        await fetch(`${API_BASE_URL}/retrain-model`, { method: 'POST' });
        setTimeout(() => {
            btn.textContent = "Retrain AI Model";
            btn.disabled = false;
        }, 2000);
        refreshAll();
    } catch (e) {
        btn.textContent = "Error";
        console.error(e);
    }
}

function refreshAll() {
    fetchMetrics();
    fetchAnomalies();
    fetchHealingHistory();
}

// Event Listeners
document.getElementById('btn-refresh').addEventListener('click', refreshAll);
document.getElementById('btn-retrain').addEventListener('click', retrainModel);

// Initial Fetch & Poll every 5s
refreshAll();
setInterval(refreshAll, 5000);
