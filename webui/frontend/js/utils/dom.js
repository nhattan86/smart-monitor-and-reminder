/** Minimal DOM helpers — no framework, no abstraction overhead. */

export const $ = (sel, ctx = document) => ctx.querySelector(sel);
export const $$ = (sel, ctx = document) => [...ctx.querySelectorAll(sel)];

export function el(tag, attrs = {}, ...children) {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (k === 'class') node.className = v;
    else if (k.startsWith('on')) node.addEventListener(k.slice(2), v);
    else node.setAttribute(k, v);
  }
  children.flat().forEach(c => node.append(typeof c === 'string' ? document.createTextNode(c) : c));
  return node;
}

export function setText(selector, text) {
  const node = $(selector);
  if (node) node.textContent = text;
}

export function setHTML(selector, html) {
  const node = $(selector);
  if (node) node.innerHTML = html;
}
