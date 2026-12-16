// Pequeno motor de telas do Rumavi: {{campo}}, <sc-for>, <sc-if> e eventos.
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
        const s = Object.assign({}, scope, { [as]: item, $index: i });
        out.push(...dcProcess(child, s));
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
    for (const a of Array.from(child.attributes)) {
      if (a.name.startsWith('hint-')) continue;
      const whole = /^\{\{([^}]+)\}\}$/.exec(a.value.trim());
      if (a.name.startsWith('on') && whole) {
        const fn = dcLookup(whole[1], scope);
        if (typeof fn === 'function') el.addEventListener(a.name.slice(2), fn);
        continue;
      }
      el.setAttribute(a.name, a.value.includes('{{') ? dcInterp(a.value, scope) : a.value);
    }
    for (const c of dcProcess(child, scope)) el.appendChild(c);
    out.push(el);
  }
  return out;
}

function mountDC(Comp) {
  const app = document.getElementById('app');
  const tpl = document.getElementById('tpl').content;
  const comp = new Comp({});
  comp._render = () => {
    // guarda o que a pessoa digitou e onde estava o foco
    const typed = {};
    app.querySelectorAll('input[id], textarea[id]').forEach((f) => { typed[f.id] = f.value; });
    const focusId = document.activeElement && document.activeElement.id;
    const frag = document.createDocumentFragment();
    dcProcess(tpl, comp.renderVals() || {}).forEach((n) => frag.appendChild(n));
    app.replaceChildren(frag);
    Object.keys(typed).forEach((id) => { const f = document.getElementById(id); if (f) f.value = typed[id]; });
    if (focusId) { const f = document.getElementById(focusId); if (f) f.focus(); }
  };
  comp._render();
  if (comp.componentDidMount) comp.componentDidMount();
  if (location.hash) { const t = document.getElementById(location.hash.slice(1)); if (t) t.scrollIntoView(); }
}
