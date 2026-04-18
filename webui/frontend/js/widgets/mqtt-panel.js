/** MQTT live feed panel — scrolling terminal log of incoming messages. */

import { $ } from '../utils/dom.js';

const MAX_ENTRIES = 50;

export function initMqttPanel() {
  const list = $('#mqtt-list');
  if (!list) return;

  return {
    push(event) {
      const ts = new Date(event.ts).toLocaleTimeString('en-GB', { hour12: false });
      const entry = document.createElement('div');
      entry.className = 'mqtt-entry new';
      entry.innerHTML = `<span class="ts">${ts} — ${event.topic}</span>${escapeHtml(event.payload)}`;
      list.prepend(entry);

      // Remove "new" flash after animation completes
      setTimeout(() => entry.classList.remove('new'), 1400);

      // Prune old entries
      while (list.children.length > MAX_ENTRIES) {
        list.removeChild(list.lastChild);
      }
    }
  };
}

function escapeHtml(text) {
  return text
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;');
}
