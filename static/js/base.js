function showToast(message, type, duration) {
  if (!type) type = 'info';
  if (!duration) duration = 3000;
  var container = document.getElementById('toastContainer');
  if (!container) return;
  var toast = document.createElement('div');
  var icons = { success: '✓', error: '✕', info: '●' };
  toast.className = 'toast ' + type;
  toast.innerHTML = '<span>' + (icons[type] || '●') + '</span> ' + message;
  container.appendChild(toast);
  setTimeout(function() {
    toast.classList.add('fade-out');
    setTimeout(function() { toast.remove(); }, 350);
  }, duration);
}

async function apiFetch(url, options) {
  if (!options) options = {};
  if (!options.headers) options.headers = { 'Content-Type': 'application/json' };
  var res = await fetch(url, options);
  if (res.status === 401) { window.location.href = '/'; return null; }
  return res;
}

function toggleSidebar() {
  var sidebar = document.getElementById('sidebar');
  var overlay = document.getElementById('sidebarOverlay');
  if (sidebar) sidebar.classList.toggle('open');
  if (overlay) overlay.classList.toggle('open');
}

function getGreeting() {
  var h = new Date().getHours();
  if (h < 12) return 'Good morning';
  if (h < 17) return 'Good afternoon';
  return 'Good evening';
}

function formatDuration(minutes) {
  if (minutes < 60) return minutes + 'm';
  var h = Math.floor(minutes / 60);
  var m = minutes % 60;
  return m ? h + 'h ' + m + 'm' : h + 'h';
}

function perfColor(pct) {
  if (pct >= 75) return 'green';
  if (pct >= 60) return 'blue';
  if (pct >= 40) return 'yellow';
  return 'red';
}