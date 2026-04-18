/** App entrypoint — wires WebSocket, clock, and all widgets. */

import { createWsClient } from './ws-client.js';
import { initMqttPanel } from './widgets/mqtt-panel.js';
import { loadWeather } from './widgets/weather.js';
import { loadQuote } from './widgets/quotes.js';
import { loadNews } from './widgets/news.js';
import { loadGithub } from './widgets/github.js';
import { $ } from './utils/dom.js';

// ── Clock ─────────────────────────────────────────────────────
function startClock() {
  const el = $('#clock');
  if (!el) return;
  const tick = () => {
    el.textContent = new Date().toLocaleTimeString('vi-VN', {
      hour: '2-digit', minute: '2-digit', second: '2-digit', hour12: false,
    });
  };
  tick();
  setInterval(tick, 1000);
}

// ── Connection status dot ─────────────────────────────────────
function setStatus(state) {
  const dot = $('#status-dot');
  const label = $('#status-label');
  if (!dot || !label) return;
  dot.className = `status-dot ${state}`;
  const map = { connected: 'LIVE', reconnecting: 'CONNECTING…', disconnected: 'OFFLINE' };
  label.textContent = map[state] ?? state;
}

// ── Widget refresh schedule ───────────────────────────────────
function scheduleRefresh() {
  // Weather every 10 min
  setInterval(loadWeather, 10 * 60 * 1000);
  // Quote every hour
  setInterval(loadQuote, 60 * 60 * 1000);
  // News every 30 min
  setInterval(loadNews, 30 * 60 * 1000);
  // GitHub every hour
  setInterval(loadGithub, 60 * 60 * 1000);
}

// ── Boot ──────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', async () => {
  startClock();
  setStatus('reconnecting');

  const mqttPanel = initMqttPanel();

  createWsClient({
    onMessage(event) {
      if (event.type === 'mqtt' && mqttPanel) {
        mqttPanel.push(event);
      }
    },
    onStatusChange: setStatus,
  });

  // Load widgets in parallel
  await Promise.allSettled([
    loadWeather(),
    loadQuote(),
    loadNews(),
    loadGithub(),
  ]);

  scheduleRefresh();
});
