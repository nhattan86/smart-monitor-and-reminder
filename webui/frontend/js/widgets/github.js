/** GitHub trending widget — daily top repos from community API. */

import { $ } from '../utils/dom.js';

export async function loadGithub() {
  try {
    const res = await fetch('/api/widgets/github');
    if (!res.ok) throw new Error(res.status);
    const repos = await res.json();
    render(repos);
  } catch {
    renderError();
  }
}

function render(repos) {
  const el = $('#github-body');
  if (!el) return;
  el.innerHTML = `<div class="widget-load">${repos.map(repoCard).join('')}</div>`;
}

function repoCard(r) {
  return `
    <div class="repo-item">
      <a class="repo-name" href="${esc(r.url)}" target="_blank" rel="noopener">
        ${esc(r.author)} / ${esc(r.name)}
      </a>
      ${r.description ? `<p class="repo-desc">${esc(r.description)}</p>` : ''}
      <div class="repo-meta">
        <span class="repo-lang">${esc(r.language)}</span>
        <span>★ ${fmt(r.stars)}</span>
        <span>⑂ ${fmt(r.forks)}</span>
      </div>
    </div>
  `;
}

function fmt(n) {
  return n >= 1000 ? `${(n / 1000).toFixed(1)}k` : n;
}

function renderError() {
  const el = $('#github-body');
  if (el) el.innerHTML = '<span class="muted mono" style="font-size:.7rem">Unavailable</span>';
}

const esc = t => String(t).replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
