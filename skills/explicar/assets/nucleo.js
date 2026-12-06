/* Shared core for decision pages (compra, comparativa). Loads before the page renderer, which loads before
   complementos.js. Exposes window.exNucleo: DOM helper, formatters, computed values, optional sections and the
   blocks every decision document carries (procedure, risks, messages, sources). No network. */
(() => {
'use strict';
function h(tag, attrs, ...kids) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v == null || v === false) continue;
    if (k === 'class') el.className = v; else if (k === 'text') el.textContent = v; else el.setAttribute(k, v);
  }
  for (const k of kids.flat()) if (k != null && k !== false) el.append(k instanceof Node ? k : String(k));
  return el;
}
const $ = s => document.querySelector(s);
const link = (text, url) => url ? h('a', {href: url, target: '_blank', rel: 'noopener noreferrer'}, text) : text;
const fill = (sel, ...nodes) => { const el = $(sel); if (el) el.replaceChildren(...nodes); return el; };

function datos(id) {
  const src = document.getElementById(id);
  return src ? JSON.parse(src.textContent || '{}') : null;
}

function formatos(D) {
  const M = Object.assign({codigo: 'MXN', locale: 'es-MX'}, D.moneda || {});
  const N = new Intl.NumberFormat(M.locale, {maximumFractionDigits: 1});
  const N2 = new Intl.NumberFormat(M.locale, {minimumFractionDigits: 2, maximumFractionDigits: 2});
  const W0 = new Intl.NumberFormat(M.locale, {maximumFractionDigits: 0});
  const MON = new Intl.NumberFormat(M.locale, {style: 'currency', currency: M.codigo, maximumFractionDigits: 0});
  const MON2 = new Intl.NumberFormat(M.locale, {style: 'currency', currency: M.codigo, minimumFractionDigits: 2});
  return {N, N2, W0, MON, MON2, map: {mxn: v => MON.format(v), mxn2: v => MON2.format(v), w: v => W0.format(v) + ' W',
    kwh: v => N.format(v) + ' kWh', m2: v => N.format(v) + ' m²', mm: v => N.format(v) + ' mm', kg: v => N.format(v) + ' kg',
    n: v => N.format(v), p: v => N2.format(v)}};
}

// data-v="path|fmt": any element can show a computed value
function valores(C, F) {
  document.querySelectorAll('[data-v]').forEach(el => {
    const [path, fmt] = el.dataset.v.split('|');
    const v = path.split('.').reduce((o, k) => o == null ? o : o[k], C);
    if (v != null) el.textContent = F.map[fmt] ? F.map[fmt](v) : v;
  });
}

// optional modules: a section whose data is absent is removed before complementos.js builds the index
function quitar(mods, secciones) {
  if (!mods) return;
  for (const [m, id] of Object.entries(secciones)) if (!mods[m]) document.getElementById(id)?.remove();
}

function comunes(D, p) {
  fill(`#${p}-pasos`, h('ol', {class: 'ex-next'}, (D.procedimiento || []).map(s =>
    h('li', {'data-c-label': s.accion.slice(0, 60)}, h('b', null, `${s.fase}. `), s.accion,
      s.criterio && h('small', {style: 'display:block;color:var(--muted);font-size:14px;margin-top:2px'}, 'Listo cuando: ' + s.criterio)))));
  fill(`#${p}-riesgos`, h('table', {class: 'ex-compare'},
    h('thead', null, h('tr', null, ['Riesgo', 'Probabilidad', 'Impacto', 'Qué hacemos'].map(t => h('th', {scope: 'col'}, t)))),
    h('tbody', null, (D.riesgos || []).map(r => h('tr', null, h('th', {scope: 'row'}, r.riesgo), h('td', null, r.prob),
      h('td', null, r.impacto), h('td', null, r.mitigacion))))));
  fill(`#${p}-mensajes`, ...(D.mensajes || []).map((m, i) => {
    const copy = h('button', {type: 'button', class: 'ex-btn'}, 'Copiar');
    copy.addEventListener('click', async () => {
      try { await navigator.clipboard.writeText(m.texto); copy.textContent = 'Copiado'; } catch { copy.textContent = 'Selecciona y copia'; }
      setTimeout(() => { copy.textContent = 'Copiar'; }, 1800);
    });
    return h('article', {class: 'ex-msg', 'data-c': 'msg-' + i, 'data-c-label': 'Mensaje a ' + m.proveedor},
      h('header', null, h('span', null, h('b', null, link(m.proveedor, m.url)), h('small', null, m.canal || '')), copy),
      h('pre', null, m.texto));
  }));
  fill(`#${p}-fuentes`, h('ul', null, (D.fuentes || []).map(f => h('li', null, link(f.nombre, f.url), f.uso ? ` · ${f.uso}` : ''))));
  envolver();
}

// wide tables scroll inside their figure instead of widening the page on phones
function envolver() {
  document.querySelectorAll('table.ex-compare').forEach(t => {
    if (t.closest('.ex-scroll')) return;
    const w = h('div', {class: 'ex-scroll', tabindex: '0', role: 'region', 'aria-label': 'Tabla con desplazamiento horizontal'});
    t.replaceWith(w); w.append(t);
  });
}

const ESTADO = {pasa: 'Pasa', no: 'No pasa', 'por confirmar': 'Por confirmar', ok: 'Compatible', confirmar: 'Por confirmar',
  riesgo: 'Riesgo', 'por-confirmar': 'Por confirmar', 'listo-para-pagar': 'Listo para pagar', pagado: 'Pagado',
  recibido: 'Recibido', probado: 'Probado', devuelto: 'Devuelto'};
const TONO = {pasa: 'ok', no: 'no', 'por confirmar': 'confirmar'};
const state = s => h('span', {class: 'ex-state', 'data-s': TONO[s] || s}, ESTADO[s] || s);

window.exNucleo = {h, $, link, fill, datos, formatos, valores, quitar, comunes, state, ESTADO};
})();
