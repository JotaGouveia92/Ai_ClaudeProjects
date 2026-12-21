/* CAYA Travel — tiny template runtime for the static site build. */
(function () {
  class DCLogic {
    constructor(props) { this.props = props || {}; this.state = {}; }
    setState(patch) { Object.assign(this.state, patch || {}); this._render(); }
    renderVals() { return {}; }
  }

  const classes = {};
  function getClass(name) {
    if (!classes[name]) {
      const code = document.getElementById('logic-' + name).textContent;
      classes[name] = new Function('DCLogic', code + '\n;return Component;')(DCLogic);
    }
    return classes[name];
  }

  const exprCache = {};
  function evalExpr(expr, scope) {
    expr = expr.trim();
    let fn = exprCache[expr];
    if (!fn) fn = exprCache[expr] = new Function('s', 'with (s) { return (' + expr + '); }');
    try { return fn(scope); } catch (e) { return undefined; }
  }
  const ONE = /^\s*\{\{([\s\S]+?)\}\}\s*$/;
  function interp(str, scope) {
    return str.replace(/\{\{([\s\S]+?)\}\}/g, (_, e) => { const v = evalExpr(e, scope); return v == null ? '' : String(v); });
  }
  function value(str, scope) {
    const m = str && str.match(ONE);
    return m ? evalExpr(m[1], scope) : str;
  }

  function processChildren(parent, scope, inst, out) {
    for (const c of Array.from(parent.childNodes)) processNode(c, scope, inst, out);
  }

  function processNode(node, scope, inst, out) {
    if (node.nodeType === 3) {
      out.push(document.createTextNode(node.nodeValue.includes('{{') ? interp(node.nodeValue, scope) : node.nodeValue));
      return;
    }
    if (node.nodeType !== 1) return;
    const tag = node.localName;
    if (tag === 'sc-for') {
      const list = value(node.getAttribute('list'), scope) || [];
      const as = node.getAttribute('as') || 'item';
      list.forEach((item, i) => {
        const s = Object.create(scope); s[as] = item; s.$index = i;
        processChildren(node, s, inst, out);
      });
      return;
    }
    if (tag === 'sc-if') {
      if (value(node.getAttribute('value'), scope)) processChildren(node, scope, inst, out);
      return;
    }
    if (tag === 'dc-import') {
      const props = {};
      for (const a of Array.from(node.attributes)) {
        if (a.name === 'name' || a.name.startsWith('hint-')) continue;
        props[a.name] = value(a.value, scope);
      }
      const host = document.createElement('div');
      host.style.display = 'contents';
      const idx = inst._childIdx++;
      let child = inst._children[idx];
      if (!child || child._name !== node.getAttribute('name')) {
        child = inst._children[idx] = createInstance(node.getAttribute('name'), props);
      } else child.props = props;
      child._host = host; child._render();
      out.push(host);
      return;
    }
    const el = document.createElementNS(node.namespaceURI, node.tagName.toLowerCase() === node.tagName ? node.tagName : node.localName);
    for (const a of Array.from(node.attributes)) {
      if (/^on/i.test(a.name)) {
        const fn = value(a.value, scope);
        if (typeof fn === 'function') el.addEventListener(a.name.slice(2).toLowerCase(), fn);
        continue;
      }
      el.setAttribute(a.name, a.value.includes('{{') ? interp(a.value, scope) : a.value);
    }
    const kids = [];
    processChildren(tag === 'template' ? node.content : node, scope, inst, kids);
    kids.forEach(k => el.appendChild(k));
    out.push(el);
  }

  function createInstance(name, props) {
    const C = getClass(name);
    const inst = new C(props);
    inst._name = name; inst._children = [];
    inst._render = function () {
      if (!this._host) return;
      const vals = this.renderVals() || {};
      const scope = Object.assign(Object.create(null), vals);
      this._childIdx = 0;
      const out = [];
      processChildren(document.getElementById('tpl-' + name).content, scope, this, out);
      // keep focus position stable across re-renders
      const y = window.scrollY;
      this._host.replaceChildren(...out);
      if (Math.abs(window.scrollY - y) > 2) window.scrollTo(0, y);
    };
    return inst;
  }

  window.CAYA = {
    mount(name, el) { const inst = createInstance(name, {}); inst._host = el; inst._render(); return inst; }
  };
})();
