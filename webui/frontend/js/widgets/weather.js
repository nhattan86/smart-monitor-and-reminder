/** Weather widget — fetches from /api/widgets/weather and renders. */

import { $ } from '../utils/dom.js';

export async function loadWeather() {
  try {
    const res = await fetch('/api/widgets/weather');
    if (!res.ok) throw new Error(res.status);
    const d = await res.json();
    render(d);
  } catch (err) {
    renderError();
  }
}

function render(d) {
  const el = $('#weather-body');
  if (!el) return;
  el.innerHTML = `
    <div class="weather-card widget-load">
      <div>
        <div class="weather-temp">${d.temperature.toFixed(1)}<span style="font-size:1rem">°C</span></div>
        <div class="weather-condition">${d.condition}</div>
        <div class="weather-row">
          <span>💧 ${d.humidity}%</span>
          <span>💨 ${d.wind_speed} km/h</span>
        </div>
      </div>
      <div class="weather-emoji">${d.emoji}</div>
    </div>
    <div class="weather-advice">${escHtml(d.advice)}</div>
  `;
}

function renderError() {
  const el = $('#weather-body');
  if (el) el.innerHTML = '<span class="muted mono" style="font-size:.7rem">Unavailable</span>';
}

function escHtml(t) {
  return t.replace(/</g, '&lt;').replace(/>/g, '&gt;');
}
