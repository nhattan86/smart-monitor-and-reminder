/** Quote widget — fetches motivational quote from backend cache. */

import { $ } from '../utils/dom.js';

export async function loadQuote() {
  try {
    const res = await fetch('/api/widgets/quote');
    if (!res.ok) throw new Error(res.status);
    const d = await res.json();
    render(d);
  } catch {
    renderError();
  }
}

function render(d) {
  const el = $('#quote-body');
  if (!el) return;
  el.innerHTML = `
    <div class="widget-load">
      <p class="quote-text">${esc(d.text)}</p>
      <p class="quote-author">— ${esc(d.author)}</p>
    </div>
  `;
}

function renderError() {
  const el = $('#quote-body');
  if (el) el.innerHTML = '<span class="muted mono" style="font-size:.7rem">Unavailable</span>';
}

const esc = t => t.replace(/</g, '&lt;').replace(/>/g, '&gt;');
