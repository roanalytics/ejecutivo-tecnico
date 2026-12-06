/* explicar app layer. Works from a local file with no network; pairs with complementos.css and figuras.js.
   Left click on a piece with the accent + glyph (or the i key): more-info tooltip. Right click on any content (or the c key): comment tooltip.
   Comments, depth and position persist in localStorage and travel to the agent through Send (scripts/serve.py). */
(() => {
'use strict';
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const body = document.body;
const slug = body.dataset.pagina || (location.pathname.split('/').filter(Boolean).slice(-2, -1)[0] || 'pagina');
const KEY = 'explicar:' + slug;
const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
const LEVELS = {1: 'resumen', 2: 'como-funciona', 3: 'tecnico'};
const LEVEL_NAMES = {1: 'Resumen', 2: 'Cómo funciona', 3: 'Técnico'};
const CHIPS = ['No entendí', 'Más simple', 'Más técnico', 'Importante', 'No es así', 'De acuerdo'];
const ICON = n => `<svg class="ic" aria-hidden="true"><use href="#px-${n}"/></svg>`;
const esc = s => String(s).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
const norm = s => s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();

let state = {nivel: 2, local: {}, comentarios: {}, visto: [], donde: null, pistas: 0, nivelLectura: null, cambiarias: ''};
try { Object.assign(state, JSON.parse(localStorage.getItem(KEY) || '{}')); } catch {}
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(state)); } catch {} };

const live = document.createElement('div');
live.className = 'ex-sr'; live.setAttribute('aria-live', 'polite');
body.append(live);
const say = t => { live.textContent = ''; setTimeout(() => { live.textContent = t; }, 30); };

/* ---------- Depth levels ---------- */
const sections = $$('.ex-q');
sections.forEach(s => {
  if ($('.ex-deeper', s) || !$('[data-nivel]', s)) return;
  s.insertAdjacentHTML('beforeend', '<div class="ex-q-tools"><button type="button" class="ex-deeper" hidden></button></div>');
});
const levelOf = el => { let l = 1; for (let n = el; n && n !== body; n = n.parentElement) if (n.dataset && n.dataset.nivel) l = Math.max(l, +n.dataset.nivel); return l; };
function applyLevels(changed) {
  sections.forEach(s => {
    const before = +(s.dataset.ver || 0);
    const ver = Math.max(state.nivel, state.local[s.id] || 1);
    s.dataset.ver = ver;
    if (changed && before && ver > before) $$('[data-nivel]', s).forEach(el => { if (+el.dataset.nivel > before && +el.dataset.nivel <= ver) { el.classList.remove('ex-reveal'); void el.offsetWidth; el.classList.add('ex-reveal'); } });
    const btn = $('.ex-deeper', s);
    if (btn) {
      const max = Math.max(0, ...$$('[data-nivel]', s).map(el => +el.dataset.nivel));
      if (ver < max) { btn.hidden = false; btn.innerHTML = `${ICON('plus')}Más a fondo: ${LEVEL_NAMES[ver + 1]}`; btn.dataset.go = ver + 1; }
      else if ((state.local[s.id] || 1) > state.nivel) { btn.hidden = false; btn.innerHTML = `Volver a ${LEVEL_NAMES[state.nivel]}`; btn.dataset.go = 0; }
      else btn.hidden = true;
    }
  });
  $$('.ex-seg [data-nivel-set]').forEach(b => b.setAttribute('aria-checked', String(+b.dataset.nivelSet === state.nivel)));
  body.dataset.nivel = state.nivel;
}
function setLevel(n, announce = true) {
  n = Math.min(3, Math.max(1, n));
  if (n === state.nivel) return;
  state.nivel = n; state.local = {}; save(); applyLevels(true);
  if (announce) say('Nivel de detalle: ' + LEVEL_NAMES[n]);
}
$$('.ex-seg [data-nivel-set]').forEach(b => {
  b.setAttribute('role', 'radio');
  b.addEventListener('click', () => setLevel(+b.dataset.nivelSet));
  b.addEventListener('keydown', e => {
    if (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft') return;
    e.preventDefault(); setLevel(state.nivel + (e.key === 'ArrowRight' ? 1 : -1));
    $(`.ex-seg [data-nivel-set="${state.nivel}"]`).focus();
  });
});
$$('.ex-deeper').forEach(b => b.addEventListener('click', () => {
  const s = b.closest('.ex-q'), go = +b.dataset.go;
  if (go) state.local[s.id] = go; else delete state.local[s.id];
  save(); applyLevels(true);
  say(go ? `${s.querySelector('h2').textContent}: ahora en ${LEVEL_NAMES[go]}` : 'Nivel general');
}));
function reveal(el) {
  const need = levelOf(el), s = el.closest('.ex-q');
  if (s && +s.dataset.ver < need) { state.local[s.id] = need; save(); applyLevels(true); }
}

/* ---------- Commentable elements and their labels ---------- */
const COMMENTABLE = '.ex-head .lede, .ex-key li, .ex-q>h2, .ex-q .ex-a, .ex-q p:not(.ex-q-tools), .ex-q figcaption, .ex-q li:not(.ex-check li), .ex-q .pilot-node, .ex-q tbody tr, .ex-rm-bar, .ex-risk-item, .ex-q .gantt-row, .ex-q [data-c]';
const kindOf = el => el.dataset.cKind || (el.classList.contains('pilot-node') ? 'pieza de la figura'
  : el.closest('.ex-key') ? 'punto clave' : el.matches('h2') ? 'pregunta' : el.matches('.ex-a') ? 'respuesta corta'
  : el.matches('tr') ? 'fila de tabla' : el.matches('.ex-rm-bar') ? 'tarea del plan' : el.matches('.ex-risk-item') ? 'riesgo'
  : el.matches('.nest-title') ? 'contenedor' : el.matches('figcaption, .ex-cap') ? 'conclusión de la figura' : el.matches('li') ? 'punto de lista' : el.matches('.lede') ? 'introducción' : 'párrafo');
const textOf = el => [...el.childNodes].filter(n => !(n.nodeType === 1 && n.matches('.ex-badge, .ex-more, .ex-lv, .ex-see, sup'))).map(n => n.nodeType === 1 && n.querySelector('sup') ? textOf(n) : n.textContent).join('').replace(/\s+/g, ' ').trim();
function labelOf(el) {
  if (el.dataset.cLabel) return el.dataset.cLabel;
  const strong = el.matches('.pilot-node, .ex-rm-bar, .ex-risk-item') && el.querySelector('strong, b');
  if (strong) return strong.textContent.trim();
  if (el.matches('tr')) return (el.cells[0] || el).textContent.trim();
  const t = textOf(el);
  const w = t.split(' ');
  return w.length > 9 ? w.slice(0, 9).join(' ') + '…' : t;
}
const sectionOf = el => { const s = el.closest('.ex-q'); return s ? {id: s.id, titulo: s.querySelector('h2').textContent.trim()} : el.closest('.ex-key') ? {id: 'lo-importante', titulo: 'Lo importante'} : {id: 'inicio', titulo: 'Inicio'}; };
const counters = {};
$$(COMMENTABLE).forEach(el => {
  if (el.closest('.ex-pop, .ex-index, [data-no-c]')) return;
  if (!el.dataset.c) {
    const s = sectionOf(el).id, k = el.matches('.pilot-node') && el.id ? el.id : null;
    counters[s] = (counters[s] || 0) + 1;
    el.dataset.c = k || `${s}-${counters[s]}`;
  }
  if (el.matches('.pilot-node, li, .ex-rm-bar, .ex-risk-item') && getComputedStyle(el).position === 'static') el.style.position = 'relative';
});

/* ---------- Info affordances ---------- */
$$('[data-info]').forEach(el => {
  const tpl = document.getElementById(el.dataset.info);
  if (!tpl) { delete el.dataset.info; return; }
  if (!el.matches('.pilot-node')) {
    el.classList.add('ex-has-info');
    const b = document.createElement('button');
    b.type = 'button'; b.className = 'ex-more'; b.dataset.for = el.dataset.c || '';
    b.setAttribute('aria-label', 'Más información: ' + (tpl.dataset.title || labelOf(el)));
    b.innerHTML = '<svg aria-hidden="true" viewBox="0 0 16 16"><use href="#px-plus"/></svg>';
    b.addEventListener('click', e => { e.stopPropagation(); openInfo(el); });
    el.after(b);
  } else {
    el.setAttribute('aria-description', 'Enter para más información; tecla c o clic derecho para comentar');
  }
});

/* ---------- Tooltips ---------- */
const pop = document.createElement('div');
pop.className = 'ex-pop'; pop.hidden = true; pop.setAttribute('role', 'dialog'); pop.setAttribute('aria-modal', 'false');
body.append(pop);
let anchor = null, anchorPoint = null, popKind = null;
function place() {
  if (pop.hidden || !anchor) return;
  if (matchMedia('(max-width:760px)').matches) { pop.style.left = ''; pop.style.top = ''; return; }
  const r = anchorPoint ? {left: anchorPoint.x, right: anchorPoint.x, top: anchorPoint.y, bottom: anchorPoint.y, width: 0} : anchor.getBoundingClientRect();
  const w = pop.offsetWidth, h = pop.offsetHeight, m = 12, gap = 10, vw = innerWidth, vh = innerHeight;
  let top, left = Math.max(m, Math.min(r.left, vw - w - m));
  if (r.bottom + gap + h <= vh - m) top = r.bottom + gap;
  else if (r.top - gap - h >= m) top = r.top - gap - h;
  else {
    // Neither below nor above fits: sit beside the anchor so it stays visible.
    top = Math.max(m, Math.min(r.top, vh - h - m));
    left = r.right + gap + w <= vw - m ? r.right + gap : Math.max(m, r.left - gap - w);
  }
  pop.style.left = left + 'px'; pop.style.top = top + 'px';
  pop.style.transformOrigin = top < r.top ? 'bottom left' : 'top left';
}
addEventListener('scroll', () => requestAnimationFrame(place), {passive: true});
addEventListener('resize', () => requestAnimationFrame(place));
function show(el, kind, html, point) {
  closePop(false);
  anchor = el; anchorPoint = point || null; popKind = kind;
  pop.className = 'ex-pop ' + (kind === 'info' ? 'ex-info' : 'ex-comment');
  pop.innerHTML = html; pop.hidden = false;
  pop.setAttribute('aria-labelledby', 'ex-pop-t');
  el.classList.add('ex-on');
  place(); requestAnimationFrame(() => pop.classList.add('on'));
  hideHint(); state.pistas = (state.pistas || 0) + 1; save();
}
function closePop(restore = true) {
  if (pop.hidden) return;
  pop.classList.remove('on'); pop.hidden = true;
  if (anchor) { anchor.classList.remove('ex-on'); if (restore && anchor.matches('button, a, [tabindex]')) anchor.focus({preventScroll: true}); }
  anchor = null; popKind = null;
}
document.addEventListener('pointerdown', e => { if (!pop.hidden && !pop.contains(e.target) && !(anchor && anchor.contains(e.target))) closePop(false); });

function openComment(el, point) {
  const id = el.dataset.c, prev = state.comentarios[id] || {}, sec = sectionOf(el), label = labelOf(el), kind = kindOf(el);
  const marks = new Set(prev.marcas || []);
  show(el, 'comment', `
    <div class="ex-pop-h"><h3 id="ex-pop-t">Comentar «${esc(label)}»</h3><button type="button" class="ex-pop-x" data-x aria-label="Cerrar">${ICON('close')}</button></div>
    <p class="ex-where">${esc(kind[0].toUpperCase() + kind.slice(1))} · ${esc(sec.titulo)}</p>
    <div class="ex-chips" role="group" aria-label="Marcas rápidas">${CHIPS.map(c => `<button type="button" class="ex-chip" aria-pressed="${marks.has(c)}">${c}</button>`).join('')}</div>
    <label class="ex-sr" for="ex-txt">Tu comentario sobre ${esc(label)}</label>
    <textarea id="ex-txt" placeholder="¿Qué te gustaría que cambie o que te explique?">${esc(prev.texto || '')}</textarea>
    <div class="ex-pop-f"><span class="ex-grow">Se guarda solo · <kbd>Esc</kbd> cerrar</span>${prev.ts ? '<button type="button" class="ex-btn quiet" data-del>Quitar</button>' : ''}<button type="button" class="ex-btn primary" data-ok>Listo</button></div>`, point);
  const ta = $('textarea', pop);
  ta.focus({preventScroll: true}); ta.setSelectionRange(ta.value.length, ta.value.length);
  // Autosave: what the reader types is never lost, even if they click away or press Send with the tooltip open.
  let t;
  $$('.ex-chip', pop).forEach(c => c.addEventListener('click', () => { c.setAttribute('aria-pressed', String(c.getAttribute('aria-pressed') !== 'true')); commit(false); }));
  ta.addEventListener('input', () => { clearTimeout(t); t = setTimeout(() => commit(false), 250); });
  function commit(close = true) {
    clearTimeout(t);
    const texto = ta.value.trim(), m = $$('.ex-chip[aria-pressed=true]', pop).map(c => c.textContent);
    if (!texto && !m.length) delete state.comentarios[id];
    else state.comentarios[id] = {id, tipo: kind, etiqueta: label, seccion: sec.id, pregunta: sec.titulo, nivel: LEVELS[+(el.closest('.ex-q')?.dataset.ver || state.nivel)], marcas: m, texto, cita: el.matches('p, li') ? textOf(el).slice(0, 280) : '', ts: new Date().toISOString()};
    save(); renderComments();
    if (close) { closePop(); say(state.comentarios[id] ? `Comentario guardado en ${label}` : `Comentario quitado de ${label}`); }
  }
  $('[data-ok]', pop).addEventListener('click', () => commit());
  $('[data-x]', pop).addEventListener('click', () => closePop());
  const del = $('[data-del]', pop); if (del) del.addEventListener('click', () => { ta.value = ''; $$('.ex-chip', pop).forEach(c => c.setAttribute('aria-pressed', 'false')); commit(); });
  ta.addEventListener('keydown', e => { if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) { e.preventDefault(); commit(); } });
}
function openInfo(el, point) {
  const tpl = document.getElementById(el.dataset.info);
  if (!tpl) return false;
  const title = tpl.dataset.title || labelOf(el);
  show(el, 'info', `
    <div class="ex-pop-h"><h3 id="ex-pop-t" tabindex="-1">${esc(title)}</h3><button type="button" class="ex-pop-x" data-x aria-label="Cerrar">${ICON('close')}</button></div>
    <div class="ex-info-b"></div>
    <div class="ex-pop-f"><span class="ex-grow">${tpl.dataset.more ? `<a href="#${esc(tpl.dataset.more)}" data-jump>Ver dónde se explica</a>` : ''}</span><button type="button" class="ex-btn" data-c-here>${ICON('note')}Comentar</button></div>`, point);
  $('.ex-info-b', pop).append(tpl.content.cloneNode(true));
  $('[data-x]', pop).addEventListener('click', () => closePop());
  $('[data-c-here]', pop).addEventListener('click', () => openComment(el));
  const j = $('[data-jump]', pop); if (j) j.addEventListener('click', e => { e.preventDefault(); closePop(false); jump(document.getElementById(tpl.dataset.more)); });
  place(); $('#ex-pop-t', pop).focus({preventScroll: true});
  return true;
}

/* ---------- Click model ---------- */
const CONTROLS = 'a, input, textarea, select, label, summary, .ex-more, .ex-deeper, .ex-btn, .ex-chip, .ex-seg, .pilot-control, .ex-check, .ex-option, dialog';
let suppressClick = false;
document.addEventListener('click', e => {
  if (suppressClick) { suppressClick = false; e.preventDefault(); return; }
  const badge = e.target.closest('.ex-cbadge, .ex-inline-badge');
  if (badge) { const el = document.querySelector(`[data-c="${badge.dataset.for}"]`); if (el) { e.preventDefault(); openComment(el); } return; }
  if (pop.contains(e.target) || e.target.closest(CONTROLS)) return;
  const el = e.target.closest('[data-info]');
  if (!el || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
  const sel = getSelection();
  if (sel && !sel.isCollapsed && el.contains(sel.anchorNode)) return;
  if (anchor === el && popKind === 'info') { closePop(false); return; }
  e.preventDefault(); openInfo(el);
});
document.addEventListener('contextmenu', e => {
  const el = e.target.closest('[data-c]');
  if (!el || pop.contains(e.target) || e.target.closest('a, input, textarea, select')) return;
  e.preventDefault(); openComment(el, {x: e.clientX, y: e.clientY});
});
let pressTimer;
document.addEventListener('pointerdown', e => {
  if (e.pointerType !== 'touch') return;
  const el = e.target.closest('[data-c]'); if (!el) return;
  pressTimer = setTimeout(() => { suppressClick = true; openComment(el); }, 520);
});
['pointerup', 'pointercancel', 'pointermove'].forEach(t => document.addEventListener(t, e => { if (t !== 'pointermove' || Math.abs(e.movementY) > 3) clearTimeout(pressTimer); }, {passive: true}));

/* Hover hint: teaches the click model; fades out once the reader has used it a few times. */
const hint = document.createElement('div');
hint.className = 'ex-hint'; hint.setAttribute('aria-hidden', 'true');
body.append(hint);
let hintTimer, hintEl;
function hideHint() { clearTimeout(hintTimer); hint.classList.remove('on'); hintEl = null; }
if (matchMedia('(hover:hover) and (pointer:fine)').matches) {
  document.addEventListener('pointerover', e => {
    const el = e.target.closest('[data-c]');
    if (!el || el === hintEl || !pop.hidden || (state.pistas || 0) >= 6 || e.target.closest(CONTROLS)) { if (!el) hideHint(); return; }
    hideHint(); hintEl = el;
    hintTimer = setTimeout(() => {
      const info = el.matches('[data-info]');
      hint.innerHTML = `${info ? '<span><i class="ex-mouse l"><i></i><i></i></i>Más información</span><b></b>' : ''}<span><i class="ex-mouse r"><i></i><i></i></i>Comentar</span>`;
      const r = el.getBoundingClientRect();
      hint.style.left = Math.min(innerWidth - hint.offsetWidth - 12, Math.max(12, r.right - hint.offsetWidth)) + 'px';
      hint.style.top = Math.max(64, r.top - 40) + 'px';
      hint.classList.add('on');
    }, 650);
  });
  document.addEventListener('pointerleave', hideHint);
  addEventListener('scroll', hideHint, {passive: true});
}

/* ---------- Comment badges, counts and the sheet ---------- */
function renderComments() {
  $$('.ex-cbadge, .ex-inline-badge').forEach(b => b.remove());
  const list = Object.values(state.comentarios);
  list.forEach(c => {
    const el = document.querySelector(`[data-c="${CSS.escape(c.id)}"]`); if (!el) return;
    const b = document.createElement('button');
    b.type = 'button'; b.dataset.for = c.id;
    b.setAttribute('aria-label', 'Ver tu comentario sobre ' + c.etiqueta);
    b.innerHTML = ICON('note');
    if (el.matches('.pilot-node, .ex-rm-bar, .ex-risk-item, .ex-key li')) { b.className = 'ex-badge ex-cbadge'; el.append(b); }
    else if (el.matches('tr')) { b.className = 'ex-badge ex-inline-badge'; (el.cells[el.cells.length - 1] || el).append(b); }
    else { b.className = 'ex-badge ex-inline-badge'; el.append(b); }
  });
  $$('[data-ex-count]').forEach(n => { n.textContent = list.length; });
  $$('.ex-index a').forEach(a => {
    const id = a.getAttribute('href').slice(1), n = list.filter(c => c.seccion === id).length;
    let b = $('.ex-badge', a); if (!n) { if (b) b.remove(); return; }
    if (!b) { b = document.createElement('span'); b.className = 'ex-badge'; a.append(b); }
    b.innerHTML = `${ICON('note')}${n}`; b.setAttribute('aria-label', n + ' comentarios');
  });
}

const sheet = document.createElement('dialog');
sheet.className = 'ex-sheet'; sheet.setAttribute('aria-labelledby', 'ex-sheet-t');
body.append(sheet);
function openSheet(title, inner, foot) {
  sheet.innerHTML = `<div class="ex-sheet-h"><h2 id="ex-sheet-t">${title}</h2><button type="button" class="ex-pop-x" data-x aria-label="Cerrar">${ICON('close')}</button></div><div class="ex-sheet-b"></div>${foot || ''}`;
  const b = $('.ex-sheet-b', sheet); typeof inner === 'string' ? (b.innerHTML = inner) : b.append(inner);
  $('[data-x]', sheet).addEventListener('click', () => sheet.close());
  closePop(false); sheet.showModal();
}
sheet.addEventListener('click', e => { if (e.target === sheet) sheet.close(); });
function showComments() {
  const list = Object.values(state.comentarios);
  if (!list.length) return openSheet('Tus comentarios', '<p class="ex-empty">Aún no comentas nada. Haz clic derecho en cualquier párrafo, pieza o punto para dejar un comentario; clic en lo que tiene el signo + para ver más.</p>', sendFoot());
  const groups = {};
  list.forEach(c => { (groups[c.pregunta] = groups[c.pregunta] || []).push(c); });
  const ul = document.createElement('div'); ul.className = 'ex-clist';
  Object.entries(groups).forEach(([q, cs]) => {
    ul.insertAdjacentHTML('beforeend', `<h3>${esc(q)}</h3>`);
    cs.forEach(c => {
      const b = document.createElement('button'); b.type = 'button';
      b.innerHTML = `<b>${esc(c.etiqueta)}</b><small>${esc(c.tipo)}</small>${c.texto ? `<p>${esc(c.texto)}</p>` : ''}${c.marcas.length ? `<span class="ex-chips">${c.marcas.map(m => `<span class="ex-chip" aria-pressed="true">${esc(m)}</span>`).join('')}</span>` : ''}`;
      b.addEventListener('click', () => { sheet.close(); const el = document.querySelector(`[data-c="${CSS.escape(c.id)}"]`); if (el) { jump(el, false); setTimeout(() => openComment(el), reduced ? 0 : 420); } });
      ul.append(b);
    });
  });
  openSheet(`Tus comentarios (${list.length})`, ul, sendFoot());
}
const sendFoot = () => `<div class="ex-sheet-send"><span>Se envían al chat con el nombre de lo que comentaste.</span><button type="button" class="ex-btn primary" data-ex-send>${ICON('send')}Enviar</button></div>`;
function showTerms() {
  const t = document.getElementById('ex-terminos');
  openSheet('Términos', t ? t.content.cloneNode(true) : '<p class="ex-empty">Esta página no define términos.</p>');
}
function showKeys() {
  openSheet('Atajos', `<dl class="ex-keys">
    <dt><i class="ex-mouse l"><i></i><i></i></i></dt><dd>Clic en lo que tiene el signo +: más información</dd>
    <dt><i class="ex-mouse r"><i></i><i></i></i></dt><dd>Clic derecho en cualquier cosa: comentarla</dd>
    <dt><kbd>1</kbd><kbd>2</kbd><kbd>3</kbd></dt><dd>Nivel: Resumen, Cómo funciona, Técnico</dd>
    <dt><kbd>J</kbd><kbd>K</kbd></dt><dd>Siguiente y anterior pregunta</dd>
    <dt><kbd>/</kbd></dt><dd>Ir a una pregunta, pieza o término</dd>
    <dt><kbd>C</kbd></dt><dd>Comentar lo enfocado o la pregunta actual</dd>
    <dt><kbd>I</kbd></dt><dd>Más información de lo enfocado</dd>
    <dt><kbd>Esc</kbd></dt><dd>Cerrar</dd></dl>`);
}

/* ---------- Jump, index, scroll spy, resume ---------- */
function jump(el, flash = true) {
  if (!el) return;
  reveal(el);
  requestAnimationFrame(() => {
    el.scrollIntoView({block: el.matches('.ex-q') ? 'start' : 'center', behavior: reduced ? 'auto' : 'smooth'});
    if (flash) { el.classList.remove('ex-flash'); void el.offsetWidth; el.classList.add('ex-flash'); }
    const s = el.closest('.ex-q'); if (s && history.replaceState) history.replaceState(null, '', '#' + s.id);
  });
}
document.addEventListener('click', e => {
  const a = e.target.closest('a[href^="#"]'); if (!a || a.closest('.ex-pop')) return;
  const t = document.getElementById(decodeURIComponent(a.getAttribute('href').slice(1))); if (!t) return;
  e.preventDefault(); jump(t, !t.matches('.ex-q, main'));
});
const index = $('.ex-index ol');
if (index && !index.children.length) sections.forEach(s => {
  index.insertAdjacentHTML('beforeend', `<li><a href="#${s.id}"><i class="ex-dot"></i><span><b>${esc(s.querySelector('h2').textContent)}</b>${s.dataset.resumen ? `<small>${esc(s.dataset.resumen)}</small>` : ''}</span></a></li>`);
});
const pos = $('[data-ex-pos]');
let current = null;
const spy = new IntersectionObserver(entries => {
  const vis = sections.filter(s => { const r = s.getBoundingClientRect(); return r.top < innerHeight * .45 && r.bottom > 90; });
  const s = vis[vis.length - 1] || null; if (!s || s === current) return;
  current = s;
  $$('.ex-index a').forEach(a => a.setAttribute('aria-current', String(a.getAttribute('href') === '#' + s.id)));
  if (!state.visto.includes(s.id)) state.visto.push(s.id);
  $$('.ex-index a').forEach(a => a.classList.toggle('visited', state.visto.includes(a.getAttribute('href').slice(1)) && a.getAttribute('aria-current') !== 'true'));
  if (pos) pos.textContent = `Pregunta ${sections.indexOf(s) + 1} de ${sections.length}`;
  state.donde = s.id; save();
}, {rootMargin: '-80px 0px -40% 0px', threshold: [0, .2, .6, 1]});
const startedAt = state.donde;
sections.forEach(s => spy.observe(s));
function step(d) {
  const i = current ? sections.indexOf(current) : -1;
  const n = sections[Math.min(sections.length - 1, Math.max(0, i + d))]; if (n) jump(n, false);
}

const toast = document.createElement('div');
toast.className = 'ex-toast'; toast.hidden = true; toast.setAttribute('role', 'status');
body.append(toast);
let toastTimer;
function showToast(html, ms = 8000) {
  toast.innerHTML = html; toast.hidden = false; requestAnimationFrame(() => toast.classList.add('on'));
  clearTimeout(toastTimer); if (ms) toastTimer = setTimeout(hideToast, ms);
  const x = $('[data-x]', toast); if (x) x.addEventListener('click', hideToast);
}
function hideToast() { toast.classList.remove('on'); setTimeout(() => { toast.hidden = true; }, 250); }
if (startedAt && !location.hash && sections[0] && startedAt !== sections[0].id) {
  const s = document.getElementById(startedAt);
  if (s) setTimeout(() => {
    if (scrollY > 200) return;
    showToast(`<span>Te quedaste en «${esc(s.querySelector('h2').textContent)}»</span><button type="button" class="ex-btn" data-go>Seguir ahí</button><button type="button" class="ex-btn quiet" data-x aria-label="Cerrar">${ICON('close')}</button>`);
    $('[data-go]', toast).addEventListener('click', () => { hideToast(); jump(s, false); });
  }, 600);
}

/* ---------- Quick jump palette ---------- */
const palette = document.createElement('dialog');
palette.className = 'ex-palette'; palette.setAttribute('aria-label', 'Ir a');
palette.innerHTML = `<input type="text" role="combobox" aria-expanded="true" aria-controls="ex-pal-l" aria-autocomplete="list" placeholder="Busca una pregunta, pieza, punto o término" aria-label="Buscar"><ul id="ex-pal-l" role="listbox"></ul><div class="ex-palette-f"><span><kbd>↑</kbd><kbd>↓</kbd> elegir</span><span><kbd>↵</kbd> ir</span><span><kbd>Esc</kbd> cerrar</span></div>`;
body.append(palette);
const palItems = () => [
  ...sections.map(s => ({icon: 'question', t: s.querySelector('h2').textContent, k: 'Pregunta', el: s})),
  ...$$('.ex-key li').map((li, i) => ({icon: 'flag', t: labelOf(li), k: 'Lo importante ' + (i + 1), el: document.getElementById((li.querySelector('a') || {}).hash?.slice(1)) || li})),
  ...$$('[data-info]').map(el => ({icon: 'plus', t: document.getElementById(el.dataset.info)?.dataset.title || labelOf(el), k: 'Pieza · ' + sectionOf(el).titulo, el, info: true})),
  ...[...(document.getElementById('ex-terminos')?.content.querySelectorAll('dt') || [])].map(dt => ({icon: 'note', t: dt.textContent, k: 'Término', term: true}))
];
let palSel = 0, palList = [];
function renderPal() {
  const q = norm($('input', palette).value.trim()), all = palItems();
  palList = q ? all.filter(i => norm(i.t + ' ' + i.k).includes(q)) : all;
  palSel = Math.min(palSel, Math.max(0, palList.length - 1));
  $('ul', palette).innerHTML = palList.length ? palList.map((i, n) => `<li role="option" id="ex-pal-${n}" aria-selected="${n === palSel}">${ICON(i.icon)}<b>${esc(i.t)}</b><small>${esc(i.k)}</small></li>`).join('') : '<li aria-disabled="true"><span></span><b>Sin resultados</b></li>';
  $('input', palette).setAttribute('aria-activedescendant', 'ex-pal-' + palSel);
  const cur = $('[aria-selected=true]', palette); if (cur) cur.scrollIntoView({block: 'nearest'});
}
function goPal(i) {
  const it = palList[i]; if (!it) return;
  palette.close();
  if (it.term) return showTerms();
  jump(it.el, !it.el.matches('.ex-q'));
  if (it.info) setTimeout(() => openInfo(it.el), reduced ? 0 : 450);
}
function openPalette() { closePop(false); $('input', palette).value = ''; palSel = 0; renderPal(); palette.showModal(); $('input', palette).focus(); }
$('input', palette).addEventListener('input', () => { palSel = 0; renderPal(); });
$('input', palette).addEventListener('keydown', e => {
  if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); palSel = (palSel + (e.key === 'ArrowDown' ? 1 : -1) + palList.length) % Math.max(1, palList.length); renderPal(); }
  if (e.key === 'Enter') { e.preventDefault(); goPal(palSel); }
});
$('ul', palette).addEventListener('click', e => { const li = e.target.closest('li[id]'); if (li) goPal(+li.id.split('-').pop()); });
palette.addEventListener('click', e => { if (e.target === palette) palette.close(); });

/* ---------- Click-model hint where the index legend is hidden ---------- */
const meta = $('.ex-head');
if (meta && !state.howtoVisto) {
  const touch = matchMedia('(hover:none)').matches;
  meta.insertAdjacentHTML('beforeend', `<p class="ex-howto" data-no-c><span>${ICON('plus')}${touch ? 'Toca el + para ver más' : 'Clic en el + para ver más'}</span><span>${ICON('note')}${touch ? 'Mantén presionado para comentar' : 'Clic derecho para comentar'}</span><button type="button" class="ex-pop-x" aria-label="Entendido, ocultar">${ICON('close')}</button></p>`);
  const h = $('.ex-howto', meta);
  $('button', h).addEventListener('click', () => { h.hidden = true; state.howtoVisto = true; save(); });
}

/* ---------- Narrow screens hide connectors, so each node lists where it leads ---------- */
$$('.ex-q .atlas-graph[data-edges], .ex-q .atlas-graph[data-buses]').forEach(g => {
  const name = id => { const n = document.getElementById(id); return n ? (n.querySelector('strong') || n).textContent.trim() : id; };
  const out = {};
  try { JSON.parse(g.dataset.edges || '[]').forEach(([f, t, l]) => (out[f] = out[f] || []).push([t, l])); } catch {}
  try { JSON.parse(g.dataset.buses || '[]').forEach(([f, ts, l]) => ts.forEach(t => (out[f] = out[f] || []).push([t, l]))); } catch {}
  Object.entries(out).forEach(([f, list]) => {
    const n = document.getElementById(f); if (!n || n.parentElement !== g) return;
    n.insertAdjacentHTML('afterend', `<div class="ex-out" data-no-c aria-hidden="true">${list.map(([t, l]) => `<span>${ICON('right')}${l ? `<b>${esc(l)}</b>` : ''}${esc(name(t))}</span>`).join('')}</div>`);
  });
});

/* ---------- Comparison tables: on narrow screens they scroll sideways, so say so ---------- */
$$('.ex-compare').forEach(t => {
  const n = t.tHead ? t.tHead.rows[0].cells.length - 1 : 0; if (n < 2) return;
  const msg = t.dataset.swipe || 'Desliza la tabla para ver todas las columnas';
  t.insertAdjacentHTML('beforebegin', `<p class="ex-swipe" data-no-c>${ICON('right')}${esc(msg)}</p>`);
});

/* ---------- Scroll-linked steps: each step lights its pieces in the sticky figure ---------- */
$$('.ex-scrolly').forEach(sc => {
  const steps = $$(':scope > ol > li', sc), nodes = $$('.ex-scrolly-fig .pilot-node', sc);
  const set = li => {
    steps.forEach(s => s.classList.toggle('on', s === li));
    const ids = (li.dataset.nodes || '').split(/\s+/).filter(Boolean);
    nodes.forEach(n => { n.classList.toggle('step-on', ids.includes(n.id)); n.classList.toggle('step-dim', ids.length > 0 && !ids.includes(n.id)); });
  };
  const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) set(e.target); }), {rootMargin: '-45% 0px -50% 0px'});
  steps.forEach(s => io.observe(s));
  if (steps[0]) set(steps[0]);
});

/* ---------- Self-check and decisions ---------- */
$$('.ex-check fieldset').forEach(f => f.addEventListener('change', () => {
  const chosen = $('input:checked', f); if (!chosen) return;
  f.classList.add('answered');
  const v = $('.ex-verdict', f); if (v) v.textContent = chosen.hasAttribute('data-ok') ? 'Correcto. ' : 'No exactamente. ';
}));
const pending = () => $$('[data-required]').filter(d => !$('input:checked', d)).map(d => d.dataset.required);

/* ---------- Send ---------- */
function payload() {
  const all = Object.values(state.comentarios);
  const porSeccion = {}, porPieza = {};
  all.forEach(c => {
    const txt = [c.marcas.join(', '), c.texto].filter(Boolean).join(': ');
    if (c.tipo === 'pregunta') porSeccion[c.seccion] = txt;
    else if (c.tipo === 'pieza de la figura') porPieza[c.id] = txt;
  });
  const respuestas = {};
  $$('[data-required], .ex-decide[data-name]').forEach(d => { const k = d.dataset.required || d.dataset.name, i = $('input:checked', d); respuestas[k] = i ? i.value : null; });
  const autoevaluacion = {};
  $$('.ex-check fieldset').forEach((f, n) => { const i = $('input:checked', f); autoevaluacion[f.id || 'p' + (n + 1)] = i ? {elegida: i.value, correcta: i.hasAttribute('data-ok')} : null; });
  const nivelTxt = $('[name="ex-nivel-lectura"]:checked');
  return {pagina: slug, version: 2, enviado: new Date().toISOString(), nivel_lectura: LEVELS[state.nivel],
    respuestas, respuestas_pendientes: pending(), autoevaluacion,
    comentarios: {nivel: nivelTxt ? nivelTxt.value : null, cambiarias: ($('#ex-cambiarias') || {}).value || '', por_seccion: porSeccion, por_pieza: porPieza,
      por_elemento: all.map(({id, tipo, etiqueta, seccion, pregunta, nivel, marcas, texto, cita}) => ({id, tipo, etiqueta, seccion, pregunta, nivel, marcas, texto, cita}))}};
}
async function send(force) {
  const p = pending();
  const empty = !Object.keys(state.comentarios).length && !$('.ex-check input:checked, [name="ex-nivel-lectura"]:checked') && !(($('#ex-cambiarias') || {}).value || '').trim();
  if (empty && !force) {
    showToast(`<span>Aún no comentas nada.</span><button type="button" class="ex-btn" data-go>Seguir leyendo</button><button type="button" class="ex-btn quiet" data-force>Enviar así</button>`, 0);
    $('[data-go]', toast).addEventListener('click', hideToast);
    $('[data-force]', toast).addEventListener('click', () => { hideToast(); send(true); });
    return;
  }
  if (p.length && !force) {
    showToast(`<span>Falta ${p.length === 1 ? 'una respuesta necesaria' : p.length + ' respuestas necesarias'}</span><button type="button" class="ex-btn" data-go>Ir</button><button type="button" class="ex-btn quiet" data-force>Enviar así</button>`, 0);
    $('[data-go]', toast).addEventListener('click', () => { hideToast(); jump($(`[data-required="${p[0]}"]`)); });
    $('[data-force]', toast).addEventListener('click', () => { hideToast(); send(true); });
    return;
  }
  const data = payload(), json = JSON.stringify(data, null, 2);
  try {
    const r = await fetch('enviar', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: json});
    if (!r.ok) throw new Error(r.status);
    if (sheet.open) sheet.close();
    showToast(`<span>Enviado: ${data.comentarios.por_elemento.length} comentarios. Ya puedes volver al chat.</span><button type="button" class="ex-btn quiet" data-x aria-label="Cerrar">${ICON('close')}</button>`, 0);
  } catch {
    try { await navigator.clipboard.writeText(json); showToast('<span>No pude enviarlo; copié tus comentarios. Pégalos en el chat.</span><button type="button" class="ex-btn quiet" data-x aria-label="Cerrar">' + ICON('close') + '</button>', 0); }
    catch { openSheet('Copia esto en el chat', `<textarea readonly style="width:100%;min-height:60vh;font:13px/1.5 Geist,sans-serif">${esc(json)}</textarea>`); }
  }
}

/* ---------- Wiring ---------- */
document.addEventListener('click', e => {
  const t = e.target.closest('[data-ex-open], [data-ex-send]'); if (!t) return;
  if (t.matches('[data-ex-send]')) return send(false);
  ({comentarios: showComments, terminos: showTerms, buscar: openPalette, atajos: showKeys})[t.dataset.exOpen]?.();
});
document.addEventListener('keydown', e => {
  if (e.key === 'Escape' && !pop.hidden) { e.preventDefault(); closePop(); return; }
  if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') { e.preventDefault(); return palette.open ? palette.close() : openPalette(); }
  if (e.metaKey || e.ctrlKey || e.altKey || e.target.closest('input, textarea, select, [contenteditable], dialog')) return;
  const k = e.key.toLowerCase(), f = document.activeElement;
  if (k === '1' || k === '2' || k === '3') setLevel(+k);
  else if (k === 'j') step(1);
  else if (k === 'k') step(-1);
  else if (k === '/') { e.preventDefault(); openPalette(); }
  else if (e.key === '?') showKeys();
  else if (k === 'i' && f && f.matches('[data-info]')) openInfo(f);
  else if (k === 'c') { const el = f && f.closest('[data-c]') || current?.querySelector('h2'); if (el) { e.preventDefault(); if (el.matches('h2')) el.scrollIntoView({block: 'nearest'}); openComment(el); } }
  else return;
});
applyLevels(false);
renderComments();
})();
