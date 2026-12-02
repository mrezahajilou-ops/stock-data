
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
 * Secrets (Cloudflare dashboard, worker rz-events): GOOGLE_CLIENT_SECRET, AUTH_SECRET. Variable: GOOGLE_CLIENT_ID.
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
async function signed(env, obj) { const p = b64uStr(JSON.stringify(obj)); return p + '.' + await hmac(env.AUTH_SECRET, p); }
async function unsign(env, tok) {
  const [p, s] = String(tok || '').split('.');
  if (!p || !s || s !== await hmac(env.AUTH_SECRET, p)) return null;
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
  if (!env.AUTH_SECRET || !env.GOOGLE_CLIENT_SECRET || !env.GOOGLE_CLIENT_ID) return json({ error: 'sign-in not configured' }, 503, h);

  if (url.pathname === '/auth/start') {
    const o = url.searchParams.get('o') || '';
    if (!AUTH_SITES.includes(o)) return new Response('Unknown site', { status: 400 });
    const state = await signed(env, { o, n: crypto.randomUUID(), exp: Math.floor(Date.now() / 1000) + 900, p: url.searchParams.get('p') === '1' ? 1 : 0 });
    const g = new URL('https://accounts.google.com/o/oauth2/v2/auth');
    g.search = new URLSearchParams({ client_id: env.GOOGLE_CLIENT_ID, redirect_uri: AUTH_REDIRECT, response_type: 'code',
      scope: 'openid email profile', state, prompt: 'select_account', hl: url.searchParams.get('hl') || '' }).toString();
    return Response.redirect(g.toString(), 302);
  }

  if (url.pathname === '/auth/cb') {
    const st = await unsign(env, url.searchParams.get('state'));
    if (!st || !AUTH_SITES.includes(st.o)) return new Response('Sign-in expired, please try again.', { status: 400 });
    const code = url.searchParams.get('code');
    if (!code) return back(st, null);          // the visitor cancelled
    const r = await fetch('https://oauth2.googleapis.com/token', { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body: new URLSearchParams({ code, client_id: env.GOOGLE_CLIENT_ID, client_secret: env.GOOGLE_CLIENT_SECRET, redirect_uri: AUTH_REDIRECT, grant_type: 'authorization_code' }) });
    const t = await r.json().catch(() => ({}));
    if (!t.id_token) return back(st, null);
    // the id_token comes straight from Google's token endpoint over TLS, so its claims can be read without a signature check
    let c; try { c = JSON.parse(unb64u(t.id_token.split('.')[1])); } catch (e) { return back(st, null); }
    if (c.aud !== env.GOOGLE_CLIENT_ID || !c.email || c.email_verified === false) return back(st, null);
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
