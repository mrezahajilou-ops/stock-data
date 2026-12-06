/* Paywall for Reza's stock sites (Dec 2026) - shared by every site except sahamanaliz.com.
 * tools/paywall_inject.py writes /assets/rzpw.js = "var RZPW_CFG={...};" + this file, and adds it to every page.
 * 12 pages a day are free (counted by the rz-events worker, events/paywall.js); the home page, the tools overview and
 * the membership page never count. Search engine crawlers never see the wall: the page HTML is complete, the wall is
 * drawn only in visitors' browsers after the count says the day's free pages are used up.
 * Sign-in is the sites' Google sign-in (same token as the account button, localStorage "rz_user"). */
(function () {
  var C = window.RZPW_CFG; if (!C) return;
  var A = C.api, T = C.t, d = document;
  if (/bot|crawl|spider|slurp|bingpreview|mediapartners|adsbot|google-|googleother|yandex|baidu|lighthouse/i.test(navigator.userAgent || '')) return;   // search engines only: automated browsers that scrape still meet the wall

  function tr(k, o) { var s = T[k] || ''; o = o || {}; o.site = o.site || C.site; o.limit = o.limit || C.limit; return s.replace(/\{(\w+)\}/g, function (m, x) { return o[x] != null ? o[x] : m; }); }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function ls(k, v) { try { if (v === undefined) return localStorage.getItem(k); if (v === null) localStorage.removeItem(k); else localStorage.setItem(k, v); } catch (e) { return null; } }
  function me() { try { return JSON.parse(ls('rz_user') || 'null'); } catch (e) { return null; } }
  function vid() { var v = ls('rz_vid'); if (!v || !/^[a-z0-9]{8,40}$/.test(v)) { v = ''; for (var i = 0; i < 20; i++) v += 'abcdefghijklmnopqrstuvwxyz0123456789'[Math.floor(Math.random() * 36)]; ls('rz_vid', v); } return v; }
  function api(p, body) {
    var u = me(), h = {}; if (u && u.t) h['X-RZ-User'] = u.t; if (body) h['Content-Type'] = 'application/json';
    return fetch(A + p, { method: body ? 'POST' : 'GET', headers: h, body: body ? JSON.stringify(body) : undefined, credentials: 'omit' })
      .then(function (r) { if (r.status === 401) ls('rz_user', null); return r.json().then(function (j) { j._s = r.status; return j; }); });
  }
  // Google sign-in through the worker (same flow as the account button); resolves when the token is stored
  function login() {
    return new Promise(function (res) {
      var url = A + '/auth/start?o=' + encodeURIComponent(location.origin) + '&hl=' + C.hl, w = null;
      function got(ev) {
        if (ev.origin !== A || !ev.data || ev.data.type !== 'rz-auth') return;
        window.removeEventListener('message', got);
        if (ev.data.ok !== false && ev.data.t) ls('rz_user', JSON.stringify({ t: ev.data.t, e: ev.data.e, n: ev.data.n, p: ev.data.p }));
        res(me());
      }
      window.addEventListener('message', got);
      try { w = window.open(url, 'rzauth', 'width=480,height=640'); } catch (e) {}
      if (!w) { try { sessionStorage.setItem('rz_back', location.pathname + location.search); } catch (e) {} location.href = url; }
    });
  }
  // the redirect fallback of the sign-in (popup blocked) comes back as #rzauth=...
  (function () {
    var m = location.hash.match(/^#rzauth=(.*)$/); if (!m || window.rzAcc) return;   // the account button handles it when present
    try { var o = JSON.parse(decodeURIComponent(m[1])); if (o && o.t) ls('rz_user', JSON.stringify(o)); } catch (e) {}
    try { history.replaceState(null, '', location.pathname + location.search); } catch (e) {}
  })();

  var plans = null;
  function getPlans() { return plans || (plans = api('/pw/plans')); }
  function money(P, v) {
    var n = P.zero ? v : v / 100;
    if (C.rtl && P.cur === 'usd') return '‎$' + (n % 1 === 0 ? String(n) : n.toFixed(2));   // Arabic: "$5.99", not "US$" (no Latin letters on the Arabic site)
    try { return new Intl.NumberFormat(P.loc, { style: 'currency', currency: P.cur.toUpperCase(), currencyDisplay: C.rtl ? 'narrowSymbol' : 'symbol', maximumFractionDigits: P.zero || n % 1 === 0 ? 0 : 2, minimumFractionDigits: P.zero || n % 1 === 0 ? 0 : 2 }).format(n); }
    catch (e) { return n + ' ' + P.cur.toUpperCase(); }
  }

  /* ---------- styles ---------- */
  var css = '#rzpw,#rzpw *,.rzpw-box,.rzpw-box *{box-sizing:border-box}' +
    '#rzpw{position:fixed;inset:0;z-index:2147483000;background:rgba(7,9,13,.74);-webkit-backdrop-filter:blur(7px);backdrop-filter:blur(7px);display:flex;align-items:flex-start;justify-content:center;overflow-y:auto;padding:6vh 14px 30px}' +
    'html.rzpw-lock{overflow:hidden}' +
    '.rzpw-box{width:100%;max-width:520px;background:#11141A;color:#E8E4DA;border:1px solid #2A2F3A;border-radius:20px;padding:26px 22px 20px;box-shadow:0 24px 70px rgba(0,0,0,.55);font:15px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif}' +
    '.rzpw-box h2{font-size:22px;line-height:1.3;margin:0 0 8px;color:#F4F0E6;font-weight:800}' +
    '.rzpw-box p{margin:0 0 14px;color:#B9B4A8}' +
    '.rzpw-plans{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:16px 0 14px}' +
    '.rzpw-plan{position:relative;display:flex;flex-direction:column;justify-content:flex-start;align-items:flex-start;text-align:start;background:#0C0E12;border:1.5px solid #2A2F3A;border-radius:14px;padding:14px 14px 12px;cursor:pointer;color:inherit;font:inherit}' +
    '.rzpw-plan.on{border-color:#C9A961;box-shadow:0 0 0 3px rgba(201,169,97,.18)}' +
    '.rzpw-plan b{display:block;font-size:14px;color:#B9B4A8;font-weight:600}' +
    '.rzpw-plan .pr{display:block;font-size:24px;font-weight:800;color:#F4F0E6;margin-top:4px;white-space:nowrap}.rzpw-plan .pr small{font-size:13px;font-weight:500;color:#8F8A7E;margin-inline-start:3px}' +
    '.rzpw-plan .eq{display:block;font-size:12.5px;color:#8F8A7E;margin-top:2px}' +
    '.rzpw-plan .tag{position:absolute;top:-10px;inset-inline-end:10px;background:#C9A961;color:#15120A;font-size:11.5px;font-weight:800;border-radius:999px;padding:2px 9px}' +
    '.rzpw-ok{display:flex;gap:10px;align-items:flex-start;font-size:13px;color:#B9B4A8;margin:4px 0 14px;cursor:pointer}.rzpw-ok input{margin-top:3px;width:17px;height:17px;flex:none;accent-color:#C9A961}' +
    '.rzpw-ok a{color:#C9A961}' +
    '.rzpw-go{display:block;width:100%;border:0;border-radius:12px;background:#C9A961;color:#15120A;font:inherit;font-weight:800;font-size:16px;padding:13px;cursor:pointer}' +
    '.rzpw-go:disabled{opacity:.6;cursor:wait}' +
    '.rzpw-any{text-align:center;font-size:12.5px;color:#8F8A7E;margin:8px 0 0}' +
    '.rzpw-msg:empty{display:none}.rzpw-msg{font-size:13px;color:#E07A6E;margin:8px 0 0;text-align:center}' +
    '.rzpw-alt{border-top:1px solid #222733;margin-top:16px;padding-top:14px;display:flex;flex-wrap:wrap;gap:8px 16px;justify-content:space-between;align-items:center;font-size:13.5px}' +
    '.rzpw-alt button,.rzpw-alt a{background:none;border:0;padding:0;color:#C9A961;font:inherit;cursor:pointer;text-decoration:none}' +
    '.rzpw-alt span{color:#8F8A7E;flex-basis:100%}' +
    '#rzpw-pill{position:fixed;z-index:2147482000;bottom:16px;inset-inline-start:16px;background:#11141A;color:#E8E4DA;border:1px solid #2A2F3A;border-radius:999px;padding:8px 14px;font:13px system-ui,sans-serif;box-shadow:0 8px 26px rgba(0,0,0,.4);text-decoration:none}' +
    '#rzpw-pill b{color:#C9A961}' +
    '.rzpw-st{background:#0C0E12;border:1px solid #2A2F3A;border-radius:14px;padding:16px;margin:0 0 16px}.rzpw-st .ok{color:#4FA37A;font-weight:800}' +
    '.rzpw-st button{margin-top:10px;background:none;border:1px solid #3A404D;color:inherit;border-radius:999px;padding:7px 14px;font:inherit;cursor:pointer}' +
    '@media (max-width:860px){#rzpw-pill{bottom:calc(78px + env(safe-area-inset-bottom,0px))}}' +
    '@media (max-width:420px){.rzpw-box{padding:22px 16px 16px}.rzpw-plan .pr{font-size:21px}.rzpw-box h2{font-size:20px}}';
  var st = d.createElement('style'); st.textContent = css; d.head.appendChild(st);

  /* ---------- the plan picker (paywall and membership page) ---------- */
  function picker(box, P, opt) {
    var save = Math.round((1 - P.y / (12 * P.m)) * 100), sel = 'y';
    var perMonthOfYear = money(P, P.zero ? Math.round(P.y / 12) : Math.round(P.y / 12));
    box.innerHTML = (opt.head || '') +
      '<div class="rzpw-plans" role="radiogroup">' +
      '<button type="button" class="rzpw-plan" data-p="m" role="radio"><b>' + esc(tr('m')) + '</b><span class="pr">' + esc(money(P, P.m)) + '<small>' + esc(tr('per_m')) + '</small></span></button>' +
      '<button type="button" class="rzpw-plan on" data-p="y" role="radio" aria-checked="true"><span class="tag">' + esc(save > 0 ? tr('save', { p: save }) : tr('best')) + '</span><b>' + esc(tr('y')) + '</b><span class="pr">' + esc(money(P, P.y)) + '<small>' + esc(tr('per_y')) + '</small></span><span class="eq">≈ ' + esc(perMonthOfYear) + ' ' + esc(tr('per_m')) + '</span></button></div>' +
      '<label class="rzpw-ok"><input type="checkbox"><span>' + esc(tr('consent', { terms: '\u0001' })).replace('\u0001', '<a href="/subscription/#terms" target="_blank" rel="noopener">' + esc(tr('terms')) + '</a>') + '</span></label>' +
      '<button type="button" class="rzpw-go">' + esc(me() ? tr('go') : tr('go_in')) + '</button>' +
      '<p class="rzpw-any">' + esc(tr('any')) + '</p><p class="rzpw-msg" aria-live="polite"></p>' + (opt.foot || '');
    var ps = box.querySelectorAll('.rzpw-plan'), go = box.querySelector('.rzpw-go'), ok = box.querySelector('.rzpw-ok input'), msg = box.querySelector('.rzpw-msg');
    [].forEach.call(ps, function (b) { b.onclick = function () { sel = b.getAttribute('data-p'); [].forEach.call(ps, function (x) { x.classList.toggle('on', x === b); x.setAttribute('aria-checked', x === b ? 'true' : 'false'); }); }; });
    go.onclick = function () {
      msg.textContent = '';
      if (!ok.checked) { msg.textContent = tr('need_ok'); ok.focus(); return; }
      go.disabled = true;
      (me() ? Promise.resolve(me()) : login()).then(function (u) {
        if (!u) { go.disabled = false; return; }
        go.textContent = tr('wait');
        return api('/pw/checkout', { plan: sel, ok: true, back: opt.back || location.pathname + location.search }).then(function (j) {
          if (j.url) { location.href = j.url; return; }
          if (j.paid) { location.reload(); return; }
          go.disabled = false; go.textContent = tr('go'); msg.textContent = tr('err');
        });
      }).catch(function () { go.disabled = false; go.textContent = me() ? tr('go') : tr('go_in'); msg.textContent = tr('err'); });
    };
  }

  /* ---------- the wall ---------- */
  function wall() {
    if (d.getElementById('rzpw')) return;
    getPlans().then(function (P) {
      if (!P || !P.on) return;
      var o = d.createElement('div'); o.id = 'rzpw'; o.setAttribute('role', 'dialog'); o.setAttribute('aria-modal', 'true'); o.dir = C.rtl ? 'rtl' : 'ltr';
      o.innerHTML = '<div class="rzpw-box"></div>';
      d.body.appendChild(o); d.documentElement.classList.add('rzpw-lock');
      picker(o.firstChild, P, {
        head: '<h2>' + esc(tr('h')) + '</h2><p>' + esc(tr('sub')) + '</p>',
        foot: '<div class="rzpw-alt">' + (me() ? '' : '<button type="button" class="in">' + esc(tr('member')) + '</button>') +
          '<a href="/">' + esc(tr('home')) + '</a><span>' + esc(tr('later')) + '</span></div>'
      });
      var b = o.querySelector('.rzpw-alt .in');
      if (b) b.onclick = function () { login().then(function (u) { if (u) count(true); }); };
    });
  }
  function unwall() { var o = d.getElementById('rzpw'); if (o) o.remove(); d.documentElement.classList.remove('rzpw-lock'); }
  function pill(left) {
    var p = d.getElementById('rzpw-pill');
    if (!p) { p = d.createElement('a'); p.id = 'rzpw-pill'; p.href = '/subscription/'; p.dir = C.rtl ? 'rtl' : 'ltr'; d.body.appendChild(p); }
    p.innerHTML = esc(tr('left', { n: '\u0001' })).replace('\u0001', '<b>' + left + '</b>');
  }

  function count(again) {
    return api('/pw/m', { u: vid(), p: path }).then(function (j) {
      if (!j || !j.on) return;
      if (j.paid || !j.over) unwall();
      if (j.paid) { var p = d.getElementById('rzpw-pill'); if (p) p.remove(); return; }
      if (j.over) wall(); else if (j.left <= 3) pill(j.left);
    }).catch(function () { /* the counter is down: never block the page */ });
  }

  /* ---------- membership page (/subscription/) ---------- */
  function page(root) {
    var q = new URLSearchParams(location.search), back = q.get('back') || '/';
    if (!/^\/[^\/]/.test(back) && back !== '/') back = '/';
    var stBox = d.createElement('div'); stBox.className = 'rzpw-st'; root.appendChild(stBox);
    var pick = d.createElement('div'); pick.className = 'rzpw-box'; pick.style.maxWidth = '560px'; root.appendChild(pick);
    function date(t) { try { return new Date(t * 1000).toLocaleDateString(C.loc, { year: 'numeric', month: 'long', day: 'numeric' }); } catch (e) { return new Date(t * 1000).toISOString().slice(0, 10); } }
    function show(m) {
      var u = me();
      if (!u) {
        stBox.innerHTML = '<div>' + esc(tr('none')) + '</div><button type="button">' + esc(tr('sign_in')) + '</button>';
        stBox.querySelector('button').onclick = function () { login().then(function () { load(); }); };
      } else if (m && m.paid) {
        stBox.innerHTML = '<div class="ok">✓ ' + esc(m.cancel ? tr('st_end', { d: date(m.until) }) : tr('st_on', { d: date(m.until) })) + '</div><div style="color:#8F8A7E;font-size:13px">' +
          esc(tr('as', { e: u.e || m.email || '' })) + '</div>' + (m.admin ? '' : '<button type="button" class="cx">' + esc(m.cancel ? tr('btn_undo') : tr('btn_cancel')) + '</button>');
        if (m.admin) { pick.style.display = 'none'; return; }   // site owner: no Stripe membership to cancel
        stBox.querySelector('.cx').onclick = function () {
          if (!m.cancel && !confirm(tr('ask_cancel'))) return;
          api('/pw/cancel', { undo: !!m.cancel }).then(function (j) { if (j && j.paid !== undefined) show(j); else alert(tr('err')); });
        };
        pick.style.display = 'none'; return;
      } else {
        stBox.innerHTML = '<div>' + esc(tr('none')) + '</div><div style="color:#8F8A7E;font-size:13px">' + esc(tr('as', { e: u.e || '' })) + '</div>';
      }
      pick.style.display = '';
      getPlans().then(function (P) { if (P && P.on) picker(pick, P, { head: '<h2>' + esc(tr('plans')) + '</h2>', back: back }); else pick.style.display = 'none'; });
    }
    function load() { if (!me()) { show(null); return; } api('/pw/me').then(show).catch(function () { show(null); }); }
    if (q.get('pw') === 'ok' && q.get('cs')) {
      stBox.textContent = tr('checking'); pick.style.display = 'none';
      api('/pw/confirm', { cs: q.get('cs') }).then(function (j) {
        try { history.replaceState(null, '', location.pathname); } catch (e) {}
        if (j && j.paid) {
          stBox.innerHTML = '<div class="ok" style="font-size:18px">✓ ' + esc(tr('ok_h')) + '</div><div style="margin-top:6px">' + esc(tr('st_on', { d: date(j.until) })) + '</div>' +
            '<a class="rzpw-go" style="margin-top:12px;text-align:center;text-decoration:none" href="' + esc(back) + '">' + esc(tr('back')) + '</a>';
        } else load();
      }).catch(load);
    } else load();
  }

  var path = location.pathname; if (!/\/$/.test(path) && !/\.[a-z0-9]+$/i.test(path)) path += '/';
  var root = d.getElementById('rzpw-page');
  function start() {
    if (root) { page(root); return; }
    if (C.free.indexOf(path) >= 0 || /\/404(\.html)?$/.test(path)) return;
    count(false);
  }
  if (d.readyState === 'loading') d.addEventListener('DOMContentLoaded', start); else start();
  // back/forward cache: a page restored from memory is a new view
  window.addEventListener('pageshow', function (e) { if (e.persisted && !root) count(true); });
})();
