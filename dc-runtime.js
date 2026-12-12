/* Nae's Collection page runtime.
   Renders the page templates (compiled to JSON by build.py) with React,
   binding {{ holes }}, <sc-if>, <sc-for> and <dc-import> to each page's logic class. */
(function () {
  'use strict';
  var R = window.React, RD = window.ReactDOM;
  var comps = {};
  var WHOLE = /^\s*\{\{\s*([^{}]+?)\s*\}\}\s*$/;
  var ANY = /\{\{\s*([^{}]+?)\s*\}\}/g;

  function lookup(scope, path) {
    path = path.trim();
    if (path === 'true') return true;
    if (path === 'false') return false;
    if (path === 'null') return null;
    if (/^-?\d+(\.\d+)?$/.test(path)) return +path;
    if (/^'.*'$|^".*"$/.test(path)) return path.slice(1, -1);
    var v = scope, parts = path.split('.');
    for (var i = 0; i < parts.length; i++) {
      if (v == null) return undefined;
      v = v[parts[i]];
    }
    return v;
  }
  function interp(str, scope) {
    if (str.indexOf('{{') < 0) return str;
    return str.replace(ANY, function (m, p) { var v = lookup(scope, p); return v == null ? '' : String(v); });
  }
  function attrVal(v, scope) {
    var m = WHOLE.exec(v);
    return m ? lookup(scope, m[1]) : interp(v, scope);
  }
  function camel(p) {
    if (p.indexOf('--') === 0) return p;
    p = p.replace(/^-(webkit|moz|ms)-/, function (m, v) { return (v === 'ms' ? 'ms' : v.charAt(0).toUpperCase() + v.slice(1)) + '-'; });
    return p.replace(/-([a-z])/g, function (m, c) { return c.toUpperCase(); });
  }
  function parseStyle(s) {
    var out = {}, depth = 0, cur = '', parts = [];
    for (var i = 0; i < s.length; i++) {
      var ch = s.charAt(i);
      if (ch === '(') depth++;
      else if (ch === ')') depth--;
      if (ch === ';' && depth === 0) { parts.push(cur); cur = ''; } else cur += ch;
    }
    parts.push(cur);
    for (var j = 0; j < parts.length; j++) {
      var d = parts[j], k = d.indexOf(':');
      if (k < 0) continue;
      var name = d.slice(0, k).trim(), val = d.slice(k + 1).trim();
      if (!name || !val) continue;
      out[camel(name)] = val;
    }
    return out;
  }
  function frag(kids, scope, key) {
    var args = [R.Fragment, { key: key }];
    for (var i = 0; i < kids.length; i++) args.push(h(kids[i], scope));
    return R.createElement.apply(null, args);
  }
  function h(node, scope, key) {
    if (typeof node === 'string') return node.indexOf('{{') < 0 ? node : interp(node, scope);
    var tag = node[0], attrs = node[1], kids = node[2];
    if (tag === 'sc-if') return attrVal(attrs.value || '', scope) ? frag(kids, scope, key) : null;
    if (tag === 'sc-for') {
      var list = attrVal(attrs.list || '', scope) || [], as = attrs.as || 'item';
      return R.createElement(R.Fragment, { key: key }, list.map(function (it, i) {
        var sc = Object.create(scope); sc[as] = it; sc.$index = i;
        return frag(kids, sc, i);
      }));
    }
    if (tag === 'dc-import') {
      var C = comps[attrs.name], cp = { key: key };
      for (var a in attrs) { if (a === 'name' || a.indexOf('hint') === 0) continue; cp[a] = attrVal(attrs[a], scope); }
      return C ? R.createElement(C, cp) : null;
    }
    var p = {};
    if (key != null) p.key = key;
    for (var k in attrs) {
      if (k.indexOf('hint') === 0) continue;
      var v = attrVal(attrs[k], scope);
      if (v === undefined || v === null) continue;
      if (k === 'style') { p.style = typeof v === 'string' ? parseStyle(v) : v; continue; }
      p[k] = v;
    }
    var args = [tag, p];
    for (var i = 0; i < kids.length; i++) args.push(h(kids[i], scope));
    return R.createElement.apply(null, args);
  }

  class DCLogic extends R.Component {
    render() {
      var vals = this.renderVals ? this.renderVals() : {};
      return h(this.constructor.__tpl, vals || {});
    }
  }

  function load() {
    var tpls = document.querySelectorAll('script[type="application/json"][data-dc-template]');
    var t = {};
    tpls.forEach(function (el) { t[el.getAttribute('data-dc-template')] = JSON.parse(el.textContent); });
    document.querySelectorAll('script[type="text/x-dc-logic"]').forEach(function (el) {
      var name = el.getAttribute('data-name');
      var Comp = new Function('DCLogic', 'React', el.textContent + '\n;return Component;')(DCLogic, R);
      Comp.__tpl = t[name];
      comps[name] = Comp;
    });
  }

  window.NaeDC = {
    mount: function (name) {
      load();
      var root = RD.createRoot(document.getElementById('app'));
      root.render(R.createElement(comps[name]));
      if (location.hash) {
        setTimeout(function () {
          var el = document.getElementById(location.hash.slice(1));
          if (el) el.scrollIntoView();
        }, 400);
      }
    }
  };
})();
