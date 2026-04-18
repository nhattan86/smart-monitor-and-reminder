/** News widget — VN + global headlines from GNews via backend cache. */

import { $ } from '../utils/dom.js';

export async function loadNews() {
  try {
    const res = await fetch('/api/widgets/news');
    if (!res.ok) throw new Error(res.status);
    const d = await res.json();
    render(d);
  } catch {
    renderError();
  }
}

function render(d) {
  const el = $('#news-body');
  if (!el) return;
  el.innerHTML = `
    <div class="widget-load">
      <div class="news-section-title">🇻🇳 Việt Nam</div>
      ${articleList(d.vietnam)}
      <div class="news-section-title" style="margin-top:.8rem">🌐 Global</div>
      ${articleList(d.global_)}
    </div>
  `;
}

function articleList(articles) {
  if (!articles?.length) return '<span class="muted mono" style="font-size:.7rem">No articles</span>';
  return articles.map((a, i) => `
    <div class="news-item">
      <span class="idx">${i + 1}.</span>
      <div>
        <a href="${esc(a.url)}" target="_blank" rel="noopener">${esc(a.title)}</a>
        ${a.source ? `<span class="source">${esc(a.source)}</span>` : ''}
      </div>
    </div>
  `).join('');
}

function renderError() {
  const el = $('#news-body');
  if (el) el.innerHTML = '<span class="muted mono" style="font-size:.7rem">Unavailable</span>';
}

const esc = t => String(t).replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
