/* Shared atlas runtime; works with local files and no network. */
(() => {
'use strict';
const drawer = document.querySelector('#drawer');
let opener;
if (drawer) {
  document.querySelectorAll('[data-detail]').forEach(button => {
    const detail = document.getElementById(button.dataset.detail);
    if (!detail || !detail.content) return;
    button.setAttribute('aria-controls', drawer.id);
    button.setAttribute('aria-expanded', 'false');
    button.addEventListener('click', () => {
      opener = button;
      button.setAttribute('aria-expanded', 'true');
      drawer.querySelector('#drawer-title').textContent = detail.dataset.title;
      drawer.querySelector('#drawer-body').replaceChildren(detail.content.cloneNode(true));
      drawer.showModal();
      drawer.scrollTop = 0;
    });
  });
  drawer.querySelector('#drawer-close').addEventListener('click', () => drawer.close());
  drawer.addEventListener('close', () => {
    if (opener) {
      opener.setAttribute('aria-expanded', 'false');
      opener.focus({preventScroll:true});
    }
  });
}

document.querySelectorAll('[data-walk]').forEach(walk => {
  const diagram = document.getElementById(walk.dataset.walk);
  if (!diagram) return;
  const steps = [...diagram.querySelectorAll('.pilot-node')];
  if (!steps.length) return;
  // Keep the existing assistant storage keys when extracting the pilot.
  const key = walk.dataset.walkKey || 'meridian-assistant-walk-' + diagram.id;
  let step = Math.max(0, steps.findIndex(node => node.classList.contains('active')));
  try {
    const stored = localStorage.getItem(key);
    const saved = Number(stored);
    if (stored !== null && Number.isInteger(saved) && saved >= 0 && saved < steps.length) step = saved;
  } catch {}
  const previous = walk.querySelector('[data-previous]');
  const next = walk.querySelector('[data-next]');
  const ticks = walk.querySelector('.walk-ticks');
  if (ticks) {
    ticks.replaceChildren();
    steps.forEach(() => ticks.append(document.createElement('i')));
  }
  steps.forEach((node, index) => {
    node.dataset.step = index + 1;
    const chip = document.createElement('span');
    chip.className = 'step-chip';
    chip.textContent = 'Paso ' + (index + 1);
    node.append(chip);
  });
  // Build mode: pieces after the current step stay ghosted, so one figure grows step by step.
  const build = walk.hasAttribute('data-build');
  function render() {
    steps.forEach((node, index) => {
      if (build) node.classList.toggle('unbuilt', index > step);
      node.classList.toggle('active', index === step);
      if (index === step) node.setAttribute('aria-current', 'step');
      else node.removeAttribute('aria-current');
    });
    if (ticks) [...ticks.children].forEach((tick, index) => tick.classList.toggle('current', index === step));
    walk.querySelector('[data-walk-title]').textContent = steps[step].querySelector('strong').textContent;
    walk.querySelector('[data-walk-text]').textContent = steps[step].dataset.note || '';
    const progress = walk.querySelector('[data-walk-progress]');
    if (progress) progress.textContent = 'Paso ' + (step + 1) + ' de ' + steps.length;
    previous.disabled = step === 0;
    next.disabled = step === steps.length - 1;
    try { localStorage.setItem(key, String(step)); } catch {}
    if (build) diagram.dispatchEvent(new Event('atlas-redraw'));
  }
  previous.addEventListener('click', () => { if (step > 0) { step--; render(); } });
  next.addEventListener('click', () => { if (step < steps.length - 1) { step++; render(); } });
  render();
});

function shape(svg, tag, attrs, text) {
  const el = document.createElementNS('http://www.w3.org/2000/svg', tag);
  Object.entries(attrs).forEach(([name, value]) => el.setAttribute(name, value));
  if (text !== undefined) el.textContent = text;
  svg.append(el);
  return el;
}
function arrows(svg, id) {
  const defs = shape(svg, 'defs', {});
  [['line', '#a1a1aa'], ['ink', '#18181b']].forEach(([name, fill]) => {
    const marker = shape(defs, 'marker', {id:id+'-'+name, viewBox:'0 0 8 8', refX:7, refY:4, markerWidth:7, markerHeight:7, orient:'auto'});
    shape(marker, 'polygon', {points:'0,0 8,4 0,8', fill});
  });
}
function label(svg, x, y, text) {
  const group = shape(svg, 'g', {});
  const el = shape(group, 'text', {x, y, 'text-anchor':'middle'}, text);
  const width = el.getComputedTextLength() + 12;
  const paper = shape(group, 'rect', {x:x-width/2, y:y-15, width, height:21, class:'label-paper', rx:2});
  group.insertBefore(paper, el);
}
function wireMission(diagram) {
  const svg = diagram.querySelector('.pilot-wires');
  if (getComputedStyle(svg).display === 'none') return;
  svg.replaceChildren();
  const bounds = diagram.getBoundingClientRect();
  const laneEnd = Math.max(...[...diagram.querySelectorAll('.pilot-lane span')].map(lane => lane.getBoundingClientRect().right))-bounds.left+18;
  svg.style.left = laneEnd+'px';
  svg.style.width = (bounds.width-laneEnd)+'px';
  svg.setAttribute('viewBox', '0 0 '+(bounds.width-laneEnd)+' '+bounds.height);
  arrows(svg, 'mission-arrow');
  const boxes = [...diagram.querySelectorAll('.pilot-node')].map(node => {
    const r = node.getBoundingClientRect();
    return {l:r.left-bounds.left-laneEnd, r:r.right-bounds.left-laneEnd, t:r.top-bounds.top, b:r.bottom-bounds.top, x:(r.left+r.right)/2-bounds.left-laneEnd, y:(r.top+r.bottom)/2-bounds.top};
  });
  const path = (d, ink=false, repair=false) => shape(svg, 'path', {d, class:repair?'repair':ink?'critical':'', 'marker-end':'url(#mission-arrow-'+(ink?'ink':'line')+')'});
  [[0,1],[3,4],[5,6],[7,8]].forEach(([i,j]) => {
    const a=boxes[i], b=boxes[j];
    path('M'+a.x+' '+a.b+' V'+(b.t-3));
  });
  let a=boxes[1], b=boxes[2];
  path('M'+a.r+' '+a.y+' H'+b.x+' V'+(b.t-3));
  [[2,3,'somete',true],[4,5,'integra',false],[6,7,'acepta',true]].forEach(([i,j,text,ink]) => {
    const a=boxes[i], b=boxes[j], gutter=(a.r+b.l)/2;
    path('M'+a.r+' '+a.y+' H'+gutter+' V'+b.y+' H'+(b.l-3), ink);
    label(svg, gutter, (a.y+b.y)/2, text);
  });
  a=boxes[3]; b=boxes[4]; label(svg, a.x, (a.b+b.t)/2, 'lanza');
  a=boxes[5]; b=boxes[6]; label(svg, a.x, (a.b+b.t)/2, 'verifica');
  a=boxes[6]; b=boxes[4];
  const bottom=bounds.height-12;
  path('M'+a.x+' '+a.b+' V'+bottom+' H'+b.x+' V'+(b.b+3), false, true);
  label(svg, (a.x+b.x)/2, bottom-6, 'una reparación');
}
function wireSequence(diagram) {
  const svg = diagram.querySelector('.pilot-wires');
  svg.replaceChildren();
  const bounds = diagram.getBoundingClientRect();
  const actors = [...diagram.querySelectorAll('.pilot-node')].map(node => node.getBoundingClientRect());
  const x = actors.map(r => (r.left+r.right)/2-bounds.left);
  const top = Math.max(...actors.map(r => r.bottom-bounds.top))+38;
  const bottom=top+640, width=Math.max(720,bounds.width);
  diagram.style.height=(bottom+24)+'px';
  svg.setAttribute('viewBox', '0 0 '+width+' '+(bottom+24));
  arrows(svg, 'session-arrow');
  x.forEach((value, index) => {
    if (index===0) {
      shape(svg, 'line', {x1:value, y1:actors[index].bottom-bounds.top, x2:value, y2:top+222});
      shape(svg, 'line', {x1:value, y1:top+330, x2:value, y2:bottom});
    } else shape(svg, 'line', {x1:value, y1:actors[index].bottom-bounds.top, x2:value, y2:bottom});
  });
  [[0,0,212],[0,330,640],[1,0,640],[2,0,640],[3,275,310],[3,475,565]].forEach(([actor,start,end]) => {
    shape(svg, 'rect', {x:x[actor]-4, y:top+start, width:8, height:end-start, class:'activation'});
  });
  const message = (from,to,offset,text,dashed=false) => {
    const direction=to>from?1:-1;
    shape(svg, 'path', {d:'M'+(x[from]+4*direction)+' '+(top+offset)+' H'+(x[to]-7*direction), 'stroke-dasharray':dashed?'5 4':'none', 'marker-end':'url(#session-arrow-line)'});
    label(svg, (x[from]+x[to])/2, top+offset-10, text);
  };
  message(0,1,0,'hello · token');
  message(1,0,50,'welcome · seq');
  message(0,1,100,'subscribe · session, since');
  message(1,0,150,'event · core.replay.end',true);
  message(1,0,200,'event · seq, kind, data');
  shape(svg, 'rect', {x:x[0]-75, y:top+226, width:150, height:80, rx:4, class:'offline'});
  label(svg, x[0], top+261, 'El cliente se cae');
  label(svg, (x[2]+x[3])/2, top+256, 'El host sigue trabajando');
  message(2,1,244,'message_end · RPC Pi');
  message(1,3,294,'append(session.message)');
  message(0,1,344,'Reconecta: hello · token');
  message(0,1,394,'subscribe · since guardado');
  message(1,3,444,'replay(since)');
  message(3,1,494,'registros · seq > since',true);
  message(1,0,544,'event · core.replay.end',true);
  message(1,0,594,'event · continúa en vivo');
}


function graphFrame(diagram) {
  const svg = diagram.querySelector('.pilot-wires');
  if (getComputedStyle(svg).display === 'none') return;
  svg.replaceChildren();
  const bounds = diagram.getBoundingClientRect(), id = diagram.id+'-arrow';
  svg.setAttribute('viewBox', '0 0 '+bounds.width+' '+bounds.height);
  arrows(svg, id);
  const boxes = Object.fromEntries([...diagram.querySelectorAll('.pilot-node')].map(node => {
    const r = node.getBoundingClientRect();
    return [node.dataset.detail, {l:r.left-bounds.left, r:r.right-bounds.left, t:r.top-bounds.top, b:r.bottom-bounds.top, x:(r.left+r.right)/2-bounds.left, y:(r.top+r.bottom)/2-bounds.top}];
  }));
  const path = (d, ink=false, arrow=true) => shape(svg, 'path', {d, class:ink?'critical':'', ...(arrow?{'marker-end':'url(#'+id+'-'+(ink?'ink':'line')+')'}:{})});
  const tag = (x,y,text) => label(svg,x,y,text);
  const across = (a,b,text,ink=false) => {
    const right=b.x>a.x, x1=right?a.r:a.l, x2=right?b.l-3:b.r+3, mid=(x1+x2)/2;
    path('M'+x1+' '+a.y+' H'+mid+' V'+b.y+' H'+x2,ink);
    tag(mid,(a.y+b.y)/2-10,text);
  };
  const down = (a,b,text,ink=false) => {
    path('M'+a.x+' '+a.b+' V'+(b.t-3),ink);
    tag(a.x,(a.b+b.t)/2,text);
  };
  return {svg,boxes,path,tag,across,down};
}
function wireArchitecture(diagram) {
  const g=graphFrame(diagram); if(!g) return;
  const {boxes:b,path,tag,across}=g;
  across(b['arch-operator'],b['arch-core'],'pide');
  across(b['arch-core'],b['arch-host'],'inicia');
  const host=b['arch-host'], workers=['arch-claude','arch-codex','arch-pi'].map(id=>b[id]);
  const bus=(host.r+workers[0].l)/2;
  path('M'+host.r+' '+host.y+' H'+bus,false,false);
  path('M'+bus+' '+Math.min(...workers.map(n=>n.y))+' V'+Math.max(...workers.map(n=>n.y)),false,false);
  workers.forEach(n=>path('M'+bus+' '+n.y+' H'+(n.l-3)));
  tag(bus,host.y-18,'lanza');
}
function wireParallel(diagram) {
  const g=graphFrame(diagram); if(!g) return;
  const {boxes:b,path,tag,across}=g;
  const orch=b['parallel-orchestrator'], explorers=b['parallel-explorers'], summary=b['parallel-summary'];
  across(orch,explorers,'pregunta'); across(explorers,summary,'resume');
  const top=Math.min(orch.t,explorers.t,summary.t)-28;
  path('M'+summary.x+' '+summary.t+' V'+top+' H'+orch.x+' V'+(orch.t-3));
  tag((orch.x+summary.x)/2,top-8,'devuelve hallazgos');
  const writers=[b['parallel-writer'],b['parallel-writer-other']], integration=b['parallel-integration'];
  const launch=(orch.r+writers[0].l)/2, start=orch.b+28;
  path('M'+orch.x+' '+orch.b+' V'+start+' H'+launch+' V'+writers[1].y,false,false);
  tag((orch.x+launch)/2,start-8,'lanza');
  writers.forEach(n=>path('M'+launch+' '+n.y+' H'+(n.l-3)));
  const collect=(writers[0].r+integration.l)/2;
  writers.forEach(n=>path('M'+n.r+' '+n.y+' H'+collect,false,false));
  path('M'+collect+' '+writers[0].y+' V'+writers[1].y,false,false);
  path('M'+collect+' '+integration.y+' H'+(integration.l-3));
  tag(collect,integration.y-18,'integra');
  across(integration,b['parallel-verification'],'verifica');
}
function wireStates(diagram) {
  const g=graphFrame(diagram); if(!g) return;
  const {boxes:b,path,tag,across,down}=g;
  const plan=b['state-plan'], running=b['state-running'], review=b['state-review'], acceptance=b['state-acceptance'];
  const stop=b['state-stop'], repair=b['state-repair'], rescue=b['state-rescue'], done=b['state-done'];
  across(plan,running,'aprueba',true); across(running,review,'integra'); across(review,acceptance,'revisa');
  down(acceptance,done,'acepta',true); down(review,repair,'corrige');
  const recheck=(repair.r+acceptance.l)/2;
  path('M'+repair.r+' '+repair.y+' H'+recheck+' V'+review.y+' H'+(review.r+3));
  tag(recheck,(repair.y+review.y)/2,'reverifica');
  const failed=(repair.b+rescue.t)/2;
  path('M'+repair.x+' '+repair.b+' V'+failed+' H'+rescue.x+' V'+(rescue.t-3));
  tag((repair.x+rescue.x)/2,failed-8,'persiste');
  path('M'+rescue.x+' '+rescue.t+' V'+(running.b+3),true);
  tag(rescue.x,(rescue.t+running.b)/2,'autoriza follow-up');
  across(rescue,b['state-failed'],'descarta',true); across(rescue,done,'acepta',true);
  const gate=(stop.r+running.l)/2;
  path('M'+running.l+' '+running.y+' H'+gate+' V'+stop.y+' H'+(stop.r+3));
  tag(gate,running.y+36,'solicita');
  const approved=stop.t-26;
  path('M'+stop.x+' '+stop.t+' V'+approved+' H'+running.x+' V'+(running.b+3),true);
  tag((stop.x+running.x)/2,approved-10,'autoriza');
  const rejected=(acceptance.b+repair.t)/2;
  path('M'+acceptance.x+' '+acceptance.b+' V'+rejected+' H'+repair.x+' V'+(repair.t-3),true);
  tag((acceptance.x+repair.x)/2,rejected-8,'rechaza');
}



function prepare(root) {
  const svg = root.querySelector('.pilot-wires');
  svg.replaceChildren();
  svg.setAttribute('viewBox', '0 0 ' + root.clientWidth + ' ' + root.clientHeight);
  const defs = shape(svg, 'defs', {});
  const marker = shape(defs, 'marker', {id:root.id+'-arrow',viewBox:'0 0 8 8',refX:7,refY:4,markerWidth:7,markerHeight:7,orient:'auto'});
  shape(marker, 'polygon', {points:'0,0 8,4 0,8',fill:'#a1a1aa'});
  return svg;
}
function bounds(root, id) {
  const node = document.getElementById(id);
  if (!node || !root.contains(node)) return;
  const a = node.getBoundingClientRect(), b = root.getBoundingClientRect();
  return {l:a.left-b.left,r:a.right-b.left,t:a.top-b.top,b:a.bottom-b.top,x:a.left-b.left+a.width/2,y:a.top-b.top+a.height/2};
}
function path(svg, root, d, dashed=false) {
  shape(svg, 'path', {d,'marker-end':'url(#'+root.id+'-arrow)',...(dashed?{class:'return'}:{})});
}
function graph(root) {
  const svg = prepare(root);
  const edges = JSON.parse(root.dataset.edges || '[]');
  edges.forEach(([from,to,text,kind='auto']) => {
    const a = bounds(root,from), b = bounds(root,to);
    if (!a || !b) return;
    let d, x, y;
    if (kind === 'auto') kind = Math.abs(b.x-a.x) < 2 ? (b.y>a.y?'down':'up') : (b.x>a.x?'right':'left');
    if (kind === 'left') { const m=(a.l+b.r)/2; d='M'+a.l+' '+a.y+' H'+m+' V'+b.y+' H'+(b.r+3); x=m; y=(a.y+b.y)/2-10; }
    else if (kind === 'down' || kind === 'branch') { const m=(a.b+b.t)/2; d='M'+a.x+' '+a.b+' V'+m+' H'+b.x+' V'+(b.t-3); x=(a.x+b.x)/2+18; y=m-8; }
    else if (kind === 'up') { const m=(a.t+b.b)/2; d='M'+a.x+' '+a.t+' V'+m+' H'+b.x+' V'+(b.b+3); x=a.x+40; y=m+5; }
    else { const m=(a.r+b.l)/2; d='M'+a.r+' '+a.y+' H'+m+' V'+b.y+' H'+(b.l-3); x=m; y=(a.y+b.y)/2-12; }
    const before = svg.childElementCount;
    path(svg,root,d,kind==='up');
    if (text) label(svg,x,y,text);
    const ghost = [from,to].some(id => document.getElementById(id).classList.contains('unbuilt'));
    if (ghost) [...svg.children].slice(before).forEach(el => el.classList.add('unbuilt'));
  });
  JSON.parse(root.dataset.buses || '[]').forEach(([from,targets,text]) => {
    const a = bounds(root,from), boxes = targets.map(id=>bounds(root,id));
    if (!a || !boxes.length || boxes.some(b=>!b)) return;
    const bus = (a.r + Math.min(...boxes.map(b=>b.l)))/2;
    shape(svg,'path',{d:'M'+a.r+' '+a.y+' H'+bus+' M'+bus+' '+Math.min(a.y,...boxes.map(b=>b.y))+' V'+Math.max(a.y,...boxes.map(b=>b.y))});
    boxes.forEach(b=>path(svg,root,'M'+bus+' '+b.y+' H'+(b.l-3)));
    if (text) label(svg,bus,a.y-18,text);
  });
}
function wireMessages(root) {
  const svg = prepare(root);
  const actors = [...root.querySelectorAll('.pilot-actors .pilot-node')].map(node=>bounds(root,node.id));
  const messages = JSON.parse(root.dataset.messages || '[]');
  const start = Math.max(...actors.map(a=>a.b)) + 42;
  const bottom = start + messages.length*64 + 16;
  root.style.minHeight = bottom+'px';
  svg.setAttribute('viewBox','0 0 '+root.clientWidth+' '+root.clientHeight);
  actors.forEach(a=>shape(svg,'line',{x1:a.x,y1:a.b,x2:a.x,y2:bottom-8}));
  messages.forEach(([from,to,text,dashed=false],index)=>{
    const a=bounds(root,from), b=bounds(root,to), y=start+index*64;
    if (!a || !b) return;
    if (from === to) path(svg,root,'M'+a.x+' '+y+' H'+(a.x+36)+' V'+(y+28)+' H'+(a.x+3),dashed);
    else path(svg,root,'M'+a.x+' '+y+' H'+(b.x+(b.x>a.x?-3:3)),dashed);
    label(svg,from===to?a.x+90:(a.x+b.x)/2,y-12,text);
  });
}

function memoryWires() {
  const root=document.getElementById('memory-map');
  if (matchMedia('(max-width:800px)').matches) return;
  const svg=prepare(root);
  [['memory-records','memory-derive'],['memory-derive','memory-index']].forEach(([from,to])=>{
    const a=bounds(root,from),b=bounds(root,to);
    path(svg,root,'M'+a.r+' '+a.y+' H'+(b.l-3));
  });
  const index=bounds(root,'memory-index');
  const readers=['memory-planner','memory-orchestrator','memory-writers'].map(id=>bounds(root,id));
  const bus=(index.r+readers[0].l)/2;
  shape(svg,'path',{d:'M'+index.r+' '+index.y+' H'+bus+' M'+bus+' '+readers[0].y+' V'+readers[2].y});
  readers.forEach(b=>path(svg,root,'M'+bus+' '+b.y+' H'+(b.l-3)));
}
function sequenceWires() {
  const root=document.getElementById('channels-sequence');
  if (matchMedia('(max-width:800px)').matches) return;
  const svg=prepare(root);
  const actors=[...root.querySelectorAll('.pilot-node')].map(n=>bounds(root,n.id));
  const start=Math.max(...actors.map(a=>a.b))+38;
  const bottom=start+600;
  root.style.minHeight=bottom+'px';
  svg.setAttribute('viewBox','0 0 '+root.clientWidth+' '+root.clientHeight);
  actors.forEach(a=>shape(svg,'line',{x1:a.x,y1:a.b+8,x2:a.x,y2:bottom-8}));
  [[1,0,95],[2,60,90],[3,180,150],[4,315,105],[5,390,185]].forEach(([i,offset,height])=>shape(svg,'rect',{x:actors[i].x-4,y:start+offset-14,width:8,height,class:'activation'}));
  function message(from,to,offset,text,dashed=false) {
    const a=actors[from],b=actors[to],y=start+offset;
    path(svg,root,'M'+a.x+' '+y+' H'+(b.x+(b.x>a.x?-3:3)),dashed);
    label(svg,(a.x+b.x)/2,y-12,text);
  }
  message(0,1,0,'mensaje');
  message(1,2,65,'persiste');
  message(2,1,115,'acuse',true);
  message(2,3,185,'entrega');
  const core=actors[3], y=start+245;
  path(svg,root,'M'+core.x+' '+y+' H'+(core.x+38)+' V'+(y+30)+' H'+(core.x+3));
  label(svg,core.x+98,y-12,'valida identidad y audiencia');
  message(3,4,320,'contexto');
  message(4,5,395,'resultado');
  message(5,6,455,'lee su audiencia');
  message(6,5,505,'cursor + acuse',true);
  message(5,7,545,'lee audiencia de grupo');
  message(7,5,590,'cursor + acuse',true);
}

const renderers = {mission:wireMission, session:wireSequence, architecture:wireArchitecture, parallel:wireParallel, states:wireStates};
document.querySelectorAll('[data-wiring], [data-edges], [data-buses], [data-messages]').forEach(root => {
  let drawing;
  const draw = () => {
    const svg = root.querySelector('.pilot-wires');
    if (!svg || getComputedStyle(svg).display === 'none') return;
    if (root.dataset.wiring === 'memory') memoryWires();
    else if (root.dataset.wiring === 'channels') sequenceWires();
    else if (root.dataset.wiring) renderers[root.dataset.wiring]?.(root);
    else if (root.dataset.messages) wireMessages(root);
    else graph(root);
  };
  const schedule = () => { cancelAnimationFrame(drawing); drawing=requestAnimationFrame(draw); };
  new ResizeObserver(schedule).observe(root);
  root.addEventListener('atlas-redraw', schedule);
  document.fonts.ready.then(schedule);
  window.addEventListener('resize',schedule);
});

})();
