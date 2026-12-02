
/* ------------------------------------------------------------------------------------------------------------------
 * Sign in with Google for all of Reza's stock sites (Dec 2026).
 *
 * One OAuth client (Google Cloud project metal-direction-430920-r9) whose only redirect is this worker, so the 13 site
 * domains do not each have to be registered with Google. A site opens a popup at /auth/start?o=<its origin>; Google
 * sends the visitor back to /auth/cb; the worker swaps the code for the visitor's verified email, name and picture,
 * stores them in D1 (table users) and hands a signed session token back to the opening site (postMessage to that exact
 * origin, or a #rzauth= redirect when the popup was blocked). The site keeps the token in localStorage and sends it in
 * the X-RZ-User header.
 *
 *   GET  /auth/start?o=https://bolsacondor.com     -> Google sign-in
 *   GET  /auth/cb?code=..&state=..                 -> token back to the site
 *   GET  /u/me            (X-RZ-User)               {email, name, pic, favs}
 *   POST /u/favs          (X-RZ-User) {favs:[..]}   starred tools, in order
 *
 * No client secret is needed: Google posts a signed ID token (response_type=id_token, response_mode=form_post) and the
 * worker checks its RS256 signature against Google's published keys, the audience, issuer, expiry and nonce. The key
 * that signs this worker's own session tokens is made by the worker on first use and kept in D1 (table auth_kv).
 * Variable: GOOGLE_CLIENT_ID (wrangler.toml).
 * ------------------------------------------------------------------------------------------------------------------ */
const AUTH_SITES = ['https://stockanaliz.com', 'https://saqrmarkets.com', 'https://sahamanaliz.com', 'https://www.sahamanaliz.com',
  'https://bolsacondor.com', 'https://bolsagaviao.com', 'https://aktienadler.com', 'https://kabutakajp.com', 'https://jusikmae.com',
  'https://borsakartal.com', 'https://boursefaucon.com', 'https://borsafalco.com', 'https://sahamelang.com', 'https://cophieudaibang.com'];
const AUTH_REDIRECT = 'https://rz-events.mreza-hajilou.workers.dev/auth/cb';
const SESSION_DAYS = 365;

const _enc = new TextEncoder();
function b64u(buf) { let s = ''; new Uint8Array(buf).forEach(c => s += String.fromCharCode(c)); return btoa(s).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, ''); }
function b64uStr(str) { return b64u(_enc.encode(str)); }
function unb64u(s) { s = s.replace(/-/g, '+').replace(/_/g, '/'); while (s.length % 4) s += '='; return new TextDecoder().decode(Uint8Array.from(atob(s), c => c.charCodeAt(0))); }
async function hmac(secret, msg) {
  const k = await crypto.subtle.importKey('raw', _enc.encode(secret), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  return b64u(await crypto.subtle.sign('HMAC', k, _enc.encode(msg)));
}
let _authKey = null;
async function authKey(env) {
  if (_authKey) return _authKey;
  await env.DB.prepare('CREATE TABLE IF NOT EXISTS auth_kv (k TEXT PRIMARY KEY, v TEXT)').run();
  let r = await env.DB.prepare("SELECT v FROM auth_kv WHERE k='key'").first();
  if (!r) {
    const v = b64u(crypto.getRandomValues(new Uint8Array(48)));
    await env.DB.prepare("INSERT OR IGNORE INTO auth_kv (k, v) VALUES ('key', ?1)").bind(v).run();
    r = await env.DB.prepare("SELECT v FROM auth_kv WHERE k='key'").first();
  }
  return (_authKey = r.v);
}
async function signed(env, obj) { const p = b64uStr(JSON.stringify(obj)); return p + '.' + await hmac(await authKey(env), p); }
async function unsign(env, tok) {
  const [p, s] = String(tok || '').split('.');
  if (!p || !s || s !== await hmac(await authKey(env), p)) return null;
  try { const o = JSON.parse(unb64u(p)); return o.exp && o.exp > Date.now() / 1000 ? o : null; } catch (e) { return null; }
}

let _usersReady = false;
async function usersTable(env) {
  if (_usersReady) return;
  await env.DB.prepare(`CREATE TABLE IF NOT EXISTS users (sub TEXT PRIMARY KEY, email TEXT NOT NULL, name TEXT, pic TEXT,
    first_site TEXT, last_site TEXT, created INTEGER, last_seen INTEGER, logins INTEGER DEFAULT 0, favs TEXT DEFAULT '[]')`).run();
  _usersReady = true;
}

function authCors(req) {
  const o = req.headers.get('Origin') || '';
  return { 'Access-Control-Allow-Origin': AUTH_SITES.includes(o) ? o : 'null', 'Access-Control-Allow-Methods': 'GET,POST,OPTIONS',
    'Access-Control-Allow-Headers': 'Content-Type, X-RZ-User', 'Access-Control-Max-Age': '86400', 'Vary': 'Origin' };
}

async function authRoute(req, env, url) {
  const h = authCors(req);
  if (req.method === 'OPTIONS') return new Response(null, { status: 204, headers: h });
  if (!env.GOOGLE_CLIENT_ID) return json({ error: 'sign-in not configured' }, 503, h);

  if (url.pathname === '/auth/start') {
    const o = url.searchParams.get('o') || '';
    if (!AUTH_SITES.includes(o)) return new Response('Unknown site', { status: 400 });
    const n = crypto.randomUUID();
    const state = await signed(env, { o, n, exp: Math.floor(Date.now() / 1000) + 900 });
    const g = new URL('https://accounts.google.com/o/oauth2/v2/auth');
    const q = { client_id: env.GOOGLE_CLIENT_ID, redirect_uri: AUTH_REDIRECT, response_type: 'id_token', response_mode: 'form_post',
      scope: 'openid email profile', state, nonce: n, prompt: 'select_account' };
    const hl = (url.searchParams.get('hl') || '').replace(/[^a-zA-Z\-]/g, '');
    if (hl) q.hl = hl;
    g.search = new URLSearchParams(q).toString();
    return Response.redirect(g.toString(), 302);
  }

  if (url.pathname === '/auth/cb') {
    const f = req.method === 'POST' ? await req.formData() : url.searchParams;
    const st = await unsign(env, f.get('state'));
    if (!st || !AUTH_SITES.includes(st.o)) return new Response('Sign-in expired, please try again.', { status: 400 });
    const c = await verifyGoogle(env, f.get('id_token'), st.n);
    if (!c) return back(st, null);             // cancelled or not valid
    await usersTable(env);
    const now = Math.floor(Date.now() / 1000), site = new URL(st.o).hostname;
    await env.DB.prepare(`INSERT INTO users (sub, email, name, pic, first_site, last_site, created, last_seen, logins) VALUES (?1,?2,?3,?4,?5,?5,?6,?6,1)
      ON CONFLICT(sub) DO UPDATE SET email=?2, name=?3, pic=?4, last_site=?5, last_seen=?6, logins=logins+1`)
      .bind(c.sub, String(c.email).toLowerCase(), String(c.name || '').slice(0, 120), String(c.picture || '').slice(0, 400), site, now).run();
    const tok = await signed(env, { s: c.sub, exp: now + SESSION_DAYS * 86400 });
    return back(st, { t: tok, e: String(c.email).toLowerCase(), n: String(c.name || '').slice(0, 120), p: String(c.picture || '').slice(0, 400) });
  }

  if (url.pathname === '/u/me' || url.pathname === '/u/favs') {
    const s = await unsign(env, req.headers.get('X-RZ-User'));
    if (!s) return json({ error: 'signed out' }, 401, h);
    await usersTable(env);
    if (req.method === 'POST' && url.pathname === '/u/favs') {
      let b; try { b = JSON.parse(await req.text()); } catch (e) { return json({ error: 'bad json' }, 400, h); }
      const favs = (Array.isArray(b.favs) ? b.favs : []).filter(x => typeof x === 'string' && /^\/[\w\-\/%.]{0,100}$/.test(x)).slice(0, 60);
      await env.DB.prepare('UPDATE users SET favs=?2, last_seen=?3 WHERE sub=?1').bind(s.s, JSON.stringify(favs), Math.floor(Date.now() / 1000)).run();
      return json({ ok: true, favs }, 200, h);
    }
    const u = await env.DB.prepare('SELECT email, name, pic, favs FROM users WHERE sub=?1').bind(s.s).first();
    if (!u) return json({ error: 'signed out' }, 401, h);
    return json({ email: u.email, name: u.name, pic: u.pic, favs: JSON.parse(u.favs || '[]') }, 200, { ...h, 'Cache-Control': 'no-store' });
  }
  return json({ error: 'not found' }, 404, h);
}

function back(st, data) {
  const o = st.o;
  const payload = JSON.stringify({ type: 'rz-auth', ok: !!data, ...(data || {}) }).replace(/</g, '\\u003c');
  const html = `<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>…</title>
<body style="background:#0C0E12;color:#E8E4DA;font:16px system-ui;display:flex;align-items:center;justify-content:center;height:90vh">✓
<script>var d=${payload},o=${JSON.stringify(o)};
try{if(window.opener&&!window.opener.closed){window.opener.postMessage(d,o);window.close()}}catch(e){}
setTimeout(function(){location.replace(o+'/#rzauth='+encodeURIComponent(d.ok?JSON.stringify({t:d.t,e:d.e,n:d.n,p:d.p}):'0'))},400);</script>`;
  return new Response(html, { headers: { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store', 'Referrer-Policy': 'no-referrer' } });
}

let _jwks = null, _jwksAt = 0;
async function verifyGoogle(env, tok, nonce) {
  try {
    const [hb, pb, sb] = String(tok || '').split('.');
    if (!sb) return null;
    const hd = JSON.parse(unb64u(hb)), c = JSON.parse(unb64u(pb));
    if (hd.alg !== 'RS256') return null;
    if (!_jwks || Date.now() - _jwksAt > 3600e3) { _jwks = (await (await fetch('https://www.googleapis.com/oauth2/v3/certs')).json()).keys; _jwksAt = Date.now(); }
    const jwk = _jwks.find(k => k.kid === hd.kid);
    if (!jwk) return null;
    const key = await crypto.subtle.importKey('jwk', jwk, { name: 'RSASSA-PKCS1-v1_5', hash: 'SHA-256' }, false, ['verify']);
    const sig = Uint8Array.from(atob(sb.replace(/-/g, '+').replace(/_/g, '/') + '==='.slice((sb.length + 3) % 4)), x => x.charCodeAt(0));
    if (!await crypto.subtle.verify('RSASSA-PKCS1-v1_5', key, sig, _enc.encode(hb + '.' + pb))) return null;
    const now = Date.now() / 1000;
    if (c.aud !== env.GOOGLE_CLIENT_ID || !['accounts.google.com', 'https://accounts.google.com'].includes(c.iss) || !(c.exp > now) || c.nonce !== nonce) return null;
    if (!c.email || c.email_verified === false) return null;
    return c;
  } catch (e) { return null; }
}
