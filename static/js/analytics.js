/* ═══════════════════════════════════════════════════════════
   Falconix — analytics.js
   Performance analytics with custom pure-CSS bar charts
═══════════════════════════════════════════════════════════ */

document.addEventListener('DOMContentLoaded', loadAnalytics);

async function loadAnalytics() {
  const [analyticsRes, sessionsRes] = await Promise.all([
    apiFetch('/api/analytics'),
    apiFetch('/api/sessions')
  ]);
  if (!analyticsRes) return;

  const data     = await analyticsRes.json();
  const sessions = sessionsRes ? await sessionsRes.json() : [];

  renderKPIs(data);
  renderPerfChart(data.performance?.subjects || []);
  renderImprovements(data.weak_subjects || []);
  renderWeeklyChart(sessions);
}

// ── KPI Cards ─────────────────────────────────────────────
function renderKPIs(data) {
  document.getElementById('aFocusScore').textContent  = data.focus_score + '%';
  document.getElementById('aAvgPerf').textContent     = (data.performance?.average_percentage ?? '—') + '%';
  document.getElementById('aTotalHours').textContent  = (data.total_study_hours?.toFixed(1) ?? '0') + 'h';

  const top = data.performance?.highest;
  document.getElementById('aTopSubject').textContent  = top ? top.name.substring(0, 10) : '—';
}

// ── Subject Performance Bar Chart ─────────────────────────
function renderPerfChart(subjects) {
  const container = document.getElementById('perfChart');
  if (!subjects.length) {
    container.innerHTML = '<div class="empty-state"><p>No subjects to display.</p></div>';
    return;
  }

  const sorted = [...subjects].sort((a, b) => b.percentage - a.percentage);
  container.innerHTML = sorted.map(s => {
    const pct   = s.percentage;
    const color = barColor(pct);
    return `
      <div class="bar-chart-row">
        <div class="bar-chart-label" title="${s.name}">${s.name}</div>
        <div class="bar-chart-bar-wrap">
          <div class="bar-chart-bar" style="width:${pct}%;background:${color}">
            ${pct > 15 ? s.grade : ''}
          </div>
        </div>
        <div class="bar-chart-val">${pct}%</div>
      </div>`;
  }).join('');
}

// ── Improvement Targets ───────────────────────────────────
function renderImprovements(weak) {
  const list  = document.getElementById('improvementList');
  const badge = document.getElementById('weakBadge');
  badge.textContent = `${weak.length} subject${weak.length !== 1 ? 's' : ''}`;

  if (!weak.length) {
    list.innerHTML = `<div class="empty-state"><i class="fa-solid fa-circle-check text-success" style="font-size:2rem;margin-bottom:.8rem;display:block"></i><p>All subjects above 60% — keep it up!</p></div>`;
    return;
  }

  list.innerHTML = weak.map(w => {
    const pct   = w.percentage;
    const color = barColor(pct);
    return `
      <div style="margin-bottom:1rem">
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:.3rem">
          <span style="font-weight:600;font-size:.88rem">${w.name}</span>
          <span style="font-size:.78rem;color:var(--text-secondary)">${pct}% · need +${w.gap}%</span>
        </div>
        <div class="progress-bar-wrap">
          <div class="progress-bar" style="width:${pct}%;background:${color}"></div>
        </div>
        <p style="font-size:.78rem;color:var(--text-muted);margin-top:.35rem">${w.recommendation}</p>
      </div>`;
  }).join('');
}

// ── Weekly Study Hours Bar Chart ──────────────────────────
function renderWeeklyChart(sessions) {
  const container = document.getElementById('weeklyChart');

  // Compute hours per day for last 7 days
  const today     = new Date();
  const days      = [];
  for (let i = 6; i >= 0; i--) {
    const d   = new Date(today);
    d.setDate(today.getDate() - i);
    days.push({
      date : d.toISOString().split('T')[0],
      label: d.toLocaleDateString('en-US', { weekday: 'short' }),
      hours: 0
    });
  }

  sessions.forEach(s => {
    if (s.status === 'completed' && s.actual_duration_minutes) {
      const day = days.find(d => d.date === s.scheduled_date);
      if (day) day.hours += s.actual_duration_minutes / 60;
    }
  });

  const maxHours = Math.max(...days.map(d => d.hours), 1);

  container.innerHTML = days.map(d => {
    const pct   = Math.round((d.hours / maxHours) * 100);
    const label = d.hours > 0 ? d.hours.toFixed(1) + 'h' : '';
    return `
      <div class="bar-chart-row">
        <div class="bar-chart-label">${d.label}</div>
        <div class="bar-chart-bar-wrap">
          <div class="bar-chart-bar" style="width:${pct}%;background:var(--orange)">
            ${pct > 12 ? label : ''}
          </div>
        </div>
        <div class="bar-chart-val">${d.hours.toFixed(1)}h</div>
      </div>`;
  }).join('');
}

// ── Helpers ───────────────────────────────────────────────
function barColor(pct) {
  if (pct >= 75) return 'var(--green)';
  if (pct >= 60) return 'var(--blue)';
  if (pct >= 40) return 'var(--yellow)';
  return 'var(--red)';
}