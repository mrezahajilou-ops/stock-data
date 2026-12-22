/* ------------------------------------------------------------------------------------------------------------------
 * Paywall for Reza's stock sites (Dec 2026). sahamanaliz.com is NOT included (it has its own Stock Pro on Shopify).
 *
 * Rules (Reza, 2 Dec 2026): every visitor may open 12 pages a day for free, counted across the whole site. The home page
 * and the tools hub never count (the page script skips them). After 12, the page shows the paywall: monthly or yearly
 * plan, priced per site by purchasing power (table below; Reza approved it on 2 Dec 2026).
 *
 *   POST /pw/m        {u, p}       count this page (u: random browser id, p: path). Signed-in members are never counted.
 *                                  -> {on, paid, used, left, limit, over}
 *   GET  /pw/plans                 this site's prices                -> {on, cur, loc, m, y}
 *   POST /pw/checkout {plan, ok}   (X-RZ-User) Stripe Checkout for this site; ok = the visitor ticked the consent box
 *   POST /pw/confirm  {cs}         (X-RZ-User) after Stripe sends the buyer back: verify the session, store the membership
 *   GET  /pw/me                    (X-RZ-User) membership on this site -> {paid, plan, until, cancel}
 *   POST /pw/cancel   {undo}       (X-RZ-User) cancel at the end of the paid period (or undo that)
 *
 * The site is taken from the request's Origin header. Search engine crawlers are never counted.
 * Stripe: prices go into each Checkout session (price_data), so nothing has to be created in the Stripe dashboard.
 * Needs ONE worker secret, STRIPE_SECRET (a restricted key with write access to Checkout Sessions, Customers and
 * Subscriptions). Without it every site answers {on:false} and the paywall stays off.
 * No webhook: memberships are verified when the buyer comes back from Stripe, and the daily cron re-reads every
 * membership whose paid period is ending, so renewals, failed payments and cancellations are picked up.
 * Privacy: page counts keep the browser id and a salted hash of the IP address for two days, then they are deleted.
 * ------------------------------------------------------------------------------------------------------------------ */
const PW_LIMIT = 20;          // free pages a day per browser (12 until 22 Dec 2026)
const PW_IP_LIMIT = 60;       // per IP address a day (a household or office shares one): stops a private window from resetting the count
const PW_GRACE = 3 * 86400;   // a membership keeps working this long after the paid period ends (renewal or card retry in progress)

// amounts in Stripe's smallest unit (JPY, KRW and VND have none; IDR has two decimals)
const PW_SITES = {
  'stockanaliz.com':    { key: 'en', cur: 'usd', loc: 'en-US', m: 799,     y: 4700,     name: 'Stock Analiz' },
  'aktienadler.com':    { key: 'de', cur: 'eur', loc: 'de-DE', m: 799,     y: 4700,     name: 'Aktienadler' },
  'boursefaucon.com':   { key: 'fr', cur: 'eur', loc: 'fr-FR', m: 699,     y: 4200,     name: 'Bourse Faucon' },
  'kabutakajp.com':     { key: 'ja', cur: 'jpy', loc: 'ja-JP', m: 1000,    y: 6000,     name: '株タカ' },
  'jusikmae.com':       { key: 'ko', cur: 'krw', loc: 'ko-KR', m: 8900,    y: 53000,    name: '주식매' },
  'borsafalco.com':     { key: 'it', cur: 'eur', loc: 'it-IT', m: 599,     y: 3600,     name: 'Borsa Falco' },
  'saqrmarkets.com':    { key: 'ar', cur: 'usd', loc: 'ar',    m: 599,     y: 3500,     name: 'صقر' },
  'bolsacondor.com':    { key: 'es', cur: 'usd', loc: 'es',    m: 499,     y: 2900,     name: 'Bolsa Cóndor' },
  'bolsagaviao.com':    { key: 'pt', cur: 'brl', loc: 'pt-BR', m: 1990,    y: 11900,    name: 'Bolsa Gavião' },
  'borsakartal.com':    { key: 'tr', cur: 'try', loc: 'tr-TR', m: 9900,    y: 59000,    name: 'Borsa Kartal' },
  'sahamelang.com':     { key: 'id', cur: 'idr', loc: 'id-ID', m: 3900000, y: 22900000, name: 'Saham Elang' },
  'cophieudaibang.com': { key: 'vi', cur: 'vnd', loc: 'vi-VN', m: 59000,   y: 349000,   name: 'Cổ Phiếu Đại Bàng' },
};
const PW_ZERO_DEC = new Set(['jpy', 'krw', 'vnd']);
const PW_BOT = /bot|crawl|spider|slurp|bingpreview|mediapartners|adsbot|google-|googleother|yandex|baidu|duckduck|facebookexternalhit|embedly|quora link|outbrain|pinterest|semrush|ahrefs|lighthouse|pagespeed|chrome-lighthouse/i;

function pwSite(req) {
  let h = '';
  try { h = new URL(req.headers.get('Origin') || '').hostname.replace(/^www\./, ''); } catch (e) {}
  return PW_SITES[h] ? { host: h, ...PW_SITES[h] } : null;
}
function pwCors(req) {
  const s = pwSite(req), o = req.headers.get('Origin') || '';
  return { 'Access-Control-Allow-Origin': s ? o : 'null', 'Access-Control-Allow-Methods': 'GET,POST,OPTIONS',
    'Access-Control-Allow-Headers': 'Content-Type, X-RZ-User', 'Access-Control-Max-Age': '86400', 'Vary': 'Origin', 'Cache-Control': 'no-store' };
}
const pwDay = () => new Date().toISOString().slice(0, 10);   // the free pages reset at 00:00 UTC

let _pwReady = false;
async function pwTables(env) {
  if (_pwReady) return;
  await env.DB.batch([
    env.DB.prepare('CREATE TABLE IF NOT EXISTS pw_views (day TEXT, site TEXT, vid TEXT, path TEXT, PRIMARY KEY (day, site, vid, path))'),
    env.DB.prepare('CREATE TABLE IF NOT EXISTS pw_ip (day TEXT, site TEXT, ip TEXT, path TEXT, PRIMARY KEY (day, site, ip, path))'),
    env.DB.prepare(`CREATE TABLE IF NOT EXISTS pw_subs (sub TEXT, site TEXT, email TEXT, customer TEXT, subscription TEXT, plan TEXT,
      status TEXT, period_end INTEGER, cancel INTEGER DEFAULT 0, consent_ts INTEGER, created INTEGER, updated INTEGER, PRIMARY KEY (sub, site))`),
    env.DB.prepare('CREATE TABLE IF NOT EXISTS pw_consent (sub TEXT, site TEXT, plan TEXT, ts INTEGER)'),
  ]);
  _pwReady = true;
}

async function pwIpHash(req, env, day) {
  const ip = req.headers.get('CF-Connecting-IP') || '';
  if (!ip) return '';
  return (await hmac(await authKey(env), 'ip|' + day + '|' + ip)).slice(0, 22);   // salted with the day: cannot be linked across days
}

async function pwMember(env, sub, site) {
  if (!sub) return null;
  const r = await env.DB.prepare('SELECT plan, status, period_end, cancel FROM pw_subs WHERE sub=?1 AND site=?2').bind(sub, site.host).first();
  if (!r) return null;
  const now = Math.floor(Date.now() / 1000);
  const live = ['active', 'trialing', 'past_due'].includes(r.status) && r.period_end + PW_GRACE > now;
  return { paid: live, plan: r.plan, until: r.period_end, cancel: !!r.cancel, status: r.status };
}

// the site owner (contest.js C_ADMIN) is never walled: on 6 Dec 2026 the owner signed in and still got the paywall
async function pwIsAdmin(env, user) {
  if (!user) return false;
  await usersTable(env);
  const u = await env.DB.prepare('SELECT email FROM users WHERE sub=?1').bind(user.s).first();
  return !!(u && C_ADMIN.includes(String(u.email).toLowerCase()));
}
const PW_ADMIN = { paid: true, admin: true, plan: 'admin', until: 4102444800, cancel: false, status: 'admin' };

async function stripe(env, method, path, form) {
  const body = form ? new URLSearchParams(form).toString() : undefined;
  const r = await fetch('https://api.stripe.com/v1' + path, { method, body,
    headers: { 'Authorization': 'Bearer ' + env.STRIPE_SECRET, ...(body ? { 'Content-Type': 'application/x-www-form-urlencoded' } : {}) } });
  const j = await r.json();
  if (!r.ok) throw new Error('stripe ' + r.status + ': ' + ((j.error && j.error.message) || ''));
  return j;
}

// store what Stripe says about one subscription
async function pwSave(env, userSub, site, email, s, plan) {
  const now = Math.floor(Date.now() / 1000);
  const end = s.current_period_end || (s.items && s.items.data && s.items.data[0] && s.items.data[0].current_period_end) || 0;
  await env.DB.prepare(`INSERT INTO pw_subs (sub, site, email, customer, subscription, plan, status, period_end, cancel, created, updated)
      VALUES (?1,?2,?3,?4,?5,?6,?7,?8,?9,?10,?10)
      ON CONFLICT(sub, site) DO UPDATE SET email=?3, customer=?4, subscription=?5, plan=?6, status=?7, period_end=?8, cancel=?9, updated=?10`)
    .bind(userSub, site, email || '', String(s.customer || ''), s.id, plan || (s.metadata && s.metadata.plan) || '', s.status, end,
      s.cancel_at_period_end ? 1 : 0, now).run();
}

async function pwRoute(req, env, url, ctx) {
  const h = pwCors(req);
  if (req.method === 'OPTIONS') return new Response(null, { status: 204, headers: h });
  const site = pwSite(req);
  if (!site) return json({ on: false, error: 'unknown site' }, 400, h);
  const on = !!env.STRIPE_SECRET;
  await pwTables(env);
  const user = await unsign(env, req.headers.get('X-RZ-User'));   // events/auth.js
  const body = req.method === 'POST' ? await req.json().catch(() => ({})) : {};

  if (url.pathname === '/pw/plans') {
    return json({ on, cur: site.cur, loc: site.loc, m: site.m, y: site.y, zero: PW_ZERO_DEC.has(site.cur), limit: PW_LIMIT }, 200, h);
  }

  if (url.pathname === '/pw/m') {
    if (!on) return json({ on: false }, 200, h);
    if (PW_BOT.test(req.headers.get('User-Agent') || '')) return json({ on, bot: true, over: false }, 200, h);
    if (user) {
      if (await pwIsAdmin(env, user)) return json({ on, paid: true, admin: true, over: false }, 200, h);
      const m = await pwMember(env, user.s, site);
      if (m && m.paid) return json({ on, paid: true, over: false }, 200, h);
    }
    const vid = String(body.u || ''), path = String(body.p || '').slice(0, 300);
    if (!/^[a-z0-9]{8,40}$/.test(vid) || !path.startsWith('/')) return json({ error: 'bad request' }, 400, h);
    const day = pwDay(), ip = await pwIpHash(req, env, day);
    const w = [env.DB.prepare('INSERT OR IGNORE INTO pw_views (day, site, vid, path) VALUES (?1,?2,?3,?4)').bind(day, site.host, vid, path)];
    if (ip) w.push(env.DB.prepare('INSERT OR IGNORE INTO pw_ip (day, site, ip, path) VALUES (?1,?2,?3,?4)').bind(day, site.host, ip, path));
    w.push(env.DB.prepare('SELECT COUNT(*) n FROM pw_views WHERE day=?1 AND site=?2 AND vid=?3').bind(day, site.host, vid));
    if (ip) w.push(env.DB.prepare('SELECT COUNT(*) n FROM pw_ip WHERE day=?1 AND site=?2 AND ip=?3').bind(day, site.host, ip));
    const r = await env.DB.batch(w);
    const used = r[ip ? 2 : 1].results[0].n, ipUsed = ip ? r[3].results[0].n : 0;
    const over = used > PW_LIMIT || ipUsed > PW_IP_LIMIT;
    return json({ on, paid: false, used: Math.min(used, PW_LIMIT), left: Math.max(0, PW_LIMIT - used), limit: PW_LIMIT, over }, 200, h);
  }

  if (!user) return json({ error: 'signed out' }, 401, h);
  await usersTable(env);
  const u = await env.DB.prepare('SELECT email FROM users WHERE sub=?1').bind(user.s).first();
  const email = u ? u.email : '';

  if (url.pathname === '/pw/me') {
    if (C_ADMIN.includes(String(email).toLowerCase())) return json({ on, email, ...PW_ADMIN }, 200, h);
    const m = await pwMember(env, user.s, site);
    return json({ on, email, ...(m || { paid: false }) }, 200, h);
  }

  if (!on) return json({ error: 'payments are not switched on yet' }, 503, h);

  if (url.pathname === '/pw/checkout' && req.method === 'POST') {
    const plan = body.plan === 'y' ? 'y' : 'm';
    if (body.ok !== true) return json({ error: 'consent required' }, 400, h);
    const m = await pwMember(env, user.s, site);
    if (m && m.paid) return json({ error: 'already a member', paid: true }, 409, h);
    const now = Math.floor(Date.now() / 1000);
    await env.DB.prepare('INSERT INTO pw_consent (sub, site, plan, ts) VALUES (?1,?2,?3,?4)').bind(user.s, site.host, plan, now).run();
    const origin = 'https://' + site.host;
    const back = String(body.back || '/').startsWith('/') ? String(body.back || '/').slice(0, 300) : '/';
    const f = {
      'mode': 'subscription',
      'line_items[0][quantity]': '1',
      'line_items[0][price_data][currency]': site.cur,
      'line_items[0][price_data][unit_amount]': String(plan === 'y' ? site.y : site.m),
      'line_items[0][price_data][recurring][interval]': plan === 'y' ? 'year' : 'month',
      'line_items[0][price_data][product_data][name]': site.name,   // Stripe shows the billing period itself, in the buyer's language
      'client_reference_id': user.s,
      'metadata[site]': site.host, 'metadata[plan]': plan, 'metadata[user]': user.s,
      'subscription_data[metadata][site]': site.host, 'subscription_data[metadata][plan]': plan, 'subscription_data[metadata][user]': user.s,
      'locale': 'auto',
      'success_url': origin + '/subscription/?pw=ok&cs={CHECKOUT_SESSION_ID}&back=' + encodeURIComponent(back),
      'cancel_url': origin + back,
    };
    if (email) f['customer_email'] = email;
    const s = await stripe(env, 'POST', '/checkout/sessions', f);
    return json({ url: s.url }, 200, h);
  }

  if (url.pathname === '/pw/confirm' && req.method === 'POST') {
    const cs = String(body.cs || '');
    if (!/^cs_[A-Za-z0-9_]+$/.test(cs)) return json({ error: 'bad session' }, 400, h);
    const s = await stripe(env, 'GET', '/checkout/sessions/' + cs + '?expand[]=subscription');
    if (s.client_reference_id !== user.s || (s.metadata && s.metadata.site) !== site.host) return json({ error: 'not your purchase' }, 403, h);
    if (s.status !== 'complete' || !s.subscription) return json({ error: 'not paid', paid: false }, 402, h);
    await pwSave(env, user.s, site.host, email, s.subscription, s.metadata.plan);
    return json({ on, email, ...(await pwMember(env, user.s, site)) }, 200, h);
  }

  if (url.pathname === '/pw/cancel' && req.method === 'POST') {
    const r = await env.DB.prepare('SELECT subscription, plan FROM pw_subs WHERE sub=?1 AND site=?2').bind(user.s, site.host).first();
    if (!r) return json({ error: 'no membership' }, 404, h);
    const s = await stripe(env, 'POST', '/subscriptions/' + r.subscription, { cancel_at_period_end: body.undo ? 'false' : 'true' });
    await pwSave(env, user.s, site.host, email, s, r.plan);
    return json({ on, email, ...(await pwMember(env, user.s, site)) }, 200, h);
  }
  return json({ error: 'not found' }, 404, h);
}

// daily: forget old page counts; re-read memberships whose paid period ends within two days (or ended recently)
async function pwCron(env) {
  await pwTables(env);
  const keep = new Date(Date.now() - 2 * 86400e3).toISOString().slice(0, 10);
  await env.DB.batch([env.DB.prepare('DELETE FROM pw_views WHERE day < ?1').bind(keep), env.DB.prepare('DELETE FROM pw_ip WHERE day < ?1').bind(keep)]);
  if (!env.STRIPE_SECRET) return;
  const now = Math.floor(Date.now() / 1000);
  const due = (await env.DB.prepare(`SELECT sub, site, email, subscription, plan FROM pw_subs
      WHERE status NOT IN ('canceled','incomplete_expired') AND period_end < ?1 AND period_end > ?2 LIMIT 500`)
    .bind(now + 2 * 86400, now - 30 * 86400).all()).results || [];
  for (const r of due) {
    try { await pwSave(env, r.sub, r.site, r.email, await stripe(env, 'GET', '/subscriptions/' + r.subscription), r.plan); }
    catch (e) { /* try again tomorrow */ }
  }
}
