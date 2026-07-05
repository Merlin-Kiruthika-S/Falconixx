/* ═══════════════════════════════════════════════════════════
   Falconix — schedule.js
═══════════════════════════════════════════════════════════ */

let currentSchedule = [];

async function generateSchedule() {
  const hours = parseFloat(document.getElementById('hoursSlider').value);
  const days  = parseInt(document.getElementById('daysAhead').value);
  const btn   = document.querySelector('.btn-primary');

  btn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Generating…';
  btn.disabled  = true;

  const res  = await apiFetch('/api/schedule/generate', {
    method: 'POST', body: JSON.stringify({ available_hours: hours, days_ahead: days })
  });
  const data = await res.json();

  btn.innerHTML = '<i class="fa-solid fa-wand-magic-sparkles"></i> Generate Schedule';
  btn.disabled  = false;

  if (!data.success) { showToast(data.message, 'error'); return; }

  currentSchedule = data.schedule;
  renderSchedule(data.schedule);
  document.getElementById('saveBtn').style.display = '';
}

function renderSchedule(schedule) {
  const output = document.getElementById('scheduleOutput');
  if (!schedule.length) {
    output.innerHTML = '<div class="empty-state large"><p>No schedule generated.</p></div>';
    return;
  }

  // Group by date
  const byDate = {};
  schedule.forEach(item => {
    if (!byDate[item.date]) byDate[item.date] = [];
    byDate[item.date].push(item);
  });

  const days = ['Sun','Mon','Tue','Wed','Thu','Fri','Sat'];
  let html   = '';

  Object.entries(byDate).forEach(([date, items]) => {
    const d        = new Date(date + 'T00:00:00');
    const dayLabel = days[d.getDay()];
    const dateStr  = d.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
    const isToday  = date === new Date().toISOString().split('T')[0];

    html += `<div class="schedule-day">
      <div class="schedule-day-header">${dayLabel}, ${dateStr} ${isToday ? '— Today' : ''}</div>`;

    items.forEach(item => {
      html += `
        <div class="schedule-item">
          <div class="schedule-subject">${item.subject}</div>
          <span class="priority-badge ${item.priority.toLowerCase()}">${item.priority}</span>
          <span class="schedule-duration">${formatDuration(item.duration)}</span>
          <span class="subject-meta">${item.percentage}%</span>
        </div>`;
    });
    html += '</div>';
  });

  output.innerHTML = `<div class="card">${html}</div>`;
}

async function saveSchedule() {
  const res  = await apiFetch('/api/schedule/save', {
    method: 'POST', body: JSON.stringify({ schedule: currentSchedule })
  });
  const data = await res.json();
  if (data.success) showToast('Schedule saved to calendar!', 'success');
  else showToast('Failed to save schedule', 'error');
}