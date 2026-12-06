/* Comparison page (technologies, stacks, services, providers): renders comparativa.json (embedded as
   #comparativa-datos by scripts/comparativa.py). Load order: figuras.js, nucleo.js, comparativa.js, complementos.js.
   The weight sliders recompute the ranking in the page; the workbook's Matriz sheet does the same with formulas. */
(() => {
'use strict';
const X = window.exNucleo;
const D = X && X.datos('comparativa-datos');
if (!D) return;
const C = D.calculo || {};
const {h, link, fill, state} = X;
const F = X.formatos(D);
const ops = D.opciones || [], crits = D.criterios || [], reqs = D.requisitos || [], escs = D.escenarios || [];
const byId = Object.fromEntries(ops.map(o => [o.id, o]));
X.quitar({requisitos: reqs.length, matriz: crits.length, metricas: escs.length, sensibilidad: crits.length,
  procedimiento: (D.procedimiento || []).length, riesgos: (D.riesgos || []).length, mensajes: (D.mensajes || []).length},
  {requisitos: 'requisitos', matriz: 'matriz', metricas: 'metricas', sensibilidad: 'sensibilidad', procedimiento: 'pasos',
   riesgos: 'riesgos', mensajes: 'mensajes'});
X.valores(C, F);

const corto = o => o.corto || o.nombre;
const val = (o, c) => ((o.puntajes || {})[c] || {}).valor || 0;
const gate = id => (C.opciones || {})[id] || {requisitos: 'pasa', fallan: []};
function puntajes(w) {
  const tot = crits.reduce((s, c) => s + (w[c.id] || 0), 0);
  return Object.fromEntries(ops.map(o => [o.id, tot ? crits.reduce((s, c) => s + (w[c.id] || 0) * val(o, c.id), 0) / tot : 0]));
}

// option detail templates
const tpls = document.createDocumentFragment();
for (const o of ops) {
  const t = h('template', {id: 'op-' + o.id, 'data-title': o.nombre, 'data-more': 'opciones'});
  t.content.append(h('p', {class: 'ex-role'}, o.resumen || o.nombre), h('ul', null,
    o.version && h('li', null, h('b', null, 'Versión'), o.version),
    o.licencia && h('li', null, h('b', null, 'Licencia'), o.licencia),
    crits.map(c => { const p = (o.puntajes || {})[c.id]; return p && h('li', null, h('b', null, `${c.nombre}: ${p.valor}/5`), p.razon || ''); })));
  if (o.excepcion) t.content.append(h('p', {class: 'ex-limit'}, h('b', null, 'Excepción. '), o.excepcion));
  tpls.append(t);
}
document.body.append(tpls);

// ranking: bars that follow the weights
const rank = h('ol', {class: 'ex-rank'});
function pintar(w) {
  const sc = puntajes(w);
  const ok = ops.filter(o => gate(o.id).requisitos !== 'no').sort((a, b) => sc[b.id] - sc[a.id]);
  const out = ops.filter(o => gate(o.id).requisitos === 'no');
  rank.replaceChildren(...ok.concat(out).map((o, i) => {
    const g = gate(o.id), dead = g.requisitos === 'no';
    return h('li', {class: 'ex-rank-row' + (dead ? ' is-out' : ''), 'data-c': 'op-' + o.id, 'data-c-label': o.nombre},
      h('span', {class: 'ex-rank-n'}, dead ? '—' : String(i + 1)),
      h('span', {class: 'ex-rank-name'}, h('button', {type: 'button', class: 'ex-btn quiet', 'data-info': 'op-' + o.id}, o.nombre),
        h('small', null, dead ? `Descartada: no pasa ${g.fallan.join(', ')}` : (o.resumen || ''))),
      h('span', {class: 'ex-rank-track'}, h('span', {class: 'ex-rank-bar', style: `width:${(sc[o.id] / 5 * 100).toFixed(1)}%`})),
      h('b', null, F.N2.format(sc[o.id])), state(g.requisitos));
  }));
}
const base = Object.fromEntries(crits.map(c => [c.id, c.peso ?? 1]));
pintar(base);
fill('#cmp-ranking', rank);

// weights: one slider per criterion
const w = Object.assign({}, base);
const sliders = crits.map(c => {
  const out = h('output', null, String(w[c.id]));
  const inp = h('input', {type: 'range', min: '0', max: '5', step: '0.5', value: String(w[c.id]), 'aria-label': 'Peso de ' + c.nombre});
  inp.addEventListener('input', () => { w[c.id] = +inp.value; out.textContent = inp.value; pintar(w); });
  return h('label', {class: 'ex-weight'}, h('span', null, c.nombre, c.descripcion && h('small', null, c.descripcion)), inp, out);
});
const reset = h('button', {type: 'button', class: 'ex-btn'}, 'Pesos originales');
reset.addEventListener('click', () => {
  Object.assign(w, base);
  sliders.forEach((l, i) => { const inp = l.querySelector('input'); inp.value = base[crits[i].id]; l.querySelector('output').textContent = inp.value; });
  pintar(w);
});
fill('#cmp-pesos', h('div', {class: 'ex-weights'}, sliders), reset);

// matrix of scores
fill('#cmp-matriz', h('div', {class: 'ex-scroll', tabindex: '0', role: 'region', 'aria-label': 'Matriz de puntajes'}, h('table', {class: 'ex-compare ex-wide ex-heat', 'data-swipe': `Desliza la tabla para ver las ${ops.length} opciones`},
  h('thead', null, h('tr', null, h('th', {scope: 'col'}, 'Criterio'), h('th', {scope: 'col'}, 'Peso'), ops.map(o => h('th', {scope: 'col'}, o.nombre)))),
  h('tbody', null, crits.map(c => h('tr', null, h('th', {scope: 'row'}, c.nombre), h('td', {class: 'ex-num'}, String(base[c.id])),
    ops.map(o => { const p = (o.puntajes || {})[c.id]; return h('td', {class: 'ex-num ex-score', 'data-n': p ? p.valor : '', title: p && p.razon || ''}, p ? String(p.valor) : '—'); })))))));

// map: two criteria as axes, so options that are strong in different things land in opposite corners
const M = D.mapa || {};
const cx = crits.find(c => c.id === M.x), cy = crits.find(c => c.id === M.y);
if (cx && cy) {
  const sc0 = puntajes(base);
  const top = ops.filter(o => gate(o.id).requisitos !== 'no').sort((a, b) => sc0[b.id] - sc0[a.id]).slice(0, 2).map(o => o.id);
  const grid = h('div', {class: 'ex-map'});
  for (let y = 5; y >= 1; y--) {
    grid.append(h('span', {class: 'ex-map-y', 'aria-hidden': 'true'}, String(y)));
    for (let x = 1; x <= 5; x++) {
      const here = ops.filter(o => val(o, cx.id) === x && val(o, cy.id) === y);
      grid.append(h('div', {class: 'ex-map-cell' + (x >= 4 && y >= 4 ? ' is-both' : '')},
        here.map(o => h('span', {class: 'ex-map-dot' + (top.includes(o.id) ? ' is-top' : '') + (gate(o.id).requisitos === 'no' ? ' is-out' : ''),
          title: `${o.nombre}: ${cx.nombre} ${x}, ${cy.nombre} ${y}`}, corto(o)))));
    }
  }
  grid.append(h('span'), ...[1, 2, 3, 4, 5].map(x => h('span', {class: 'ex-map-x', 'aria-hidden': 'true'}, String(x))));
  const both = ops.some(o => val(o, cx.id) >= 4 && val(o, cy.id) >= 4);
  fill('#cmp-mapa', h('figure', {class: 'ex-mapfig', 'aria-label': `Mapa: ${cx.nombre} contra ${cy.nombre}`},
    h('p', {class: 'ex-map-ty'}, cy.nombre, ' ↑'), grid, h('p', {class: 'ex-map-tx'}, cx.nombre, ' →'),
    h('p', {class: 'ex-legend'}, h('i', {class: 'ex-sw is-top'}), 'Las dos primeras del ranking', h('i', {class: 'ex-sw is-both'}),
      both ? 'Fuerte en los dos (4 o más)' : 'Fuerte en los dos: ninguna llega')));
}

// requirements matrix
fill('#cmp-requisitos', h('div', {class: 'ex-scroll', tabindex: '0', role: 'region', 'aria-label': 'Requisitos por opción'}, h('table', {class: 'ex-compare ex-wide', 'data-swipe': `Desliza la tabla para ver las ${ops.length} opciones`},
  h('thead', null, h('tr', null, h('th', {scope: 'col'}, 'Requisito'), ops.map(o => h('th', {scope: 'col'}, o.nombre)))),
  h('tbody', null, reqs.map(r => h('tr', {'data-c-label': r.nombre}, h('th', {scope: 'row'}, `${r.id} · ${r.nombre}`, r.descripcion && h('small', null, r.descripcion)),
    ops.map(o => h('td', null, state((o.filtros || {})[r.id] || 'por confirmar')))))))));

// sensitivity: one cell per criterion and weight change, naming who wins; a dark cell is a change of winner
function ganador(ww) {
  const sc = puntajes(ww);
  const ok = ops.filter(o => gate(o.id).requisitos !== 'no').sort((a, b) => sc[b.id] - sc[a.id]);
  return {a: ok[0], b: ok[1], sc};
}
const g0 = ganador(base).a;
const FACT = [['Sin peso', 0], ['A la mitad', 0.5], ['+50 %', 1.5]];
let cambios = 0, casos = 0;
const sensRows = crits.map(c => h('tr', {'data-c-label': 'Sensibilidad: ' + c.nombre}, h('th', {scope: 'row'}, c.nombre, h('small', null, 'peso ' + base[c.id])),
  FACT.map(([, f]) => {
    const r = ganador(Object.assign({}, base, {[c.id]: base[c.id] * f}));
    if (!r.a) return h('td', null, '—');
    const flip = r.a.id !== g0.id; casos++; if (flip) cambios++;
    const m = r.b ? r.sc[r.a.id] - r.sc[r.b.id] : 0;
    return h('td', {class: 'ex-sens' + (flip ? ' is-flip' : '')}, h('b', null, corto(r.a)), h('small', null, m < 0.005 ? `empata con ${corto(r.b)}` : 'por ' + F.N2.format(m)));
  })));
if (g0) fill('#cmp-sensibilidad',
  h('p', {class: 'ex-sens-sum'}, h('b', null, cambios ? `El ganador cambia en ${cambios} de ${casos} casos.` : 'Ningún cambio de un solo peso cambia al ganador.'),
    ` Con los pesos actuales gana ${corto(g0)}. Cada celda dice quién gana si mueves solo ese peso, y por cuántos puntos.`),
  h('table', {class: 'ex-compare ex-senstab'}, h('thead', null, h('tr', null, h('th', {scope: 'col'}, 'Criterio'), FACT.map(([t]) => h('th', {scope: 'col'}, t)))),
    h('tbody', null, sensRows)),
  h('p', {class: 'ex-legend'}, h('i', {class: 'ex-sw is-flip'}), 'Gana otra opción que ', h('b', null, corto(g0)), h('i', {class: 'ex-sw'}), 'Sigue ganando ', corto(g0)));

// metrics per scenario
const TIPO = {medido: 'medido aquí', publicado: 'publicado', estimado: 'estimado'};
fill('#cmp-metricas', ...escs.map(e => {
  const rows = ops.map(o => [o, (o.metricas || {})[e.id]]).filter(([, m]) => m && m.valor != null);
  const max = Math.max(...rows.map(([, m]) => m.valor), 0) || 1;
  return h('figure', {class: 'ex-metric', 'data-c': 'esc-' + e.id, 'data-c-label': e.nombre},
    h('figcaption', null, h('b', null, e.nombre), e.descripcion && h('small', null, e.descripcion)),
    rows.length ? rows.sort((a, b) => (e.mayor_es_mejor === false ? 1 : -1) * (a[1].valor - b[1].valor)).map(([o, m]) =>
      h('div', {class: 'ex-pw-row'}, h('span', null, o.nombre),
        h('div', {class: 'ex-pw-track'}, h('div', {class: 'ex-pw-bar' + (m.tipo === 'estimado' ? ' is-est' : ''), style: `width:${(m.valor / max * 100).toFixed(1)}%`})),
        h('b', {title: [TIPO[m.tipo] || m.tipo, m.nota].filter(Boolean).join(' · ')}, `${F.N.format(m.valor)} ${e.unidad || ''}`)))
      : h('p', {class: 'ex-cap'}, 'Sin datos todavía: medir localmente.'),
    h('p', {class: 'ex-cap'}, rows.map(([o, m]) => `${o.nombre}: ${TIPO[m.tipo] || m.tipo}${m.nota ? ' (' + m.nota + ')' : ''}`).join(' · ')));
}));

// options: for and against
fill('#cmp-opciones', h('div', {class: 'ex-options'}, ops.map(o => h('article', {class: 'ex-option', 'data-c': 'opt-' + o.id, 'data-c-label': o.nombre},
  h('header', null, h('h3', null, link(o.nombre, o.url)), h('small', null, [o.version, o.licencia].filter(Boolean).join(' · '))),
  (o.pros || []).length && h('div', null, h('b', null, 'A favor'), h('ul', null, o.pros.map(x => h('li', null, x)))),
  (o.contras || []).length && h('div', null, h('b', null, 'En contra'), h('ul', null, o.contras.map(x => h('li', null, x))))))));

const rec = D.recomendacion || {};
if (rec.opcion && byId[rec.opcion]) fill('#cmp-recomendacion', h('p', {class: 'ex-a'}, h('b', null, byId[rec.opcion].nombre),
  rec.condicion ? `, ${rec.condicion}` : '', rec.revisar_si ? h('small', {style: 'display:block;color:var(--muted);margin-top:4px'}, 'Revisar si: ' + rec.revisar_si) : ''));

X.comunes(D, 'cmp');
})();
