/* ============================================================
   Weapon Detection System · main.js
   Audio Alert via Web Audio API (as described in report §5.3)
   ============================================================ */

'use strict';

// ───── Audio Alert System ─────────────────────────────────────
const AudioAlertSystem = (() => {
  let ctx = null;
  let lastAlertTime = 0;
  const COOLDOWN_MS = 5000;  // 5-second cooldown (from report)

  function getCtx() {
    if (!ctx) ctx = new (window.AudioContext || window.webkitAudioContext)();
    return ctx;
  }

  /**
   * Generate a high-frequency sine wave alert (1.5s, 80% volume default).
   * Matches report §5.3: "high-frequency sine wave, 1.5 seconds."
   */
  function play() {
    const volume = parseFloat(document.getElementById('volumeSlider').value);
    const ac = getCtx();
    const now = ac.currentTime;

    // Sine oscillator
    const osc = ac.createOscillator();
    osc.type = 'sine';
    osc.frequency.setValueAtTime(1200, now);
    osc.frequency.exponentialRampToValueAtTime(900, now + 0.8);

    // Gain / envelope
    const gain = ac.createGain();
    gain.gain.setValueAtTime(0, now);
    gain.gain.linearRampToValueAtTime(volume, now + 0.05);
    gain.gain.setValueAtTime(volume, now + 1.2);
    gain.gain.linearRampToValueAtTime(0, now + 1.5);

    osc.connect(gain);
    gain.connect(ac.destination);
    osc.start(now);
    osc.stop(now + 1.5);
  }

  function trigger() {
    const now = Date.now();
    if (now - lastAlertTime < COOLDOWN_MS) return false;
    lastAlertTime = now;
    play();
    return true;
  }

  return { trigger };
})();


// ───── State ──────────────────────────────────────────────────
let selectedImageFile = null;
let selectedVideoFile = null;
let sessionStats = { alerts: 0, detections: 0, startTime: Date.now() };

setInterval(updateSessionTime, 1000);


// ───── Tab Switching ──────────────────────────────────────────
function switchTab(tab) {
  document.querySelectorAll('.tab').forEach((t, i) => {
    t.classList.toggle('active', (i === 0 && tab === 'image') || (i === 1 && tab === 'video'));
  });
  document.getElementById('imageTab').classList.toggle('active', tab === 'image');
  document.getElementById('videoTab').classList.toggle('active', tab === 'video');
}


// ───── File Handling ──────────────────────────────────────────
function handleImageUpload(input) {
  if (!input.files.length) return;
  selectedImageFile = input.files[0];
  document.getElementById('detectImageBtn').disabled = false;
  document.querySelector('#imageDropZone p').textContent = selectedImageFile.name;
}

function handleVideoUpload(input) {
  if (!input.files.length) return;
  selectedVideoFile = input.files[0];
  document.getElementById('detectVideoBtn').disabled = false;
  document.querySelector('#videoDropZone p').textContent = selectedVideoFile.name;
}


// ───── Image Detection ────────────────────────────────────────
async function runImageDetection() {
  if (!selectedImageFile) return;

  setStatus('active', 'Detecting…');
  clearDetectionCards();

  const fd = new FormData();
  fd.append('file', selectedImageFile);

  try {
    const res  = await fetch('/detect_image', { method: 'POST', body: fd });
    const data = await res.json();

    if (data.error) { alert(data.error); setStatus('', 'Idle'); return; }

    showResultImage(data.image);
    renderDetections(data.detections);

    sessionStats.detections += data.detections.length;

    if (data.weapon_detected) {
      triggerAlert();
    } else {
      setStatus('active', 'Clear — no threats');
    }

    addLog(
      data.weapon_detected
        ? `⚠️ WEAPON DETECTED (${data.detections.length} objects)`
        : `✅ Clear — ${data.detections.length} object(s) found`,
      data.weapon_detected ? 'danger' : ''
    );

    refreshServerStats();

  } catch (e) {
    console.error(e);
    setStatus('', 'Error');
  }
}


// ───── Video Detection (SSE stream) ──────────────────────────
function runVideoDetection() {
  if (!selectedVideoFile) return;

  const fd = new FormData();
  fd.append('file', selectedVideoFile);

  setStatus('active', 'Uploading…');
  document.getElementById('detectVideoBtn').disabled = true;
  document.getElementById('progressWrap').classList.remove('hidden');

  fetch('/detect_video', { method: 'POST', body: fd })
    .then(res => {
      const reader = res.body.getReader();
      const decoder = new TextDecoder();
      let buffer = '';

      function read() {
        reader.read().then(({ done, value }) => {
          if (done) {
            setStatus('active', 'Done');
            document.getElementById('detectVideoBtn').disabled = false;
            return;
          }

          buffer += decoder.decode(value, { stream: true });
          const parts = buffer.split('\n\n');
          buffer = parts.pop();

          parts.forEach(part => {
            if (!part.startsWith('data: ')) return;
            try {
              const data = JSON.parse(part.slice(6));
              if (data.done) return;

              showResultImage(data.frame);
              renderDetections(data.detections);
              updateProgress(data.progress);
              setStatus('active', `Frame ${data.frame_number} / ${data.total_frames}`);

              sessionStats.detections += data.detections.length;

              if (data.weapon_detected) triggerAlert();

            } catch (_) {}
          });

          read();
        });
      }
      read();
    })
    .catch(e => { console.error(e); setStatus('', 'Error'); });
}


// ───── UI Helpers ─────────────────────────────────────────────
function showResultImage(b64) {
  const img = document.getElementById('resultImage');
  img.src = 'data:image/jpeg;base64,' + b64;
  img.style.display = 'block';
  document.getElementById('noResult').style.display = 'none';
}

function renderDetections(detections) {
  const container = document.getElementById('detectionCards');
  container.innerHTML = '';

  // Reset badges
  document.querySelectorAll('.badge').forEach(b => b.classList.remove('active', 'weapon'));

  if (!detections.length) {
    container.innerHTML = '<p class="muted">No objects detected.</p>';
    return;
  }

  detections.forEach(det => {
    const isWeapon = det.class !== 'Person';
    const card = document.createElement('div');
    card.className = 'det-card' + (isWeapon ? ' weapon-card' : '');
    card.innerHTML = `
      <div class="cls">${isWeapon ? '⚠️ ' : '👤 '}${det.class}</div>
      <div class="conf">Confidence: ${(det.confidence * 100).toFixed(1)}%
        &nbsp;|&nbsp; BBox: [${det.bbox.join(', ')}]</div>`;
    container.appendChild(card);

    // Highlight badge
    document.querySelectorAll(`.badge[data-class="${det.class}"]`).forEach(b => {
      b.classList.add(isWeapon ? 'weapon' : 'active');
    });
  });

  document.getElementById('statDetections').textContent = sessionStats.detections;
}

function triggerAlert() {
  AudioAlertSystem.trigger();
  sessionStats.alerts++;
  document.getElementById('statAlerts').textContent = sessionStats.alerts;

  const banner = document.getElementById('alertBanner');
  banner.classList.remove('hidden');
  setStatus('danger', 'WEAPON DETECTED');

  setTimeout(() => {
    banner.classList.add('hidden');
    setStatus('active', 'Monitoring…');
  }, 5000);
}

function setStatus(cls, text) {
  const dot  = document.getElementById('statusDot');
  const span = document.getElementById('statusText');
  dot.className = 'dot ' + cls;
  span.textContent = text;
}

function updateProgress(pct) {
  document.getElementById('progressFill').style.width = pct + '%';
  document.getElementById('progressLabel').textContent = pct + '%';
}

function addLog(msg, cls = '') {
  const log = document.getElementById('logEntries');
  const p = log.querySelector('.muted');
  if (p) p.remove();

  const entry = document.createElement('div');
  entry.className = 'log-entry ' + cls;
  const ts = new Date().toLocaleTimeString();
  entry.textContent = `[${ts}] ${msg}`;
  log.prepend(entry);
}

function clearDetectionCards() {
  document.getElementById('detectionCards').innerHTML = '<p class="muted">Processing…</p>';
  document.querySelectorAll('.badge').forEach(b => b.classList.remove('active', 'weapon'));
}

function clearLog() {
  document.getElementById('logEntries').innerHTML = '<p class="muted">Log cleared.</p>';
  document.getElementById('detectionCards').innerHTML = '<p class="muted">No detections yet.</p>';
}

function updateSessionTime() {
  const s = Math.floor((Date.now() - sessionStats.startTime) / 1000);
  document.getElementById('statTime').textContent = s < 60 ? s + 's' : Math.floor(s / 60) + 'm' + (s % 60) + 's';
}

async function refreshServerStats() {
  try {
    const data = await fetch('/stats').then(r => r.json());
    document.getElementById('statAlerts').textContent = data.alert_count;
    document.getElementById('statDetections').textContent = data.detection_count;
  } catch (_) {}
}

// ───── Drag-and-Drop Enhancement ─────────────────────────────
['imageDropZone', 'videoDropZone'].forEach(id => {
  const el = document.getElementById(id);
  if (!el) return;
  el.addEventListener('dragover', e => { e.preventDefault(); el.style.borderColor = 'var(--accent)'; });
  el.addEventListener('dragleave', () => { el.style.borderColor = ''; });
  el.addEventListener('drop', e => {
    e.preventDefault();
    el.style.borderColor = '';
    const file = e.dataTransfer.files[0];
    if (!file) return;
    if (id === 'imageDropZone') {
      document.getElementById('imageInput').files = e.dataTransfer.files;
      handleImageUpload(document.getElementById('imageInput'));
    } else {
      document.getElementById('videoInput').files = e.dataTransfer.files;
      handleVideoUpload(document.getElementById('videoInput'));
    }
  });
});
