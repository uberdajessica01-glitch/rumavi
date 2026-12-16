// Conta ativa: a dona usa "rumavi:", a demo usa "rumavi-demo:" (separado e zerado a cada entrada).
(function () {
  const m = (document.cookie.match(/(?:^|;\s*)rumavi_modo=(\w+)/) || [])[1];
  window.__rumaviModo = m || '';
  window.__rns = m === 'demo' ? 'rumavi-demo:' : 'rumavi:';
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

function dcProcess(node, scope) {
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
        out.push(...dcProcess(child, Object.assign({}, scope, { [as]: item, $index: i })));
      });
      continue;
    }
    if (tag === 'sc-if') {
      const m = /^\{\{(.+)\}\}$/.exec((child.getAttribute('value') || '').trim());
      if (m && dcLookup(m[1], scope)) out.push(...dcProcess(child, scope));
      continue;
    }
    const el = child.namespaceURI === 'http://www.w3.org/2000/svg'
      ? document.createElementNS(child.namespaceURI, child.tagName)
      : document.createElement(child.tagName);
    el.__h = {};
    for (const a of Array.from(child.attributes)) {
      if (a.name.startsWith('hint-')) continue;
      const whole = /^\{\{([^}]+)\}\}$/.exec(a.value.trim());
      if (a.name.startsWith('on') && whole) {
        const fn = dcLookup(whole[1], scope);
        if (typeof fn === 'function') el.__h[a.name.slice(2)] = fn;
        continue;
      }
      el.setAttribute(a.name, a.value.includes('{{') ? dcInterp(a.value, scope) : a.value);
    }
    dcListen(el);
    for (const c of dcProcess(child, scope)) el.appendChild(c);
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
