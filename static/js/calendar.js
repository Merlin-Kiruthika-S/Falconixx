/* ═══════════════════════════════════════════════════════════
   Falconix — calendar.js
═══════════════════════════════════════════════════════════ */

let currentYear, currentMonth, allSessions = [], subjects = [];

document.addEventListener('DOMContentLoaded', () => {
  const now    = new Date();
  currentYear  = now.getFullYear();
  currentMonth = now.getMonth();
  Promise.all([loadSessions(), loadSubjects()]).then(() => renderCalendar());
  document.getElementById('logDate').value = now.toISOString().split('T')[0];
});

async function loadSessions() {
  const res  = await apiFetch('/api/sessions');
  if (!res) return;
  allSessions = await res.json();
}

async function loadSubjects() {
  const res = await apiFetch('/api/subjects');
  if (!res) return;
  subjects   = await res.json();
  const sel  = document.getElementById('logSubject');
  sel.innerHTML = '<option value="">Select subject…</option>' +
    subjects.map(s => `<option value="${s.name}">${s.name}</option>`).join('');
}

// ── Calendar Render ───────────────────────────────────────
function renderCalendar() {
  const months = ['January','February','March','April','May','June',
                  'July','August','September','October','November','December'];
  document.getElementById('calMonthYear').textContent = `${months[currentMonth]} ${currentYear}`;

  const grid     = document.getElementById('calGrid');
  const firstDay = new Date(currentYear, currentMonth, 1).getDay();
  const daysInM  = new Date(currentYear, currentMonth + 1, 0).getDate();
  const today    = new Date().toISOString().split('T')[0];

  // Build date → session map
  const sessionMap = {};
  allSessions.forEach(s => {
    if (!sessionMap[s.scheduled_date]) sessionMap[s.scheduled_date] = [];
    sessionMap[s.scheduled_date].push(s);
  });

  let html = '';

  // Leading blank cells
  for (let i = 0; i < firstDay; i++) {
    html += '<div class="cal-day other-month"></div>';
  }

  for (let d = 1; d <= daysInM; d++) {
    const dateStr  = `${currentYear}-${String(currentMonth + 1).padStart(2,'0')}-${String(d).padStart(2,'0')}`;
    const daySess  = sessionMap[dateStr] || [];
    const isToday  = dateStr === today;
    const hasDone  = daySess.some(s => s.status === 'completed');
    const hasPlann = daySess.some(s => s.status === 'planned');
    const hasSess  = daySess.length > 0;

    let cls = 'cal-day';
    if (isToday)  cls += ' today';
    if (hasDone)  cls += ' completed has-session';
    else if (hasPlann) cls += ' has-planned has-session';
    else if (hasSess)  cls += ' has-session';

    html += `<div class="${cls}" onclick="showDayDetail('${dateStr}', ${d})">${d}</div>`;
  }

  grid.innerHTML = html;
}

function changeMonth(delta) {
  currentMonth += delta;
  if (currentMonth > 11) { currentMonth = 0;  currentYear++; }
  if (currentMonth < 0)  { currentMonth = 11; currentYear--; }
  renderCalendar();
  closeDetail();
}

// ── Day Detail ────────────────────────────────────────────
function showDayDetail(dateStr, day) {
  const panel   = document.getElementById('sessionDetail');
  const heading = document.getElementById('detailDate');
  const list    = document.getElementById('detailList');

  const d = new Date(dateStr + 'T00:00:00');
  heading.textContent = d.toLocaleDateString('en-US', { weekday:'long', month:'long', day:'numeric' });

  const daySess = allSessions.filter(s => s.scheduled_date === dateStr);
  if (!daySess.length) {
    list.innerHTML = '<div class="empty-state"><p>No sessions on this day.</p></div>';
  } else {
    list.innerHTML = daySess.map(s => `
      <div class="session-item">
        <div>
          <div class="session-subject">${s.subject_name}</div>
          <div class="session-meta">${formatDuration(s.duration_minutes)} planned
            ${s.actual_duration_minutes ? `· ${formatDuration(s.actual_duration_minutes)} actual` : ''}
          </div>
        </div>
        <div style="display:flex;align-items:center;gap:.6rem">
          <span class="session-status ${s.status}">${s.status}</span>
          ${s.status === 'planned' ? `<button class="btn-primary" style="padding:.3rem .7rem;font-size:.75rem" onclick="markComplete(${s.id})">Mark Done</button>` : ''}
        </div>
      </div>`).join('');
  }

  panel.style.display = '';
  panel.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

function closeDetail() {
  document.getElementById('sessionDetail').style.display = 'none';
}

async function markComplete(sessionId) {
  const minutes = prompt('How many minutes did you study?', '60');
  if (!minutes) return;
  const res  = await apiFetch(`/api/sessions/${sessionId}/complete`, {
    method: 'POST', body: JSON.stringify({ actual_minutes: parseInt(minutes) })
  });
  const data = await res.json();
  if (data.success) {
    showToast('Session marked as complete!', 'success');
    await loadSessions();
    renderCalendar();
    // Refresh detail panel for this date
    const btn    = document.querySelector(`[onclick="markComplete(${sessionId})"]`);
    if (btn) {
      const dateStr = allSessions.find(s => s.id === sessionId)?.scheduled_date;
      if (dateStr) showDayDetail(dateStr);
    }
  }
}

// ── Log Session Modal ─────────────────────────────────────
function openLogModal()  { document.getElementById('logModal').classList.add('open'); }
function closeLogModal() { document.getElementById('logModal').classList.remove('open'); }

async function logSession() {
  const subject  = document.getElementById('logSubject').value;
  const date     = document.getElementById('logDate').value;
  const duration = parseInt(document.getElementById('logDuration').value);

  if (!subject || !date || !duration) { showToast('Fill in all fields', 'error'); return; }

  const res  = await apiFetch('/api/sessions/log', {
    method: 'POST', body: JSON.stringify({ subject, date, duration })
  });
  const data = await res.json();
  if (data.success) {
    showToast('Session logged!', 'success');
    closeLogModal();
    await loadSessions();
    renderCalendar();
  }
}