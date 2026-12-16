// Conta ativa: a dona usa "rumavi:", a demo usa "rumavi-demo:" (separado e zerado a cada entrada).
(function () {
  const m = (document.cookie.match(/(?:^|;\s*)rumavi_modo=(\w+)/) || [])[1];
  window.__rumaviModo = m || '';
  window.__rns = m === 'demo' ? 'rumavi-demo:' : 'rumavi:';
})();
// Sincronização da conta da dona: o navegador continua sendo o lugar de trabalho,
// e cada mudança vai para a nuvem (Cloudflare). Ao abrir, puxa o que for mais novo.
(function () {
  if (window.__rumaviModo !== 'dono' || !window.fetch) return;
  const NS = 'rumavi:', META = 'rumavi-meta:t';
  const ls = window.localStorage;
  const origSet = Storage.prototype.setItem, origDel = Storage.prototype.removeItem;
  let meta = {};
  try { meta = JSON.parse(ls.getItem(META) || '{}'); } catch (e) {}
  const saveMeta = () => origSet.call(ls, META, JSON.stringify(meta));
  const pending = {};
  let timer = null;
  const entry = (k) => ({ v: ls.getItem(k), t: meta[k] || 1 });
  function push(keep) {
    clearTimeout(timer); timer = null;
    const ks = Object.keys(pending);
    if (!ks.length) return;
    const body = {};
    ks.forEach((k) => { body[k] = entry(k); delete pending[k]; });
    fetch('/api/dados', { method: 'PUT', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body), keepalive: !!keep, credentials: 'same-origin' })
      .then((r) => { if (!r.ok) throw 0; })
      .catch(() => { ks.forEach((k) => { pending[k] = true; }); });
  }
  const later = () => { if (!timer) timer = setTimeout(push, 800); };
  Storage.prototype.setItem = function (k, v) {
    origSet.call(this, k, v);
    if (this === ls && String(k).indexOf(NS) === 0) { meta[k] = Date.now(); saveMeta(); pending[k] = true; later(); }
  };
  Storage.prototype.removeItem = function (k) {
    origDel.call(this, k);
    if (this === ls && String(k).indexOf(NS) === 0) { meta[k] = Date.now(); saveMeta(); pending[k] = true; later(); }
  };
  function pull() {
    return fetch('/api/dados', { credentials: 'same-origin', cache: 'no-store' }).then((r) => r.ok ? r.json() : null).then((srv) => {
      if (!srv) return false;
      let mudou = false;
      Object.keys(srv).forEach((k) => {
        if (k.indexOf(NS) !== 0) return;
        const e = srv[k];
        if ((e.t || 0) > (meta[k] || 0)) {
          if (e.v == null) origDel.call(ls, k); else origSet.call(ls, k, e.v);
          meta[k] = e.t; mudou = true;
        }
      });
      for (let i = 0; i < ls.length; i++) {
        const k = ls.key(i);
        if (k.indexOf(NS) !== 0) continue;
        if (!meta[k]) meta[k] = 1;
        if (!srv[k] || (srv[k].t || 0) < meta[k]) pending[k] = true;
      }
      saveMeta();
      if (Object.keys(pending).length) later();
      return mudou;
    }).catch(() => false);
  }
  window.__rvReady = Promise.race([pull(), new Promise((r) => setTimeout(r, 2500))]);
  window.addEventListener('pagehide', () => push(true));
  document.addEventListener('visibilitychange', () => {
    if (document.visibilityState === 'hidden') { push(true); return; }
    const ativo = document.activeElement;
    pull().then((mudou) => { if (mudou && !(ativo && /INPUT|TEXTAREA/.test(ativo.tagName))) location.reload(); });
  });
})();
// Pequeno motor de telas do Rumavi: {{campo}}, <sc-for>, <sc-if> e eventos.
// A tela é atualizada por comparação (sem recriar tudo), para não perder cliques, foco nem o que foi digitado.
class DCLogic {
  constructor(props) { this.props = props || {}; this.state = {}; }
  setState(patch) {
    const p = typeof patch === 'function' ? patch(this.state, this.props) : patch;
    this.state = Object.assign({}, this.state, p);
    if (this._render) this._render();
  }
  forceUpdate() { if (this._render) this._render(); }
}

// Modo escuro: as cores claras viram as escuras na hora de desenhar a tela.
const RV_ESCURO = document.documentElement.dataset.tema === 'escuro';
const RV_BG = { '#FFFFFF': 'rgba(255,255,255,.08)', '#DCE7F7': '#111A31', '#E2E1F6': '#111A31', '#1F2042': '#2E3A66', '#5552CC': '#5A57D6',
  '#ECEBFC': 'rgba(163,161,255,.18)', '#E4E3F7': 'rgba(255,255,255,.08)', '#DCDBF3': 'rgba(255,255,255,.1)', '#D3D3F2': 'rgba(255,255,255,.14)', '#A9A8D0': 'rgba(255,255,255,.25)',
  'RGBA(255,255,255,.34)': 'rgba(22,34,70,.55)', 'RGBA(255,255,255,.6)': 'rgba(255,255,255,.08)', 'RGBA(255,255,255,.14)': 'rgba(255,255,255,.02)', 'RGBA(255,255,255,.55)': 'rgba(255,255,255,.06)',
  'RGBA(255,255,255,.75)': 'rgba(80,110,210,.16)', 'RGBA(150,196,240,.6)': 'rgba(60,100,200,.35)', 'RGBA(170,205,245,.55)': 'rgba(50,80,170,.3)', 'RGBA(255,255,255,.5)': 'rgba(255,255,255,.07)',
  'RGBA(255,255,255,.82)': 'rgba(24,34,66,.9)', 'RGBA(255,255,255,.35)': 'rgba(255,255,255,.12)' };
const RV_FG = { '#1F2042': '#EEF1FC', '#4A4C74': '#AEB9DA', '#7C7EA3': '#8892B8', '#5552CC': '#A9B2FF', '#4644B8': '#C3CAFF', '#A9A8D0': '#6E7AA6', '#B0402B': '#FFAA9A',
  '#2F3068': '#D5DBF5', '#D3D3F2': 'rgba(255,255,255,.25)' };
const RV_LN = { '#D3D3F2': 'rgba(255,255,255,.12)', '#A9A8D0': 'rgba(255,255,255,.3)', '#DCDBF3': 'rgba(255,255,255,.1)', '#FFFFFF': 'rgba(255,255,255,.12)', '#E4E3F7': 'rgba(255,255,255,.1)',
  '#1F2042': 'rgba(255,255,255,.7)', 'RGBA(255,255,255,.8)': 'rgba(255,255,255,.09)', 'RGBA(255,255,255,.95)': 'rgba(255,255,255,.07)', 'RGBA(255,255,255,.85)': 'rgba(255,255,255,.08)',
  'RGBA(255,255,255,.9)': 'rgba(255,255,255,.1)' };
function rvDecl(prop, val) {
  prop = prop.trim().toLowerCase();
  let map;
  if (prop === 'color' || prop === 'fill' || prop === 'stroke' || prop === 'caret-color') map = RV_FG;
  else if (prop.indexOf('background') === 0) map = RV_BG;
  else if (prop.indexOf('border') === 0 || prop === 'outline' || prop === 'box-shadow') map = RV_LN;
  else return val;
  return val.replace(/#[0-9a-fA-F]{6}\b|rgba\([^)]*\)/g, (c) => {
    const k = c.replace(/\s+/g, '').toUpperCase();
    if (map[k]) return map[k];
    if (map === RV_LN && (k.indexOf('RGBA(70,60,160,') === 0 || k.indexOf('RGBA(40,50,120,') === 0)) return 'rgba(2,6,22,.45)';
    return c;
  });
}
function rvCss(txt) { return RV_ESCURO ? txt.replace(/([a-zA-Z-]+)(\s*:\s*)([^;{}]+)/g, (m, p, sp, v) => p + sp + rvDecl(p, v)) : txt; }
window.rvCss = rvCss;
if (RV_ESCURO) document.querySelectorAll('style').forEach((st) => { st.textContent = rvCss(st.textContent); });
document.addEventListener('click', (e) => {
  if (!e.target.closest || !e.target.closest('[data-tema-btn]')) return;
  try { window.localStorage.setItem('rumavi-tema', RV_ESCURO ? 'claro' : 'escuro'); } catch (err) {}
  window.location.reload();
});

function dcLookup(path, scope) {
  path = path.trim();
  if (path === 'true') return true;
  if (path === 'false') return false;
  if (/^-?\d+(\.\d+)?$/.test(path)) return Number(path);
  let v = scope;
  for (const k of path.split('.')) { if (v == null) return undefined; v = v[k]; }
  return v;
}

function dcInterp(str, scope) {
  return str.replace(/\{\{([^}]+)\}\}/g, (_, p) => { const v = dcLookup(p, scope); return v == null ? '' : String(v); });
}

function dcListen(el) {
  if (!el.__l) el.__l = {};
  Object.keys(el.__h || {}).forEach((ev) => {
    if (el.__l[ev]) return;
    el.__l[ev] = true;
    el.addEventListener(ev, (e) => { const fn = el.__h && el.__h[ev]; if (fn) fn(e); });
  });
}

function dcProcess(node, scope, semTema) {
  const out = [];
  for (const child of Array.from(node.childNodes)) {
    if (child.nodeType === 3) {
      out.push(document.createTextNode(child.nodeValue.includes('{{') ? dcInterp(child.nodeValue, scope) : child.nodeValue));
      continue;
    }
    if (child.nodeType !== 1) continue;
    const tag = child.tagName.toLowerCase();
    if (tag === 'sc-for') {
      const m = /^\{\{(.+)\}\}$/.exec((child.getAttribute('list') || '').trim());
      const list = m ? dcLookup(m[1], scope) : null;
      const as = child.getAttribute('as') || 'item';
      (list || []).forEach((item, i) => {
        out.push(...dcProcess(child, Object.assign({}, scope, { [as]: item, $index: i }), semTema));
      });
      continue;
    }
    if (tag === 'sc-if') {
      const m = /^\{\{(.+)\}\}$/.exec((child.getAttribute('value') || '').trim());
      if (m && dcLookup(m[1], scope)) out.push(...dcProcess(child, scope, semTema));
      continue;
    }
    const el = child.namespaceURI === 'http://www.w3.org/2000/svg'
      ? document.createElementNS(child.namespaceURI, child.tagName)
      : document.createElement(child.tagName);
    el.__h = {};
    const pular = semTema || (tag === 'header' && /background:\s*#1F2042/i.test(child.getAttribute('style') || '')) || (tag === 'svg' && !!child.querySelector('rect'));
    for (const a of Array.from(child.attributes)) {
      if (a.name.startsWith('hint-')) continue;
      const whole = /^\{\{([^}]+)\}\}$/.exec(a.value.trim());
      if (a.name.startsWith('on') && whole) {
        const fn = dcLookup(whole[1], scope);
        if (typeof fn === 'function') el.__h[a.name.slice(2)] = fn;
        continue;
      }
      let v = a.value.includes('{{') ? dcInterp(a.value, scope) : a.value;
      if (RV_ESCURO && !pular) {
        if (a.name === 'style') v = rvCss(v);
        else if (a.name === 'fill' || a.name === 'stroke') v = rvDecl(a.name, v);
      }
      el.setAttribute(a.name, v);
    }
    dcListen(el);
    for (const c of dcProcess(child, scope, pular)) el.appendChild(c);
    out.push(el);
  }
  return out;
}

function dcPatch(a, b) {
  if (a.nodeType !== b.nodeType || a.nodeName !== b.nodeName) { a.replaceWith(b); return; }
  if (a.nodeType === 3) { if (a.nodeValue !== b.nodeValue) a.nodeValue = b.nodeValue; return; }
  if (a.nodeType !== 1) return;
  // um campo marcado com data-v recebe o conteúdo novo quando o data-v muda (ex.: notas de outro dia)
  if (a.hasAttribute('data-v') && a.getAttribute('data-v') !== b.getAttribute('data-v') && 'value' in a) {
    a.value = b.tagName === 'TEXTAREA' ? b.textContent : (b.getAttribute('value') || '');
  }
  for (const at of Array.from(a.attributes)) if (!b.hasAttribute(at.name)) a.removeAttribute(at.name);
  for (const at of Array.from(b.attributes)) if (a.getAttribute(at.name) !== at.value) a.setAttribute(at.name, at.value);
  a.__h = b.__h || {};
  dcListen(a);
  if (a.tagName === 'TEXTAREA') return; // o texto digitado é da pessoa
  dcPatchChildren(a, Array.from(b.childNodes));
}

function dcPatchChildren(parent, next) {
  const cur = Array.from(parent.childNodes);
  next.forEach((n, i) => { if (i < cur.length) dcPatch(cur[i], n); else parent.appendChild(n); });
  for (let i = next.length; i < cur.length; i++) cur[i].remove();
}

function mountDC(Comp) {
  (window.__rvReady || Promise.resolve()).then(() => mountNow(Comp));
}

function mountNow(Comp) {
  const app = document.getElementById('app');
  const tpl = document.getElementById('tpl').content;
  const comp = new Comp({});
  let first = true;
  comp._render = () => {
    const nodes = dcProcess(tpl, comp.renderVals() || {});
    if (first) { nodes.forEach((n) => app.appendChild(n)); first = false; }
    else dcPatchChildren(app, nodes);
  };
  comp._render();
  if (comp.componentDidMount) comp.componentDidMount();
  window.addEventListener('pagehide', () => { if (comp.componentWillUnmount) comp.componentWillUnmount(); });
  if (location.hash) { const t = document.getElementById(location.hash.slice(1)); if (t) t.scrollIntoView(); }
}
