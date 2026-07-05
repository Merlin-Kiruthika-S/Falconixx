/* Falconix — dashboard.js */

var subjects      = [];
var timerInterval = null;
var timerSeconds  = 0;
var timerRunning  = false;

document.addEventListener('DOMContentLoaded', function() {
  setGreeting();
  loadData();
});

function setGreeting() {
  var el = document.getElementById('greetMsg');
  if (!el) return;
  var greeting = getGreeting();
  el.textContent = el.textContent.replace('Good day', greeting);
}

function loadData() {
  loadSubjects();
  loadAnalytics();
}

async function loadSubjects() {
  var res = await apiFetch('/api/subjects');
  if (!res) return;
  subjects = await res.json();
  renderSubjects();
  populateTimerSelect();
}

function renderSubjects() {
  var list  = document.getElementById('subjectList');
  var count = document.getElementById('subjectCount');
  if (count) count.textContent = subjects.length + ' subject' + (subjects.length !== 1 ? 's' : '');

  if (!subjects.length) {
    list.innerHTML = '<div class="empty-state"><i class="fa-solid fa-book-open"></i><p>No subjects yet. Click <strong>Add Subject</strong> to get started.</p></div>';
    return;
  }

  var html = '';
  for (var i = 0; i < subjects.length; i++) {
    var s     = subjects[i];
    var pct   = s.total_marks ? Math.round(s.marks / s.total_marks * 100) : 0;
    var color = perfColor(pct);
    html += '<div class="subject-item">' +
      '<div class="subject-row">' +
        '<div><span class="subject-name">' + s.name + '</span>' +
        '<span class="subject-meta"> — ' + s.marks + '/' + s.total_marks + ' (' + pct + '%)</span></div>' +
        '<div class="subject-actions">' +
          '<button class="action-btn" onclick="editSubject(' + s.id + ',' + s.marks + ',' + s.total_marks + ')"><i class="fa-solid fa-pen"></i></button>' +
          '<button class="action-btn delete" onclick="deleteSubject(' + s.id + ')"><i class="fa-solid fa-trash"></i></button>' +
        '</div>' +
      '</div>' +
      '<div class="progress-bar-wrap"><div class="progress-bar ' + color + '" style="width:' + pct + '%"></div></div>' +
    '</div>';
  }
  list.innerHTML = html;
}

function populateTimerSelect() {
  var sel = document.getElementById('timerSubject');
  if (!sel) return;
  var html = '<option value="">Select subject...</option>';
  for (var i = 0; i < subjects.length; i++) {
    html += '<option value="' + subjects[i].name + '">' + subjects[i].name + '</option>';
  }
  sel.innerHTML = html;
}

function openSubjectModal()  { document.getElementById('subjectModal').classList.add('open'); }
function closeSubjectModal() { document.getElementById('subjectModal').classList.remove('open'); }

async function addSubject() {
  var name    = document.getElementById('subjectName').value.trim();
  var marks   = parseFloat(document.getElementById('subjectMarks').value) || 0;
  var total   = parseFloat(document.getElementById('subjectTotal').value) || 100;
  var credits = parseInt(document.getElementById('subjectCredits').value) || 3;
  if (!name) { showToast('Enter a subject name', 'error'); return; }

  var res  = await apiFetch('/api/subjects', {
    method: 'POST',
    body  : JSON.stringify({ name: name, marks: marks, total_marks: total, credits: credits })
  });
  var data = await res.json();
  if (data.success) {
    showToast('Subject added!', 'success');
    closeSubjectModal();
    document.getElementById('subjectName').value  = '';
    document.getElementById('subjectMarks').value = '';
    loadData();
  } else {
    showToast(data.message, 'error');
  }
}

async function editSubject(id, currentMarks, totalMarks) {
  var newMarks = prompt('Enter new marks (out of ' + totalMarks + '):', currentMarks);
  if (newMarks === null) return;
  var m = parseFloat(newMarks);
  if (isNaN(m) || m < 0 || m > totalMarks) { showToast('Invalid marks', 'error'); return; }
  var res  = await apiFetch('/api/subjects/' + id, {
    method: 'PUT',
    body  : JSON.stringify({ marks: m, total_marks: totalMarks })
  });
  var data = await res.json();
  if (data.success) { showToast('Marks updated!', 'success'); loadData(); }
}

async function deleteSubject(id) {
  if (!confirm('Delete this subject?')) return;
  await apiFetch('/api/subjects/' + id, { method: 'DELETE' });
  showToast('Subject removed', 'info');
  loadData();
}

async function loadAnalytics() {
  var res = await apiFetch('/api/analytics');
  if (!res) return;
  var data = await res.json();

  document.getElementById('focusScore').textContent = data.focus_score + '%';
  document.getElementById('avgPerf').textContent    = (data.performance && data.performance.average_percentage ? data.performance.average_percentage : 0) + '%';
  document.getElementById('totalHours').textContent = (data.total_study_hours ? data.total_study_hours.toFixed(1) : '0.0') + 'h';
  document.getElementById('weakCount').textContent  = (data.weak_subjects ? data.weak_subjects.length : 0);

  renderWeakSubjects(data.weak_subjects || []);
  renderTodayFocus(data.performance ? data.performance.subjects || [] : []);
}

function renderWeakSubjects(weak) {
  var list = document.getElementById('weakList');
  if (!weak.length) {
    list.innerHTML = '<div class="empty-state"><i class="fa-solid fa-star text-blue"></i><p>No weak subjects — great job!</p></div>';
    return;
  }
  var html = '';
  for (var i = 0; i < weak.length; i++) {
    var w   = weak[i];
    var cls = w.percentage < 40 ? '' : 'medium';
    html += '<div class="weak-item ' + cls + '">' +
      '<div class="subject-row">' +
        '<h4>' + w.name + ' <span class="subject-meta">' + w.percentage + '%</span></h4>' +
        '<span class="priority-badge ' + (w.percentage < 40 ? 'critical' : 'high') + '">' + (w.percentage < 40 ? 'Critical' : 'High') + '</span>' +
      '</div>' +
      '<p>' + w.recommendation + '</p>' +
    '</div>';
  }
  list.innerHTML = html;
}

function renderTodayFocus(subjectData) {
  var el = document.getElementById('todayFocus');
  if (!subjectData.length) {
    el.innerHTML = '<div class="empty-state"><p>Add subjects to see your focus plan.</p></div>';
    return;
  }
  var sorted = subjectData.slice().sort(function(a, b) { return a.percentage - b.percentage; }).slice(0, 4);
  var html   = '';
  for (var i = 0; i < sorted.length; i++) {
    var s = sorted[i];
    html += '<div class="schedule-item">' +
      '<div class="schedule-subject">' + (i+1) + '. ' + s.name + '</div>' +
      '<span class="priority-badge ' + (s.priority ? s.priority.toLowerCase() : 'low') + '">' + (s.priority || 'Low') + '</span>' +
      '<span class="schedule-duration">' + s.percentage + '%</span>' +
    '</div>';
  }
  el.innerHTML = html;
}

/* ── TIMER ── */
function startTimer() {
  if (timerRunning) return;
  timerRunning  = true;
  timerInterval = setInterval(function() { timerSeconds++; updateTimerDisplay(); }, 1000);
  document.getElementById('timerStartBtn').style.display = 'none';
  document.getElementById('timerPauseBtn').style.display = '';
  document.getElementById('timerStopBtn').style.display  = '';
}

function pauseTimer() {
  if (!timerRunning) return;
  timerRunning = false;
  clearInterval(timerInterval);
  document.getElementById('timerPauseBtn').style.display = 'none';
  document.getElementById('timerStartBtn').style.display = '';
  document.getElementById('timerStartBtn').innerHTML = '<i class="fa-solid fa-play"></i> Resume';
}

async function stopTimer() {
  clearInterval(timerInterval);
  timerRunning  = false;
  var minutes   = Math.floor(timerSeconds / 60);
  if (minutes < 1) { showToast('Session too short', 'error'); resetTimer(); return; }
  var subject = document.getElementById('timerSubject').value;
  if (!subject) { showToast('Select a subject first', 'error'); return; }
  var res  = await apiFetch('/api/sessions/log', {
    method: 'POST',
    body  : JSON.stringify({ subject: subject, duration: minutes, date: new Date().toISOString().split('T')[0] })
  });
  var data = await res.json();
  if (data.success) {
    showToast(minutes + ' min logged for ' + subject + '!', 'success');
    resetTimer();
    loadAnalytics();
  }
}

function resetTimer() {
  clearInterval(timerInterval);
  timerRunning  = false;
  timerSeconds  = 0;
  updateTimerDisplay();
  document.getElementById('timerStartBtn').style.display = '';
  document.getElementById('timerStartBtn').innerHTML     = '<i class="fa-solid fa-play"></i> Start';
  document.getElementById('timerPauseBtn').style.display = 'none';
  document.getElementById('timerStopBtn').style.display  = 'none';
}

function updateTimerDisplay() {
  var h = Math.floor(timerSeconds / 3600).toString().padStart(2, '0');
  var m = Math.floor((timerSeconds % 3600) / 60).toString().padStart(2, '0');
  var s = (timerSeconds % 60).toString().padStart(2, '0');
  document.getElementById('timerDisplay').textContent = h + ':' + m + ':' + s;
}