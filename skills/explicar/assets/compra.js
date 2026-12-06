/* Purchase and assembly page: renders compra.json (embedded as #compra-datos by scripts/compra.py) into the
   placeholders of plantilla-compra.html. Must load before complementos.js so the index, depth levels,
   comments and details see the finished DOM. No network: photos and views are local files. */
(() => {
'use strict';
const src = document.getElementById('compra-datos');
if (!src) return;
const D = JSON.parse(src.textContent || '{}');
const C = D.calculo || {};
const $ = s => document.querySelector(s);
const MON = Object.assign({codigo: 'MXN', locale: 'es-MX'}, D.moneda || {});
const MXN = new Intl.NumberFormat(MON.locale, {style: 'currency', currency: MON.codigo, maximumFractionDigits: 0});
const MXN2 = new Intl.NumberFormat(MON.locale, {style: 'currency', currency: MON.codigo, minimumFractionDigits: 2});
const N = new Intl.NumberFormat(MON.locale, {maximumFractionDigits: 1});
const W0 = new Intl.NumberFormat(MON.locale, {maximumFractionDigits: 0});
// optional modules: a section whose data is absent is removed before complementos.js builds the index
const MOD = C.modulos || {};
const SECCION = {proveedores: 'proveedores', compatibilidad: 'compat', consumo: 'consumo', espacio: 'espacio', armado: 'armado',
  procedimiento: 'pasos', riesgos: 'riesgos', mensajes: 'mensajes'};
for (const [m, id] of Object.entries(SECCION)) if (C.modulos && !MOD[m]) document.getElementById(id)?.remove();
const ESTADO = {'por-confirmar': 'Por confirmar', 'listo-para-pagar': 'Listo para pagar', pagado: 'Pagado', recibido: 'Recibido',
  probado: 'Probado', devuelto: 'Devuelto', ok: 'Compatible', confirmar: 'Por confirmar', riesgo: 'Riesgo', no: 'No compatible'};

function h(tag, attrs, ...kids) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v == null || v === false) continue;
    if (k === 'class') el.className = v; else if (k === 'text') el.textContent = v; else el.setAttribute(k, v);
  }
  for (const k of kids.flat()) if (k != null && k !== false) el.append(k instanceof Node ? k : String(k));
  return el;
}
const state = s => h('span', {class: 'ex-state', 'data-s': s}, ESTADO[s] || s);
const link = (text, url) => url ? h('a', {href: url, target: '_blank', rel: 'noopener noreferrer'}, text) : text;
const fill = (sel, ...nodes) => { const el = $(sel); if (el) el.replaceChildren(...nodes); return el; };

// data-v="lotes.nucleo.total|mxn": any element can show a computed value
const FORMAT = {mxn: v => MXN.format(v), mxn2: v => MXN2.format(v), w: v => W0.format(v) + ' W', kwh: v => N.format(v) + ' kWh',
  m2: v => N.format(v) + ' m²', mm: v => N.format(v) + ' mm', kg: v => N.format(v) + ' kg', n: v => N.format(v)};
document.querySelectorAll('[data-v]').forEach(el => {
  const [path, fmt] = el.dataset.v.split('|');
  const v = path.split('.').reduce((o, k) => o == null ? o : o[k], C);
  if (v != null) el.textContent = FORMAT[fmt] ? FORMAT[fmt](v) : v;
});

// detail templates, one per item
const tpls = document.createDocumentFragment();
for (const it of D.items || []) {
  const t = h('template', {id: 'it-' + it.id, 'data-title': it.nombre, 'data-more': 'compras'});
  const ul = h('ul', null,
    it.modelo && h('li', null, h('b', null, 'Modelo'), it.modelo),
    it.por_que && h('li', null, h('b', null, 'Por qué'), it.por_que),
    it.dim && h('li', null, h('b', null, 'Medidas'), [it.dim.l, it.dim.a, it.dim.h].filter(Boolean).join(' × ') + ' mm'
      + (it.dim.peso_kg ? ` · ${it.dim.peso_kg} kg` : '')),
    it.potencia && h('li', null, h('b', null, 'Consumo'), `${it.potencia.reposo ?? '?'} W en reposo, ${it.potencia.carga ?? '?'} W en carga`),
    it.pago && h('li', null, h('b', null, 'Pago'), it.pago));
  t.content.append(h('p', {class: 'ex-role'}, it.rol || it.nombre), ul);
  if (it.cargo_pendiente || it.bloqueo) t.content.append(h('p', {class: 'ex-limit'}, h('b', null, 'Falta. '), it.bloqueo || it.cargo_pendiente));
  tpls.append(t);
}
document.body.append(tpls);

// bill of materials, grouped by lot
const bom = $('#compra-bom');
if (bom) {
  const out = [];
  for (const lot of D.lotes || []) {
    const items = (D.items || []).filter(i => i.lote === lot.id);
    if (!items.length) continue;
    const L = (C.lotes || {})[lot.id] || {};
    out.push(h('div', {class: 'ex-bom-lot'}, h('h3', null, lot.nombre, h('small', null, lot.nota || '')),
      h('span', null, MXN.format(L.total || 0))));
    out.push(h('ol', {class: 'ex-bom'}, items.map(it => {
      const ph = it.foto && it.foto.archivo;
      return h('li', {class: 'ex-item', id: 'item-' + it.id, 'data-c': 'item-' + it.id, 'data-c-label': it.nombre},
        h('div', {class: 'ex-item-ph'}, ph ? h('img', {src: ph, alt: 'Foto de ' + it.nombre, loading: 'lazy'}) : h('span', null, 'Sin foto')),
        h('div', null,
          h('h4', null, h('button', {type: 'button', class: 'ex-btn quiet', 'data-info': 'it-' + it.id, style: 'padding:0;font:inherit;font-weight:650'},
            `${it.cantidad > 1 ? it.cantidad + ' × ' : ''}${it.nombre}`)),
          h('p', {class: 'ex-model'}, it.modelo || ''),
          h('ul', {class: 'ex-facts'}, h('li', null, state(it.estado)),
            it.devolucion_dias && h('li', null, `Devolución ${it.devolucion_dias} días`),
            it.potencia && it.potencia.carga && h('li', null, `${it.potencia.carga} W en carga`)),
          (it.bloqueo || it.cargo_pendiente) && h('span', {class: 'ex-pend'}, 'Falta: ' + (it.bloqueo || it.cargo_pendiente))),
        h('div', {class: 'ex-item-price'}, h('b', null, MXN2.format(it.total || 0)),
          h('small', null, it.cantidad > 1 ? `${it.cantidad} × ${MXN2.format(it.precio)}` : (it.envio || it.importacion) ? 'con envío' : 'precio visto',
            it.visto ? ` · ${it.visto}` : ''),
          link(it.proveedor || 'Ver', it.url)));
    })));
  }
  bom.replaceChildren(...out);
}
fill('#compra-totales', ...(D.lotes || []).filter(l => (C.lotes || {})[l.id]).map(l => {
  const L = C.lotes[l.id];
  return h('div', {class: 'ex-total'}, h('small', null, l.nombre), h('b', null, MXN.format(L.total)),
    h('span', null, `${L.items} ${L.items === 1 ? 'partida' : 'partidas'} · ${L.pendientes} por confirmar`));
}));

// scale views with tabs
const vw = $('#compra-vistas');
if (vw && D.vistas) {
  const names = {['3d']: 'Vista 3D', lateral: 'Lateral', planta: 'Planta'};
  const caps = D.vistas_texto || {};
  const order = ['3d', 'lateral', 'planta'].filter(k => D.vistas[k]);
  const figs = order.map((k, i) => {
    const f = h('figure', {class: 'ex-view', id: 'vista-' + k, 'data-c': 'vista-' + k, 'data-c-label': names[k]},
      h('img', {src: D.vistas[k].svg, alt: caps[k] || names[k], loading: 'lazy'}), h('figcaption', null, caps[k] || ''));
    if (i) f.hidden = true;
    return f;
  });
  const tabs = h('div', {class: 'ex-view-tabs', role: 'tablist', 'aria-label': 'Vistas a escala'}, order.map((k, i) => {
    const b = h('button', {type: 'button', role: 'tab', 'aria-selected': i ? 'false' : 'true', 'aria-controls': 'vista-' + k}, names[k]);
    b.addEventListener('click', () => { tabs.querySelectorAll('button').forEach(x => x.setAttribute('aria-selected', x === b)); figs.forEach(f => f.hidden = f.id !== 'vista-' + k); });
    return b;
  }));
  vw.replaceChildren(tabs, h('div', {class: 'ex-views'}, figs));
}

// supplier due diligence
const VER = {aprobado: ['ok', 'Aprobado'], confiable: ['ok', 'Confiable'], 'aprobado-con-condiciones': ['confirmar', 'Con condiciones'],
  'riesgo-medio': ['confirmar', 'Riesgo medio'], riesgo: ['riesgo', 'Riesgo'], 'riesgo-alto': ['riesgo', 'Riesgo alto'],
  evitar: ['no', 'Evitar'], fraude: ['no', 'Fraude probable']};
const FILT = ['F1', 'F2', 'F3', 'F4', 'F5', 'F6', 'F7'];
const filtros = f => {
  if (!f) return null;
  const no = FILT.filter(k => f[k] === 'no'), pend = FILT.filter(k => f[k] === 'por confirmar');
  return h('small', null, no.length ? `No pasa ${no.join(', ')}` : pend.length ? `Por confirmar ${pend.join(', ')}` : 'Pasa F1–F7');
};
fill('#compra-proveedores', h('table', {class: 'ex-compare'},
  h('thead', null, h('tr', null, ['Proveedor', 'Veredicto', 'Por qué', 'Cómo comprar'].map(t => h('th', {scope: 'col'}, t)))),
  h('tbody', null, (D.proveedores || []).map(p => h('tr', {'data-c-label': 'Proveedor ' + p.nombre},
    h('th', {scope: 'row'}, link(p.nombre, p.sitio), p.para && h('small', null, p.para)),
    h('td', null, h('span', {class: 'ex-state', 'data-s': (VER[p.veredicto] || [])[0] || p.veredicto}, (VER[p.veredicto] || [])[1] || p.veredicto),
      filtros(p.filtros), p.alertas && h('small', null, 'Alertas ' + p.alertas)),
    h('td', null, p.evidencia, p.fuente && h('small', null, link(p.fuente_nombre || 'Fuente', p.fuente))),
    h('td', null, p.condiciones || '—', p.excepcion && h('small', null, 'Excepción: ' + p.excepcion)))))));

// compatibility table
fill('#compra-compat', h('table', {class: 'ex-compare'},
  h('thead', null, h('tr', null, ['Qué con qué', 'Requisito', 'Medida', 'Resultado'].map(t => h('th', {scope: 'col'}, t)))),
  h('tbody', null, (D.compatibilidad || []).map(k => {
    const m = k.medida;
    return h('tr', {'data-c-label': `${k.a} con ${k.b}`},
      h('th', {scope: 'row'}, `${k.a} + ${k.b}`),
      h('td', null, k.requisito, k.detalle && h('small', null, k.detalle)),
      h('td', {class: 'ex-num'}, m ? `${N.format(m.valor)} ${m.tipo === 'min' ? '≥' : '≤'} ${N.format(m.limite)} ${m.unidad || ''}` : (k.valor || '—')),
      h('td', null, state(k.resultado), k.fuente && h('small', null, link(k.fuente.nombre, k.fuente.url))));
  }))));

// power bars against capacities
const pw = $('#compra-consumo');
if (pw && C.escenarios) {
  const caps = C.capacidades || {};
  const capList = [['Fuente', caps.psu], ['No-break', caps.ups], ['Circuito al 80 %', caps.circuito_continuo]].filter(c => c[1]);
  const max = Math.max(...capList.map(c => c[1]), ...C.escenarios.map(s => s.pared)) * 1.05;
  const rows = C.escenarios.map(s => h('div', {class: 'ex-pw-row', 'data-c': 'pw-' + s.id, 'data-c-label': s.nombre},
    h('span', null, s.nombre),
    h('div', {class: 'ex-pw-track'}, h('div', {class: 'ex-pw-bar', style: `width:${(s.pared / max * 100).toFixed(1)}%`}),
      capList.map(([n, v]) => h('div', {class: 'ex-pw-cap', style: `left:${(v / max * 100).toFixed(1)}%`, title: `${n}: ${v} W`}))),
    h('b', null, W0.format(s.pared) + ' W')));
  const legend = h('p', {class: 'ex-cap'}, 'Barras: watts en la pared. Líneas punteadas: ',
    capList.map(([n, v], i) => `${i ? ', ' : ''}${n.toLowerCase()} ${N.format(v)} W`).join(''), '.');
  pw.replaceChildren(h('div', {class: 'ex-power'}, rows), legend);
}
fill('#compra-perfiles', h('table', {class: 'ex-compare'},
  h('thead', null, h('tr', null, ['Uso', 'kWh al día', 'kWh al mes con aire', 'Costo al mes'].map(t => h('th', {scope: 'col'}, t)))),
  h('tbody', null, (C.perfiles || []).map(p => h('tr', null, h('th', {scope: 'row'}, p.nombre),
    h('td', {class: 'ex-num'}, N.format(p.kwh_dia)), h('td', {class: 'ex-num'}, N.format(p.kwh_total)),
    h('td', {class: 'ex-num'}, p.costo_mes != null ? MXN.format(p.costo_mes) : 'Captura tu tarifa')))))
);

// dimensions table
fill('#compra-medidas', h('table', {class: 'ex-compare'},
  h('thead', null, h('tr', null, ['Pieza', 'Largo', 'Ancho', 'Alto', 'Peso'].map(t => h('th', {scope: 'col'}, t)))),
  h('tbody', null, (D.items || []).filter(i => i.dim).map(i => h('tr', null, h('th', {scope: 'row'}, i.nombre,
      i.dim.fuente && h('small', null, i.dim.fuente)),
    ...['l', 'a', 'h'].map(k => h('td', {class: 'ex-num'}, i.dim[k] ? N.format(i.dim[k]) + ' mm' : '—')),
    h('td', {class: 'ex-num'}, i.dim.peso_kg ? N.format(i.dim.peso_kg) + ' kg' : '—'))))));

// procedure, risks, messages, sources
fill('#compra-pasos', h('ol', {class: 'ex-next'}, (D.procedimiento || []).map(p =>
  h('li', {'data-c-label': p.accion.slice(0, 60)}, h('b', null, `${p.fase}. `), p.accion,
    p.criterio && h('small', {style: 'display:block;color:var(--muted);font-size:14px;margin-top:2px'}, 'Listo cuando: ' + p.criterio)))));
fill('#compra-riesgos', h('table', {class: 'ex-compare'},
  h('thead', null, h('tr', null, ['Riesgo', 'Probabilidad', 'Impacto', 'Qué hacemos'].map(t => h('th', {scope: 'col'}, t)))),
  h('tbody', null, (D.riesgos || []).map(r => h('tr', null, h('th', {scope: 'row'}, r.riesgo), h('td', null, r.prob),
    h('td', null, r.impacto), h('td', null, r.mitigacion))))));
fill('#compra-mensajes', ...(D.mensajes || []).map((m, i) => {
  const copy = h('button', {type: 'button', class: 'ex-btn'}, 'Copiar');
  copy.addEventListener('click', async () => {
    try { await navigator.clipboard.writeText(m.texto); copy.textContent = 'Copiado'; } catch { copy.textContent = 'Selecciona y copia'; }
    setTimeout(() => { copy.textContent = 'Copiar'; }, 1800);
  });
  return h('article', {class: 'ex-msg', 'data-c': 'msg-' + i, 'data-c-label': 'Mensaje a ' + m.proveedor},
    h('header', null, h('span', null, h('b', null, link(m.proveedor, m.url)), h('small', null, m.canal || '')), copy),
    h('pre', null, m.texto));
}));
fill('#compra-fuentes', h('ul', null, (D.fuentes || []).map(f => h('li', null, link(f.nombre, f.url), f.uso ? ` · ${f.uso}` : ''))));
})();
