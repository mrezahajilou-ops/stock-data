/**
 * Portfolio contest (مسابقه‌ی پورتفو) — runs inside the rz-events worker, data in the same D1 database.
 *
 * Everyone starts with $10,000 of virtual cash and builds a portfolio of US stocks / ETFs. Orders are placed at the
 * market: a buy or sell is filled at the FIRST quote published after the order (quotes branch, every ~15 min in market
 * hours), so nobody can trade on a price they have already seen. Dividends are credited as cash on the ex-date and
 * splits change share counts (events from the contest-data branch). Returns are measured on daily snapshots.
 *
 * Identity: the shop theme signs the logged-in customer (id | email | pro | time) with HMAC-SHA256 (CONTEST_SECRET,
 * set as an encrypted variable on the worker and in the theme snippet rz-contest-token). Nothing else is trusted.
 *
 *   GET  /c/board?sort=total|cagr|y1|ytd|q|m&off=0      leaderboard (eligible = 3+ stock positions), cached 5 min
 *   GET  /c/me                       (auth) my profiles with positions, orders, trades
 *   POST /c/profile                  (auth) {name, strategy, accept}        one new profile per customer per 182 days
 *   POST /c/order                    (auth) {pid, side:'buy'|'sell', t, amount (buy, $) | qty (sell, shares|'all'), note}
 *   POST /c/cancel                   (auth) {pid, oid}
 *   GET  /c/p/:id                    public profile; holdings/trades only for the owner, the admin, or (from DETAIL_FROM)
 *                                    Stock Pro subscribers
 *   GET  /c/hist/:id                 daily values for the chart (same visibility as details)
 *   GET  /c/tickers                  tickers currently held (for the corporate-actions job)
 *   POST /c/admin                    (admin) {pid, status:'active'|'hidden'}
 */
const C_START = 10000;
const C_MAX_W = 0.70;              // a buy may not make one position more than 70% of the portfolio
const C_MIN_STOCKS = 3;            // needed to appear in the ranking
const C_NEW_EVERY = 182 * 86400;   // one new profile per customer every ~6 months
const C_DETAIL_FROM = Date.UTC(2027, 1, 1) / 1000;   // 1 Feb 2027: details open for Stock Pro
const C_CONTEST_START = '2027-01-01';
let C_RAW = 'https://raw.githubusercontent.com/mrezahajilou-ops/stock-data';   // RAW_BASE var overrides (local tests)
const C_ADMIN = ['mreza.hajilou@gmail.com'];
const C_TOKEN_TTL = 12 * 3600;

const C_SCHEMA = [
  `CREATE TABLE IF NOT EXISTS c_profiles (id INTEGER PRIMARY KEY AUTOINCREMENT, cid TEXT NOT NULL, email TEXT, name TEXT NOT NULL,
     strategy TEXT, created INTEGER NOT NULL, cash REAL NOT NULL, status TEXT NOT NULL DEFAULT 'active', last_trade INTEGER,
     house INTEGER NOT NULL DEFAULT 0)`,
  `CREATE INDEX IF NOT EXISTS c_prof_cid ON c_profiles (cid)`,
  `CREATE TABLE IF NOT EXISTS c_pos (pid INTEGER NOT NULL, t TEXT NOT NULL, qty REAL NOT NULL, cost REAL NOT NULL, PRIMARY KEY (pid, t))`,
  `CREATE TABLE IF NOT EXISTS c_orders (id INTEGER PRIMARY KEY AUTOINCREMENT, pid INTEGER NOT NULL, ts INTEGER NOT NULL, side TEXT NOT NULL,
     t TEXT NOT NULL, amount REAL, qty REAL, note TEXT, status TEXT NOT NULL DEFAULT 'pending', fill_ts INTEGER, price REAL,
     fill_qty REAL, fill_amt REAL, reason TEXT)`,
  `CREATE INDEX IF NOT EXISTS c_ord_pid ON c_orders (pid, ts)`,
  `CREATE INDEX IF NOT EXISTS c_ord_status ON c_orders (status)`,
  `CREATE TABLE IF NOT EXISTS c_cash (id INTEGER PRIMARY KEY AUTOINCREMENT, pid INTEGER NOT NULL, ts INTEGER NOT NULL, kind TEXT NOT NULL,
     t TEXT, amount REAL NOT NULL, note TEXT, ref TEXT, UNIQUE(pid, ref))`,
  `CREATE TABLE IF NOT EXISTS c_snap (pid INTEGER NOT NULL, d TEXT NOT NULL, v REAL NOT NULL, PRIMARY KEY (pid, d))`,
  `CREATE TABLE IF NOT EXISTS c_wins (period TEXT PRIMARY KEY, kind TEXT NOT NULL, pid INTEGER NOT NULL, ret REAL, decided INTEGER NOT NULL)`,
  `CREATE TABLE IF NOT EXISTS c_quotes (t TEXT PRIMARY KEY, p REAL NOT NULL, chg REAL, prev REAL, ts TEXT NOT NULL)`,
`CREATE TABLE IF NOT EXISTS c_hold (t TEXT PRIMARY KEY, ts INTEGER NOT NULL, note TEXT)`,
`CREATE TABLE IF NOT EXISTS c_corp (t TEXT NOT NULL, type TEXT NOT NULL, d TEXT NOT NULL, v REAL NOT NULL, PRIMARY KEY (t, type, d))`,
`CREATE TABLE IF NOT EXISTS c_corpchk (t TEXT PRIMARY KEY, ts INTEGER NOT NULL)`,
`CREATE TABLE IF NOT EXISTS c_kv (k TEXT PRIMARY KEY, v TEXT NOT NULL, ts INTEGER NOT NULL)`,
];
/* migrations for tables created by an earlier version */
const C_MIGRATE = ['ALTER TABLE c_profiles ADD COLUMN house INTEGER NOT NULL DEFAULT 0',
  'ALTER TABLE c_profiles ADD COLUMN spy0 REAL', 'ALTER TABLE c_snap ADD COLUMN n INTEGER',
  "ALTER TABLE c_profiles ADD COLUMN site TEXT NOT NULL DEFAULT 'fa'"];

/* ---------- helpers ---------- */
const cq = async (env, sql, ...a) => (await env.DB.prepare(sql).bind(...a).all()).results || [];
const c1 = async (env, sql, ...a) => (await env.DB.prepare(sql).bind(...a).first()) || null;
const cnow = () => Math.floor(Date.now() / 1000);
const cday = (ts) => new Date(ts * 1000).toISOString().slice(0, 10);
const cclean = (s, n) => String(s || '').replace(/[\u0000-\u001f<>]/g, ' ').replace(/\s+/g, ' ').trim().slice(0, n);
let C_SCHEMA_OK = false;
let C_ENV = null;
async function cSchema(env) {
  C_ENV = env;
  if (env.RAW_BASE) C_RAW = env.RAW_BASE;
  if (C_SCHEMA_OK) return;
  await env.DB.batch(C_SCHEMA.map(s => env.DB.prepare(s)));
  for (const m of C_MIGRATE) { try { await env.DB.prepare(m).run(); } catch (e) { /* already there */ } }
  C_SCHEMA_OK = true;
}

async function cHmac(secret, msg) {
  const key = await crypto.subtle.importKey('raw', new TextEncoder().encode(secret), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  const sig = await crypto.subtle.sign('HMAC', key, new TextEncoder().encode(msg));
  return [...new Uint8Array(sig)].map(b => b.toString(16).padStart(2, '0')).join('');
}
/** token = "c|e|p|ts|sig", sig = hex HMAC-SHA256 of "c|e|p|ts"; built by the theme (Liquid hmac_sha256). */
async function cAuth(req, env) {
  // stockanaliz.com (English): a device key "uid.sig" made by POST /c/en/join; no email, no Shopify account
  const ek = (req.headers.get('X-SA-Key') || '').trim();
  if (ek && env.CONTEST_SECRET) {
    const [uid, sig] = ek.split('.');
    if (!/^[a-f0-9]{24}$/.test(uid || '') || !/^[0-9a-f]{64}$/.test(sig || '')) return null;
    // borsakartal.com (Turkish) and bolsacondor.com (Spanish) use the same kind of key, signed for 'tr' / 'es'
    let st = '';
    for (const s of C_SITES) if (sig === await cHmac(env.CONTEST_SECRET, s + '|' + uid)) { st = s; break; }
    if (st)
      return { cid: st + '_' + uid, email: null, pro: true, admin: false, site: st };
    return null;
  }
  const hk = (req.headers.get('X-RZ-House') || '').trim();
  if (hk && env.HOUSE_KEY && hk.length >= 32 && hk === env.HOUSE_KEY) return { cid: 'house', email: C_ADMIN[0], pro: true, admin: true, house: true };
  const tok = (req.headers.get('X-RZ-Token') || '').trim();
  if (!tok || !env.CONTEST_SECRET) return null;
  const [c, e, p, ts, sig] = tok.split('|');
  if (!c || !/^\d+$/.test(c) || !/^\d+$/.test(ts || '') || !/^[0-9a-f]{64}$/.test(sig || '')) return null;
  if (Math.abs(cnow() - parseInt(ts, 10)) > C_TOKEN_TTL) return null;
  const want = await cHmac(env.CONTEST_SECRET, [c, e, p, ts].join('|'));
  if (want !== sig) return null;
  const email = String(e || '').toLowerCase();
  return { cid: c, email, pro: p === '1', admin: C_ADMIN.includes(email), site: 'fa' };
}

/* quotes: {t: [price, chg, prev, tradeTime]} cached 60 s; universe + ETF names cached 1 h */
async function cFetchJSON(url, ttl) {
  const cache = caches.default, key = new Request(url.split('?')[0] + '?cache=' + ttl);
  const hit = await cache.match(key);
  if (hit) return hit.json();
  const r = await fetch(url + (url.includes('?') ? '&' : '?') + 'v=' + Math.floor(Date.now() / (ttl * 1000)), { cf: { cacheTtl: 0 } });
  if (!r.ok) throw new Error('fetch ' + r.status + ' ' + url);
  const txt = await r.text();
  await cache.put(key, new Response(txt, { headers: { 'Content-Type': 'application/json', 'Cache-Control': 'max-age=' + ttl } }));
  return JSON.parse(txt);
}
// quotes = GitHub file (whole market, can lag) overlaid with the contest's own live quotes (c_quotes, refreshed every 5 min by cron)
const cQuotes = async (fill) => {
  let q = null, kvq = false;
  // whole-market quotes refreshed by the worker itself (GitHub runners are blocked by Nasdaq); the GitHub file is the fallback
  // (not for fills: the screener has no trade times, so a fill could use a price from before the order)
  if (C_ENV && !fill) { try { const kv = await C_ENV.DB.prepare("SELECT v, ts FROM c_kv WHERE k='quotes'").first(); if (kv && cnow() - kv.ts < 6 * 3600) { q = JSON.parse(kv.v).q; kvq = true; } } catch (e) {} }
  if (!q) q = await cFetchJSON(C_RAW + '/quotes/quotes.json', 60).then(j => j.q || {});
  if (!C_ENV) return q;
  try {
    for (const r of (await C_ENV.DB.prepare('SELECT t, p, chg, prev, ts FROM c_quotes').all()).results || []) {
      const f = q[r.t], ft = f && f[3] ? Date.parse(f[3]) : 0;
      if (kvq ? (!f || Date.now() - Date.parse(r.ts) < 30 * 60000) : !(ft >= Date.parse(r.ts))) q[r.t] = [r.p, r.chg, r.prev, r.ts];   // fresh last-trade quotes of held tickers win
    }
    // a ticker on hold (price jump that looks like an unprocessed split) keeps its last contest price
    for (const r of (await C_ENV.DB.prepare('SELECT q.t, q.p, q.chg, q.prev, q.ts FROM c_hold h JOIN c_quotes q ON q.t=h.t').all()).results || []) q[r.t] = [r.p, r.chg, r.prev, r.ts];
  } catch (e) { /* table not ready */ }
  return q;
};
const cUniverse = () => cFetchJSON(C_RAW + '/contest-data/universe.json', 3600);
const cCorp = () => cFetchJSON(C_RAW + '/contest-data/corp.json', 3600).catch(() => ({ events: [] }));
const cQtime = (q) => { const t = q && q[3] ? Date.parse(q[3]) : NaN; return isNaN(t) ? null : Math.floor(t / 1000); };

// a last price more than 3x / less than 0.25x its own previous close is treated as a bad tick and ignored
const cSaneQuote = (p, prev) => !(prev > 0) || (p / prev <= 3 && p / prev >= 0.25);
// trade time outside the regular session (ET clock in the quote's own timestamp): pre-market / after-hours prints are thin
// and can be far from the official close (2026-11-13: NOW 148 after hours vs 102.25 close, shown all weekend), so the
// displayed market quotes never take them
const cOffHours = (ts) => { const hm = String(ts || '').slice(11, 16); return hm > '16:05' || hm < '09:30'; };
async function cLive(tickers) {
  // live last-sale price from Nasdaq's watchlist API (same source as quotes.py), 20 symbols per call
  const out = {}, T = [...new Set(tickers)].slice(0, 400);
  const nm = (x) => { const v = parseFloat(String(x == null ? '' : x).replace(/[$,%+]/g, '')); return isNaN(v) ? null : v; };
  let etf = {};
  try { etf = (await cUniverse()).etf || {}; } catch (e) {}
  const H = { 'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36',
    'Accept': 'application/json, text/plain, */*', 'Origin': 'https://www.nasdaq.com', 'Referer': 'https://www.nasdaq.com/' };
  for (let i = 0; i < T.length; i += 20) {
    const qs = T.slice(i, i + 20).map(t => 'symbol=' + encodeURIComponent(t.replace('-', '.').toLowerCase() + (etf[t] ? '|etf' : '|stocks'))).join('&');
    try {
      const r = await fetch('https://api.nasdaq.com/api/quote/watchlist?' + qs, { headers: H });
      if (!r.ok) continue;
      for (const d of ((await r.json()).data || [])) {
        const t = String(d.symbol || '').toUpperCase().replace('.', '-'), p = parseFloat(String(d.lastSalePrice || '').replace(/[$,]/g, ''));
        const ts = d.lastTradeTimestampDateTime || d.lastTradeTimestamp;
        const prev = nm(d.previousClosePrice);
        // bad print guard: Nasdaq occasionally returns an erroneous last sale (e.g. KLAC 1804.32 vs a 161 close, "+1020%").
        // Splits do not trip this: on the split day the previous close is already split-adjusted.
        if (t && p > 0 && ts && !isNaN(Date.parse(ts)) && cSaneQuote(p, prev)) out[t] = [p, nm(d.percentageChange), prev, ts];
      }
    } catch (e) { /* keep the file quote */ }
  }
  return out;
}
async function cPositions(env, pid) { return cq(env, 'SELECT t, qty, cost FROM c_pos WHERE pid=?1 AND qty>0.0000001 ORDER BY t', pid); }
function cValue(prof, pos, Q) {
  let v = prof.cash;
  for (const p of pos) { const q = Q[p.t]; v += p.qty * (q ? q[0] : p.cost / p.qty); }
  return v;
}

/* ---------- order validation + fills ---------- */
async function cPlace(env, me, b) {
  const pid = parseInt(b.pid, 10);
  const prof = await c1(env, 'SELECT * FROM c_profiles WHERE id=?1 AND (cid=?2 OR (house=1 AND ?3=1))', pid, me.cid, me.admin ? 1 : 0);
  if (!prof) return [403, { error: 'پروفایل پیدا نشد' }];
  if (prof.status !== 'active') return [403, { error: 'این پروفایل غیرفعاله' }];
  const side = b.side === 'sell' ? 'sell' : b.side === 'buy' ? 'buy' : null;
  const t = String(b.t || '').toUpperCase().trim();
  if (!side || !/^[A-Z][A-Z0-9.\-]{0,8}$/.test(t)) return [400, { error: 'سفارش نامعتبر' }];
  const note = cclean(b.note, 500);
  const today = await c1(env, 'SELECT COUNT(*) n FROM c_orders WHERE pid=?1 AND ts>?2', pid, cnow() - 86400);
  if (today && today.n >= 40) return [429, { error: 'حداکثر ۴۰ سفارش در ۲۴ ساعت' }];
  const [Q, U] = await Promise.all([cQuotes(), cUniverse()]);
  const q = Q[t];
  if (!q) return [400, { error: 'قیمت این نماد در دسترس نیست' }];
  if (await c1(env, 'SELECT t FROM c_hold WHERE t=?1', t)) return [400, { error: 'معامله‌ی این نماد موقتاً متوقفه (تغییر غیرعادی قیمت، احتمالاً اسپلیت). کمی بعد دوباره امتحان کن.' }];
  const pos = await cPositions(env, pid);
  const pend = await cq(env, "SELECT side, t, amount, qty FROM c_orders WHERE pid=?1 AND status IN ('pending','filling')", pid);
  if (pend.length >= 20) return [429, { error: 'حداکثر ۲۰ سفارش باز' }];
  if (side === 'buy') {
    if (!(U.t || []).includes(t)) return [400, { error: 'این نماد در مسابقه مجاز نیست (سهام آمریکا با ارزش بازار بالای ۱ میلیارد دلار و قیمت بالای ۵ دلار، یا ETFهای فهرست)' }];
    const amount = Math.round(Number(b.amount) * 100) / 100;
    if (!(amount >= 10)) return [400, { error: 'حداقل مبلغ خرید ۱۰ دلاره' }];
    const reserved = pend.filter(o => o.side === 'buy').reduce((s, o) => s + o.amount, 0);
    if (amount > prof.cash - reserved + 0.005) return [400, { error: 'نقد کافی نداری', cash: prof.cash - reserved }];
    const total = cValue(prof, pos, Q);
    const cur = (pos.find(p => p.t === t) || { qty: 0 }).qty * q[0] + pend.filter(o => o.side === 'buy' && o.t === t).reduce((s, o) => s + o.amount, 0);
    if ((cur + amount) / total > C_MAX_W + 1e-9) return [400, { error: 'بعد از این خرید، این سهم بیش از ۷۰٪ پورتفو می‌شه', max: Math.max(0, C_MAX_W * total - cur) }];
    const r = await env.DB.prepare("INSERT INTO c_orders (pid, ts, side, t, amount, note) VALUES (?1, ?2, 'buy', ?3, ?4, ?5)").bind(pid, cnow(), t, amount, note).run();
    return [200, { ok: true, id: r.meta.last_row_id, est: q[0] }];
  }
  const held = (pos.find(p => p.t === t) || { qty: 0 }).qty - pend.filter(o => o.side === 'sell' && o.t === t).reduce((s, o) => s + (o.qty || 0), 0);
  let qty = b.qty === 'all' ? held : Math.floor(Number(b.qty) * 1e6) / 1e6;
  if (!(qty > 0) || qty > held + 1e-9) return [400, { error: 'تعداد بیشتر از سهم‌هایی که داری', held }];
  const r = await env.DB.prepare("INSERT INTO c_orders (pid, ts, side, t, qty, note) VALUES (?1, ?2, 'sell', ?3, ?4, ?5)").bind(pid, cnow(), t, Math.min(qty, held), note).run();
  return [200, { ok: true, id: r.meta.last_row_id, est: q[0] }];
}

/** Fill every pending order whose ticker has a quote newer than the order. Runs from cron and on /c/me. */
const cReg = (ts) => { const m = new Date(ts * 1000).toLocaleString('en-US', { timeZone: 'America/New_York', hourCycle: 'h23', weekday: 'short', hour: '2-digit', minute: '2-digit' }).match(/(\w+),? (\d\d):(\d\d)/); if (!m || /Sat|Sun/.test(m[1])) return false; const x = +m[2] * 60 + +m[3]; return x >= 570 && x < 960; };
async function cFill(env, onlyPid) {
  // an order claimed by a fill that died before committing goes back to the queue after 10 minutes
  await env.DB.prepare("UPDATE c_orders SET status='pending', fill_ts=NULL WHERE status='filling' AND fill_ts<?1").bind(cnow() - 600).run();
  const pend = onlyPid ? await cq(env, "SELECT * FROM c_orders WHERE status='pending' AND pid=?1 ORDER BY ts", onlyPid)
                       : await cq(env, "SELECT * FROM c_orders WHERE status='pending' ORDER BY ts LIMIT 500");
  if (!pend.length) return 0;
  const Q0 = await cQuotes(true);
  const hold = new Set((await cq(env, 'SELECT t FROM c_hold')).map(r => r.t));
  // the GitHub quotes file can lag by hours: fetch a live price for every ticker whose file quote is older than its order (+ SPY for the benchmark)
  const stale = [...new Set(pend.filter(o => { const t = cQtime(Q0[o.t]); return !hold.has(o.t) && (!t || t <= o.ts); }).map(o => o.t))];
  const Q = stale.length ? Object.assign({}, Q0, await cLive(stale.concat(['SPY']))) : Q0;
  let n = 0;
  for (const o of pend) {
    if (hold.has(o.t)) continue;                                     // wait until the split is processed
    const q = Q[o.t], qt = cQtime(q);
    // no newer trade yet, an absurd tick, or a big jump printed outside regular hours (pre/after-market prints can be bogus:
    // CCEP 164.60 at 4 am ET on 2026-11-11, real price 116): those wait for the regular session
    if (!q || !qt || qt <= o.ts || (q[1] != null && Math.abs(q[1]) >= 90) || (q[1] != null && Math.abs(q[1]) >= 20 && !cReg(qt))) {
      if (cnow() - o.ts > 6 * 86400) await env.DB.prepare("UPDATE c_orders SET status='rejected', reason='no price for 6 days' WHERE id=?1 AND status='pending'").bind(o.id).run();
      continue;
    }
    // claim the order: the 5-minute cron and a visitor's request can reach the same order at the same moment
    // (2026-11-10: a sell was credited twice). Every write below is also guarded inside one transaction.
    const ts = cnow();
    if (!(await env.DB.prepare("UPDATE c_orders SET status='filling', fill_ts=?2 WHERE id=?1 AND status='pending'").bind(o.id, ts).run()).meta.changes) continue;
    const price = q[0];
    const prof = await c1(env, 'SELECT * FROM c_profiles WHERE id=?1', o.pid);
    const pos = await c1(env, 'SELECT qty, cost FROM c_pos WHERE pid=?1 AND t=?2', o.pid, o.t) || { qty: 0, cost: 0 };
    const done = "EXISTS (SELECT 1 FROM c_orders WHERE id=?9 AND status='filled' AND fill_ts=?8)";
    let stmts = null;
    if (!prof) { await env.DB.prepare("UPDATE c_orders SET status='rejected', reason='profile' WHERE id=?1").bind(o.id).run(); continue; }
    if (o.side === 'buy') {
      // re-check cash and the 70% cap at the fill price; shrink the order if the price moved against it
      const all = await cPositions(env, o.pid);
      const total = cValue(prof, all, Q);
      const room = Math.max(0, C_MAX_W * total - pos.qty * price);
      const amt = Math.floor(Math.min(o.amount, prof.cash, room) * 100) / 100;
      if (amt < 1) { await env.DB.prepare("UPDATE c_orders SET status='rejected', reason=?2 WHERE id=?1").bind(o.id, amt <= 0 && room <= 0 ? '70% cap' : 'cash').run(); continue; }
      const qty = amt / price;
      stmts = [
        env.DB.prepare("UPDATE c_orders SET status='filled', price=?3, fill_qty=?4, fill_amt=?5 WHERE id=?9 AND status='filling' AND fill_ts=?8 AND (SELECT cash FROM c_profiles WHERE id=?1) >= ?5 - 0.005")
          .bind(o.pid, null, price, qty, amt, null, null, ts, o.id),
        // S&P 500 benchmark starts at the portfolio's first fill (not at profile creation)
        ...(Q.SPY && Q.SPY[0] > 0 ? [env.DB.prepare('UPDATE c_profiles SET spy0=?2 WHERE id=?1 AND last_trade IS NULL AND ' + done).bind(o.pid, Q.SPY[0], null, null, null, null, null, ts, o.id)] : []),
        env.DB.prepare('UPDATE c_profiles SET cash=cash-?2, last_trade=?8 WHERE id=?1 AND ' + done).bind(o.pid, amt, null, null, null, null, null, ts, o.id),
        env.DB.prepare('INSERT INTO c_pos (pid, t, qty, cost) SELECT ?1, ?2, ?3, ?4 WHERE ' + done + ' ON CONFLICT(pid, t) DO UPDATE SET qty=qty+?3, cost=cost+?4')
          .bind(o.pid, o.t, qty, amt, null, null, null, ts, o.id),
      ];
    } else {
      const qty = Math.min(o.qty, pos.qty);
      if (!(qty > 0)) { await env.DB.prepare("UPDATE c_orders SET status='rejected', reason='no shares' WHERE id=?1").bind(o.id).run(); continue; }
      const amt = qty * price;
      stmts = [
        env.DB.prepare("UPDATE c_orders SET status='filled', price=?3, fill_qty=?4, fill_amt=?5 WHERE id=?9 AND status='filling' AND fill_ts=?8 AND (SELECT qty FROM c_pos WHERE pid=?1 AND t=?2) >= ?4 - 1e-9")
          .bind(o.pid, o.t, price, qty, amt, null, null, ts, o.id),
        env.DB.prepare('UPDATE c_pos SET cost=cost*(qty-?3)/qty, qty=qty-?3 WHERE pid=?1 AND t=?2 AND ' + done).bind(o.pid, o.t, qty, null, null, null, null, ts, o.id),
        env.DB.prepare('DELETE FROM c_pos WHERE pid=?1 AND t=?2 AND qty<=1e-7').bind(o.pid, o.t),
        env.DB.prepare('UPDATE c_profiles SET cash=cash+?5, last_trade=?8 WHERE id=?1 AND ' + done).bind(o.pid, null, null, null, amt, null, null, ts, o.id),
      ];
    }
    await env.DB.batch(stmts);
    const st = await c1(env, 'SELECT status FROM c_orders WHERE id=?1', o.id);
    if (st && st.status === 'filled') n++;
    else await env.DB.prepare("UPDATE c_orders SET status='pending', fill_ts=NULL WHERE id=?1 AND status='filling'").bind(o.id).run();   // cash/shares moved meanwhile: retry
  }
  return n;
}

/* ---------- dividends and splits (contest-data/corp.json: [{t, type:'div'|'split', d:'YYYY-MM-DD', v}]) ---------- */
// dividends + splits straight from Nasdaq (GitHub runners get 403/429 from Nasdaq and Yahoo): 8 held tickers per cron run,
// each ticker re-checked every 20 h; the split calendar once a day
async function cCorpFetch(env) {
  const now = cnow(), since = cday(now - 21 * 86400);
  const mdy = (s) => { const m = String(s || '').match(/^(\d{2})\/(\d{2})\/(\d{4})$/); return m ? `${m[3]}-${m[1]}-${m[2]}` : null; };
  const H = { 'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36',
    'Accept': 'application/json, text/plain, */*', 'Origin': 'https://www.nasdaq.com', 'Referer': 'https://www.nasdaq.com/' };
  const ins = (t, type, d, v) => env.DB.prepare('INSERT OR IGNORE INTO c_corp (t, type, d, v) VALUES (?1, ?2, ?3, ?4)').bind(t, type, d, v);
  let etf = {};
  try { etf = (await cUniverse()).etf || {}; } catch (e) {}
  const due = await cq(env, `SELECT p.t FROM (SELECT DISTINCT t FROM c_pos WHERE qty>0) p LEFT JOIN c_corpchk c ON c.t=p.t
                             WHERE c.ts IS NULL OR c.ts<?1 ORDER BY COALESCE(c.ts, 0) LIMIT 5`, now - 20 * 3600);
  for (const { t } of due) {
    try {
      const r = await fetch(`https://api.nasdaq.com/api/quote/${encodeURIComponent(t.replace('-', '.'))}/dividends?assetclass=${etf[t] ? 'etf' : 'stocks'}`, { headers: H });
      if (!r.ok) continue;
      const rows = ((((await r.json()) || {}).data || {}).dividends || {}).rows || [];
      const st = [];
      for (const x of rows) {
        const d = mdy(x.exOrEffDate), v = parseFloat(String(x.amount || '').replace(/[$,]/g, ''));
        if (d && d >= since && v > 0 && !/stock/i.test(String(x.type || ''))) st.push(ins(t, 'div', d, v));
      }
      st.push(env.DB.prepare('INSERT INTO c_corpchk (t, ts) VALUES (?1, ?2) ON CONFLICT(t) DO UPDATE SET ts=?2').bind(t, now));
      await env.DB.batch(st);
    } catch (e) { /* try again next run */ }
  }
  const sc = await c1(env, "SELECT ts FROM c_corpchk WHERE t='*SPLITS*'");
  if (!sc || sc.ts < now - 20 * 3600) {
    try {
      const r = await fetch('https://api.nasdaq.com/api/calendar/splits', { headers: H });
      if (r.ok) {
        const held = new Set((await cq(env, 'SELECT DISTINCT t FROM c_pos WHERE qty>0')).map(x => x.t));
        const st = [];
        for (const x of ((((await r.json()) || {}).data || {}).rows || [])) {
          const t = String(x.symbol || '').toUpperCase().replace('.', '-'), d = mdy(x.executionDate);
          const m = String(x.ratio || '').match(/([\d.]+)\s*:\s*([\d.]+)/);
          if (held.has(t) && d && d >= since && m && +m[1] > 0 && +m[2] > 0 && +m[1] !== +m[2]) st.push(ins(t, 'split', d, +m[1] / +m[2]));
        }
        st.push(env.DB.prepare("INSERT INTO c_corpchk (t, ts) VALUES ('*SPLITS*', ?1) ON CONFLICT(t) DO UPDATE SET ts=?1").bind(now));
        await env.DB.batch(st);
      }
    } catch (e) { /* next run */ }
  }
}
async function cCorpApply(env) {
  const seen = new Set(), events = [];
  for (const ev of ((await cCorp()).events || []).concat(await cq(env, 'SELECT t, type, d, v FROM c_corp WHERE d>=?1', cday(cnow() - 30 * 86400)))) {
    const k = ev && ev.t + ':' + ev.type + ':' + ev.d;
    if (ev && !seen.has(k)) { seen.add(k); events.push(ev); }
  }
  let n = 0;
  for (const ev of events || []) {
    if (!ev || !ev.t || !ev.d || !(ev.v > 0)) continue;
    const exTs = Date.parse(ev.d + 'T13:30:00Z') / 1000;           // market open on the ex-date
    if (exTs > cnow()) continue;
    const holders = await cq(env, 'SELECT pid, qty FROM c_pos WHERE t=?1 AND qty>0', ev.t);
    for (const h of holders) {
      // shares held before the ex-date = now minus what was bought since, plus what was sold since
      const since = await c1(env, `SELECT COALESCE(SUM(CASE WHEN side='buy' THEN fill_qty ELSE -fill_qty END),0) net FROM c_orders
                                   WHERE pid=?1 AND t=?2 AND status='filled' AND fill_ts>=?3`, h.pid, ev.t, exTs);
      const before = h.qty - (since ? since.net : 0);
      if (!(before > 1e-7)) continue;
      const ref = ev.type + ':' + ev.t + ':' + ev.d;
      if (ev.type === 'div') {
        const amt = Math.round(before * ev.v * 100) / 100;
        if (amt <= 0) continue;
        // credit + record in one transaction; the credit only happens while the record does not exist yet
        await env.DB.batch([
          env.DB.prepare('UPDATE c_profiles SET cash=cash+?2 WHERE id=?1 AND NOT EXISTS (SELECT 1 FROM c_cash WHERE pid=?1 AND ref=?3)').bind(h.pid, amt, ref),
          env.DB.prepare("INSERT OR IGNORE INTO c_cash (pid, ts, kind, t, amount, note, ref) VALUES (?1, ?2, 'div', ?3, ?4, ?5, ?6)")
            .bind(h.pid, cnow(), ev.t, amt, ev.v + ' per share × ' + before.toFixed(4), ref)]);
        n++;
      } else if (ev.type === 'split') {
        // only shares held before the ex-date are split; shares bought after it were already bought at the new price
        await env.DB.batch([
          env.DB.prepare('UPDATE c_pos SET qty=qty+?3 WHERE pid=?1 AND t=?2 AND NOT EXISTS (SELECT 1 FROM c_cash WHERE pid=?1 AND ref=?4)').bind(h.pid, ev.t, before * (ev.v - 1), ref),
          env.DB.prepare("UPDATE c_orders SET qty=qty*?3 WHERE pid=?1 AND t=?2 AND side='sell' AND status='pending' AND ts<?4 AND NOT EXISTS (SELECT 1 FROM c_cash WHERE pid=?1 AND ref=?5)").bind(h.pid, ev.t, ev.v, exTs, ref),
          env.DB.prepare("INSERT OR IGNORE INTO c_cash (pid, ts, kind, t, amount, note, ref) VALUES (?1, ?2, 'split', ?3, 0, ?4, ?5)")
            .bind(h.pid, cnow(), ev.t, 'split ' + ev.v, ref)]);
        n++;
      }
    }
  }
  // a processed split releases its hold; the next refresh starts a fresh price series
  for (const ev of events || []) if (ev && ev.type === 'split' && Date.parse(ev.d + 'T13:30:00Z') / 1000 <= cnow())
    await env.DB.batch([env.DB.prepare('DELETE FROM c_quotes WHERE t=?1 AND t IN (SELECT t FROM c_hold)').bind(ev.t), env.DB.prepare('DELETE FROM c_hold WHERE t=?1').bind(ev.t)]);
  return n;
}

/* ---------- snapshots + returns ---------- */
async function cSnapshot(env) {
  const Q = await cQuotes();
  const profs = await cq(env, "SELECT * FROM c_profiles WHERE status!='removed'");
  const d = cday(cnow()), stmts = [];
  for (const p of profs) {
    const pos = await cPositions(env, p.id);
    stmts.push(env.DB.prepare('INSERT INTO c_snap (pid, d, v, n) VALUES (?1, ?2, ?3, ?4) ON CONFLICT(pid, d) DO UPDATE SET v=?3, n=?4').bind(p.id, d, Math.round(cValue(p, pos, Q) * 100) / 100, pos.length));
  }
  if (Q.SPY) stmts.push(env.DB.prepare('INSERT INTO c_snap (pid, d, v) VALUES (0, ?1, ?2) ON CONFLICT(pid, d) DO UPDATE SET v=?2').bind(d, Q.SPY[0]));
  for (let i = 0; i < stmts.length; i += 50) await env.DB.batch(stmts.slice(i, i + 50));
  return stmts.length;
}
function cPeriodStart(kind, now) {
  const d = new Date(now * 1000), y = d.getUTCFullYear(), m = d.getUTCMonth();
  if (kind === 'ytd') return `${y}-01-01`;
  if (kind === 'q') return `${y}-${String(Math.floor(m / 3) * 3 + 1).padStart(2, '0')}-01`;
  if (kind === 'm') return `${y}-${String(m + 1).padStart(2, '0')}-01`;
  if (kind === 'y1') return cday(now - 365 * 86400);
  return null;
}

async function cBoard(env, site) {
  const Q = await cQuotes();
  const profs = await cq(env, "SELECT id, name, strategy, created, cash, last_trade, house, spy0 FROM c_profiles WHERE status='active' AND site=?1", C_SITES.includes(site) ? site : 'fa');
  const posAll = await cq(env, 'SELECT pid, t, qty, cost FROM c_pos WHERE qty>0.0000001');
  const trades = await cq(env, "SELECT pid, COUNT(*) n FROM c_orders WHERE status='filled' GROUP BY pid");
  const tn = Object.fromEntries(trades.map(r => [r.pid, r.n]));
  const wins = await cq(env, 'SELECT w.period, w.kind, w.pid, w.ret, p.name FROM c_wins w JOIN c_profiles p ON p.id=w.pid ORDER BY w.period DESC');
  const now = cnow(), starts = {};
  for (const k of ['ytd', 'q', 'm', 'y1']) starts[k] = cPeriodStart(k, now);
  // value at the start of each period = last snapshot before that day (or $10,000 if the profile is younger)
  const base = {};
  for (const k of Object.keys(starts)) {
    const rows = await cq(env, `SELECT s.pid, s.v FROM c_snap s JOIN (SELECT pid, MAX(d) d FROM c_snap WHERE d<?1 GROUP BY pid) x ON x.pid=s.pid AND x.d=s.d`, starts[k]);
    base[k] = Object.fromEntries(rows.map(r => [r.pid, r.v]));
  }
  const out = profs.map(p => {
    const pos = posAll.filter(x => x.pid === p.id);
    const v = cValue(p, pos, Q), days = Math.max(1, (now - p.created) / 86400);
    const r = { id: p.id, house: !!p.house, name: p.name, strategy: p.strategy, created: cday(p.created), value: Math.round(v * 100) / 100,
      n_pos: pos.length, n_trades: tn[p.id] || 0, total: v / C_START - 1,
      cagr: days >= 365 ? Math.pow(v / C_START, 365 / days) - 1 : null, last_trade: p.last_trade ? cday(p.last_trade) : null };
    for (const k of Object.keys(starts)) { const b = base[k][p.id] || C_START; r[k] = v / b - 1; }
    r.stars = wins.filter(w => w.pid === p.id && w.kind === 'q').length;
    r.crowns = wins.filter(w => w.pid === p.id && w.kind === 'y').length;
    if (p.spy0 && Q.SPY) r.vs_spy = (v / C_START) / (Q.SPY[0] / p.spy0) - 1;
    r.eligible = pos.length >= C_MIN_STOCKS;
    // prize eligibility: the yearly prize only for profiles created before 1 Jan of that year,
    // a quarterly prize only for profiles created before that quarter started
    r.prize_y = !p.house && r.eligible && r.created < starts.ytd;
    r.prize_q = !p.house && r.eligible && r.created < starts.q;
    return r;
  });
  return { as_of: new Date().toISOString().slice(0, 16) + 'Z', contest_start: C_CONTEST_START, starts, rows: out,
    winners: wins.map(w => ({ period: w.period, kind: w.kind, id: w.pid, name: w.name, ret: w.ret })) };
}

/* ---------- visibility ---------- */
function cCanSee(me, prof) {
  if (prof.site && prof.site !== 'fa') return true;
  if (me && (me.admin || me.cid === prof.cid)) return true;
    return !!(me && me.pro && cnow() >= C_DETAIL_FROM);
}
async function cDetail(env, prof, Q) {
  const pos = await cPositions(env, prof.id);
  const orders = await cq(env, "SELECT id, ts, side, t, amount, qty, note, CASE status WHEN 'filling' THEN 'pending' ELSE status END status, fill_ts, price, fill_qty, fill_amt, reason FROM c_orders WHERE pid=?1 ORDER BY ts DESC LIMIT 300", prof.id);
  const cash = await cq(env, "SELECT ts, kind, t, amount, note FROM c_cash WHERE pid=?1 ORDER BY ts DESC LIMIT 200", prof.id);
  return { cash: prof.cash, positions: pos.map(p => ({ t: p.t, qty: p.qty, cost: p.cost, px: Q[p.t] ? Q[p.t][0] : null, chg: Q[p.t] ? Q[p.t][1] : null })), orders, income: cash };
}

/* ---------- nightly audit (read-only; result in c_kv 'audit', served at GET /c/audit for the GitHub watchdog) ----------
   Public output = profile ids, issue codes and numbers. Never tickers or holdings (they stay private until C_DETAIL_FROM).
   Cash ledger:  cash = 10,000 - filled buys + filled sells + dividends/fixes (c_cash).
   Share ledger: qty  = filled buys - filled sells (tickers with a split are skipped: a split changes qty without a trade).
   Differences that already existed when the audit started (manual corrections before fixes were logged) are kept once
   as an accepted baseline in c_kv 'audit_base' and listed openly in the output; only new differences are issues. */
async function cAudit(env) {
  const now = cnow(), issues = [], add = (pid, code, fa) => issues.push({ pid, code, fa });
  const Q = await cQuotes();
  const profs = await cq(env, "SELECT id, cash, house FROM c_profiles WHERE status!='removed'");
  const fills = await cq(env, "SELECT pid, t, side, SUM(fill_amt) amt, SUM(fill_qty) q, MAX(fill_ts) last FROM c_orders WHERE status='filled' GROUP BY pid, t, side");
  const income = await cq(env, "SELECT pid, SUM(amount) a FROM c_cash GROUP BY pid");
  const splits = new Set((await cq(env, "SELECT pid, t FROM c_cash WHERE kind='split'")).map(r => r.pid + ':' + r.t));
  const posAll = await cq(env, 'SELECT pid, t, qty FROM c_pos WHERE qty>0.0000001');
  const baseRow = await c1(env, "SELECT v FROM c_kv WHERE k='audit_base'");
  const first = !baseRow, base = baseRow ? JSON.parse(baseRow.v) : {};
  const inc = Object.fromEntries(income.map(r => [r.pid, r.a || 0]));
  const fmt = (x) => (Math.round(x * 100) / 100).toLocaleString('en-US');
  for (const p of profs) {
    const F = fills.filter(f => f.pid === p.id);
    const want = C_START - F.filter(f => f.side === 'buy').reduce((s, f) => s + (f.amt || 0), 0)
                         + F.filter(f => f.side === 'sell').reduce((s, f) => s + (f.amt || 0), 0) + (inc[p.id] || 0);
    const diff = Math.round((p.cash - want) * 100) / 100, bk = 'cash:' + p.id;
    if (first && Math.abs(diff) > 0.05) base[bk] = diff;
    if (Math.abs(diff - (base[bk] || 0)) > 0.05) add(p.id, 'cash', `نقد پورتفوی ${p.id} با دفتر معاملات نمی‌خواند: ${fmt(p.cash)} دلار به‌جای ${fmt(want + (base[bk] || 0))}`);
    if (p.cash < -0.01) add(p.id, 'neg_cash', `نقد پورتفوی ${p.id} منفی است: ${fmt(p.cash)} دلار`);
    const pos = posAll.filter(x => x.pid === p.id), tick = new Set([...pos.map(x => x.t), ...F.map(f => f.t)]);
    let k = 0;
    for (const t of tick) {
      k++;
      if (splits.has(p.id + ':' + t)) continue;
      const b = F.find(f => f.t === t && f.side === 'buy'), s = F.find(f => f.t === t && f.side === 'sell');
      const wq = ((b && b.q) || 0) - ((s && s.q) || 0), hq = (pos.find(x => x.t === t) || { qty: 0 }).qty;
      const d = hq - wq, qk = 'qty:' + p.id + ':' + t;
      if (first && Math.abs(d) > 1e-4) base[qk] = d;
      if (Math.abs(d - (base[qk] || 0)) > 1e-4) add(p.id, 'qty', `تعداد سهم شماره‌ی ${k} پورتفوی ${p.id} با دفتر معاملات نمی‌خواند (اختلاف ${d.toFixed(4)})`);
    }
    // 70% rule: only a fresh breach (a buy of that position in the last 26 h) can be a bug; later drift from price moves is allowed
    const total = p.cash + pos.reduce((v, x) => v + (Q[x.t] ? x.qty * Q[x.t][0] : 0), 0);
    for (const x of pos) {
      const q = Q[x.t], b = F.find(f => f.t === x.t && f.side === 'buy');
      if (!q) { add(p.id, 'no_price', `یکی از سهم‌های پورتفوی ${p.id} قیمت ندارد`); continue; }
      if (total > 0 && x.qty * q[0] / total > C_MAX_W + 0.005 && b && now - b.last < 26 * 3600)
        add(p.id, 'w70', `پورتفوی ${p.id} بعد از خرید دیروز بیش از ۷۰٪ در یک سهم است (${Math.round(x.qty * q[0] / total * 100)}٪)`);
    }
  }
  const stuck = await cq(env, "SELECT pid, COUNT(*) n FROM c_orders WHERE status='filling' AND fill_ts<?1 GROUP BY pid", now - 900);
  for (const r of stuck) add(r.pid, 'stuck', `${r.n} سفارش پورتفوی ${r.pid} بیش از ۱۵ دقیقه نیمه‌کاره مانده`);
  const old = await cq(env, "SELECT pid, COUNT(*) n FROM c_orders WHERE status='pending' AND ts<?1 AND t NOT IN (SELECT t FROM c_hold) GROUP BY pid", now - 4 * 86400);
  for (const r of old) add(r.pid, 'old_order', `${r.n} سفارش پورتفوی ${r.pid} بیش از ۴ روز اجرا نشده`);
  const held = await cq(env, 'SELECT COUNT(*) n FROM c_hold WHERE ts<?1', now - 3 * 86400);
  if (held[0] && held[0].n) add(0, 'hold', `${held[0].n} نماد بیش از ۳ روز به خاطر احتمال اسپلیت متوقف مانده`);
  // day-over-day snapshot jumps above 30%
  const snaps = await cq(env, 'SELECT pid, d, v FROM c_snap WHERE pid>0 AND d>=?1 ORDER BY pid, d', cday(now - 6 * 86400));
  for (let i = 1; i < snaps.length; i++) {
    const a = snaps[i - 1], b = snaps[i];
    if (a.pid === b.pid && a.v > 0 && Math.abs(b.v / a.v - 1) > 0.30 && b.d >= cday(now - 2 * 86400))
      add(b.pid, 'jump', `ارزش پورتفوی ${b.pid} در یک روز ${Math.round((b.v / a.v - 1) * 100)}٪ تغییر کرده (${fmt(a.v)} → ${fmt(b.v)})`);
  }
  const out = { as_of: new Date(now * 1000).toISOString().slice(0, 19) + 'Z', profiles: profs.length, issues,
                // accepted old differences, without tickers: {"cash:12": -3.5, "qty:12": 2}  (qty = number of positions)
                baseline: Object.keys(base).length ? Object.entries(base).reduce((o, [k, v]) => {
                  const [kind, pid] = k.split(':'); if (kind === 'cash') o[k] = v; else o['qty:' + pid] = (o['qty:' + pid] || 0) + 1; return o; }, {}) : undefined };
  const st = [env.DB.prepare("INSERT INTO c_kv (k, v, ts) VALUES ('audit', ?1, ?2) ON CONFLICT(k) DO UPDATE SET v=?1, ts=?2").bind(JSON.stringify(out), now)];
  if (first) st.push(env.DB.prepare("INSERT OR IGNORE INTO c_kv (k, v, ts) VALUES ('audit_base', ?1, ?2)").bind(JSON.stringify(base), now));
  await env.DB.batch(st);
  return out;
}

/* ---------- router ---------- */
async function contest(req, env, url, h) {
  await cSchema(env);
  const path = url.pathname.slice(2);   // after /c
  const J = (o, s = 200, x = {}) => json(o, s, { ...h, 'Cache-Control': 'no-store', ...x });
  const body = async () => { try { return JSON.parse(await req.text()); } catch { return {}; } };

  if (req.method === 'GET' && path === '/board') {
    const site = C_SITES.includes(url.searchParams.get('site')) ? url.searchParams.get('site') : 'fa';
    const cache = caches.default, ck = new Request(url.origin + '/c/board' + (site !== 'fa' ? '?site=' + site : ''));
    let data, hit = await cache.match(ck);
    if (hit) data = await hit.json();
    else { data = await cBoard(env, site); await cache.put(ck, new Response(JSON.stringify(data), { headers: { 'Cache-Control': 'max-age=300' } })); }
    return J(data, 200, { 'Cache-Control': 'public, max-age=60' });
  }
  if (req.method === 'GET' && (path === '/quotes.json' || path === '/market.json')) {
    const kv = await c1(env, 'SELECT v FROM c_kv WHERE k=?1', path === '/quotes.json' ? 'quotes' : 'market');
    if (!kv) return J({ error: 'not ready' }, 503);
    return new Response(kv.v, { headers: { ...h, 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'public, max-age=60' } });
  }
  if (req.method === 'GET' && path === '/audit') {
    const kv = await c1(env, "SELECT v FROM c_kv WHERE k='audit'");
    if (!kv) return J({ error: 'not ready' }, 503);
    return new Response(kv.v, { headers: { ...h, 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' } });
  }
  if (req.method === 'GET' && path === '/kick') {   // last English-site refresh start (HTTP status from GitHub), for the watchdog
    const kv = await c1(env, "SELECT v, ts FROM c_kv WHERE k='en_kick'");
    return J(kv ? { status: +kv.v, at: new Date(kv.ts * 1000).toISOString() } : { status: null });
  }
  if (req.method === 'GET' && path === '/tickers') {
    return J({ t: (await cq(env, 'SELECT DISTINCT t FROM c_pos WHERE qty>0')).map(r => r.t) });
  }
  if (req.method === 'GET' && path === '/q') {
    const M = globalThis.C_LQ || (globalThis.C_LQ = new Map()), now = Date.now(), out = {}, need = [];
    const T = [...new Set(String(url.searchParams.get('t') || '').toUpperCase().split(',').map(s => s.trim()).filter(s => /^[A-Z][A-Z0-9.\-]{0,8}$/.test(s)))].slice(0, 20);
    for (const t of T) { const c = M.get(t); if (c && now - c[0] < 15000) { if (c[1]) out[t] = c[1]; } else need.push(t); }
    const B = globalThis.C_LQB || (globalThis.C_LQB = { m: 0, n: 0 }), mi = Math.floor(now / 60000);
    if (B.m !== mi) { B.m = mi; B.n = 0; }
    if (need.length && B.n >= 60) need.length = 0;                        // Nasdaq budget per minute: never let the page starve the contest
    if (need.length) { B.n += Math.ceil(need.length / 20); const L = await cLive(need); if (M.size > 5000) M.clear(); for (const t of need) { M.set(t, [now, L[t] || null]); if (L[t]) out[t] = L[t]; } }
    const off = Object.keys(out).filter(t => cOffHours(out[t][3]));          // outside the session: show the official close instead
    if (off.length) { const Q = await cQuotes(); for (const t of off) { if (Q[t] && !cOffHours(Q[t][3])) out[t] = Q[t]; else delete out[t]; } }
    return J({ q: out, at: new Date(now).toISOString() }, 200, { 'Cache-Control': 'public, max-age=10' });
  }
  const jm = req.method === 'POST' && path.match(/^\/([a-z]{2})\/join$/);
  if (jm && C_SITES.includes(jm[1])) {
    // English site: a new anonymous account = a random id + its HMAC; the browser keeps it (and can copy it to another device)
    if (!env.CONTEST_SECRET) return J({ error: 'not configured' }, 503);
    const uid = [...crypto.getRandomValues(new Uint8Array(12))].map(b => b.toString(16).padStart(2, '0')).join('');
    return J({ key: uid + '.' + await cHmac(env.CONTEST_SECRET, jm[1] + '|' + uid) });
  }
  const me0 = await cAuth(req, env);
  const me = me0;
  if (me && C_SITES.includes(me.site)) {
    // English answers for the English site (the order/profile checks are shared with the Farsi contest)
    const r = await cRouteEn(req, env, url, path, me, J, body);
    if (r) return r;
  }
  if (req.method === 'GET' && path === '/me') {
    if (!me) return J({ error: 'login' }, 401);
    const profs = await cq(env, "SELECT * FROM c_profiles WHERE (cid=?1 OR (house=1 AND ?2=1)) AND status!='removed' ORDER BY house, created", me.cid, me.admin ? 1 : 0);
    for (const p of profs) await cFill(env, p.id);
    const Q = await cQuotes();
    const out = [];
    for (const p0 of profs) {
      const p = await c1(env, 'SELECT * FROM c_profiles WHERE id=?1', p0.id);
      const d = await cDetail(env, p, Q);
      out.push({ id: p.id, house: !!p.house, spy0: p.spy0 || null, wins: await cq(env, 'SELECT period, kind, ret FROM c_wins WHERE pid=?1 ORDER BY period', p.id), name: p.name, strategy: p.strategy, created: cday(p.created), status: p.status, value: cValue(p, d.positions.map(x => ({ t: x.t, qty: x.qty, cost: x.cost })), Q), ...d });
    }
    const last = profs.length ? Math.max(...profs.map(p => p.created)) : 0;
    return J({ me: { email: me.email, pro: me.pro, admin: me.admin }, profiles: out, next_new: last ? cday(last + C_NEW_EVERY) : null, can_new: !last || cnow() - last >= C_NEW_EVERY });
  }
  if (req.method === 'POST' && path === '/profile') {
    if (!me) return J({ error: 'login' }, 401);
    const b = await body();
    if (!b.accept) return J({ error: 'قوانین رو باید قبول کنی' }, 400);
    const name = cclean(b.name, 40), strategy = cclean(b.strategy, 200);
    if (name.length < 2) return J({ error: 'اسم پروفایل حداقل ۲ حرف' }, 400);
    const house = me.admin && b.house ? 1 : 0;
    if (house) { const n = await c1(env, "SELECT COUNT(*) n FROM c_profiles WHERE house=1 AND status!='removed'"); if (n && n.n >= 20) return J({ error: 'حداکثر ۲۰ حساب رسمی' }, 400); }
    const last = house ? null : await c1(env, 'SELECT MAX(created) c FROM c_profiles WHERE cid=?1 AND house=0', me.cid);
    if (last && last.c && cnow() - last.c < C_NEW_EVERY && !me.admin) return J({ error: 'هر ۶ ماه فقط یک پروفایل جدید', next: cday(last.c + C_NEW_EVERY) }, 400);
    const dup = await c1(env, "SELECT id FROM c_profiles WHERE lower(name)=lower(?1) AND status!='removed'", name);
    if (dup) return J({ error: 'این اسم قبلاً گرفته شده' }, 400);
    const r = await env.DB.prepare('INSERT INTO c_profiles (cid, email, name, strategy, created, cash, house, site) VALUES (?1, ?2, ?3, ?4, ?5, ?6, ?7, ?8)').bind(house ? 'house' : me.cid, me.email, name, strategy, cnow(), C_START, house, C_SITES.includes(me.site) ? me.site : 'fa').run();
    await env.DB.prepare('INSERT OR IGNORE INTO c_snap (pid, d, v) VALUES (?1, ?2, ?3)').bind(r.meta.last_row_id, cday(cnow() - 86400), C_START).run();
      return J({ ok: true, id: r.meta.last_row_id });
  }
  if (req.method === 'POST' && path === '/order') {
    if (!me) return J({ error: 'login' }, 401);
    const [s, o] = await cPlace(env, me, await body());
    return J(o, s);
  }
  if (req.method === 'POST' && path === '/cancel') {
    if (!me) return J({ error: 'login' }, 401);
    const b = await body();
    const r = await env.DB.prepare(`UPDATE c_orders SET status='cancelled' WHERE id=?1 AND status='pending'
                                    AND pid IN (SELECT id FROM c_profiles WHERE id=?2 AND (cid=?3 OR (house=1 AND ?4=1)))`).bind(parseInt(b.oid, 10), parseInt(b.pid, 10), me.cid, me.admin ? 1 : 0).run();
    return J({ ok: !!r.meta.changes });
  }
  if (req.method === 'POST' && path === '/admin') {
    if (!me || !me.admin) return J({ error: 'forbidden' }, 403);
    const b = await body();
    if (b.reset_spy0) {
      const Q = await cQuotes();
      if (!Q.SPY) return J({ error: 'no SPY' }, 500);
      const r1 = await env.DB.prepare('UPDATE c_profiles SET spy0=?1 WHERE last_trade IS NOT NULL').bind(Q.SPY[0]).run();
      await env.DB.prepare('UPDATE c_profiles SET spy0=NULL WHERE last_trade IS NULL').run();
      await caches.default.delete(new Request(url.origin + '/c/board'));
      return J({ ok: true, spy: Q.SPY[0], n: r1.meta.changes });
    }
    if (b.reprice) {
      // one-off: orders placed before a session's open but filled late (stale price file) -> refill at that session's open price
      const R = b.reprice, px = R.px || {};
      const rows = await cq(env, "SELECT * FROM c_orders WHERE status='filled' AND side='buy' AND fill_ts>=?1 AND ts<?2", R.day_start, R.open_ts);
      let n = 0;
      for (const o of rows) {
        const p = Number(px[o.t]);
        if (!(p > 0)) continue;
        const nq = o.fill_amt / p;
        await env.DB.batch([env.DB.prepare('UPDATE c_pos SET qty=qty+?3 WHERE pid=?1 AND t=?2').bind(o.pid, o.t, nq - o.fill_qty),
          env.DB.prepare('UPDATE c_orders SET price=?2, fill_qty=?3, fill_ts=?4 WHERE id=?1').bind(o.id, p, nq, R.open_ts)]);
        n++;
      }
      if (R.spy > 0) await env.DB.prepare("UPDATE c_profiles SET spy0=?1 WHERE id IN (SELECT DISTINCT pid FROM c_orders WHERE status='filled' AND fill_ts=?2)").bind(R.spy, R.open_ts).run();
      await caches.default.delete(new Request(url.origin + '/c/board'));
      return J({ ok: true, n });
    }
    if (b.unhold) {
      await env.DB.batch([env.DB.prepare('DELETE FROM c_hold WHERE t=?1').bind(String(b.unhold)), env.DB.prepare('DELETE FROM c_quotes WHERE t=?1').bind(String(b.unhold))]);
      return J({ ok: true });
    }
    if (b.holds) return J({ holds: await cq(env, 'SELECT * FROM c_hold') });
    if (b.audit) return J(await cAudit(env));
    if (b.market) return J({ n: await cMarketRefresh(env, true) });
    if (b.set_spy0) { for (const [pid, v] of b.set_spy0) await env.DB.prepare('UPDATE c_profiles SET spy0=?2 WHERE id=?1').bind(parseInt(pid, 10), Number(v)).run(); await caches.default.delete(new Request(url.origin + '/c/board')); return J({ ok: true }); }
    if (b.set_fill_ts) { for (const [id, v] of b.set_fill_ts) await env.DB.prepare("UPDATE c_orders SET fill_ts=?2 WHERE id=?1 AND status='filled'").bind(parseInt(id, 10), parseInt(v, 10)).run(); return J({ ok: true }); }
    if (b.snap) { const r = await env.DB.prepare('UPDATE c_snap SET v=?3 WHERE pid=?1 AND d=?2').bind(parseInt(b.snap[0], 10), String(b.snap[1]), Number(b.snap[2])).run(); return J({ ok: true, n: r.meta.changes }); }
    if (b.fix) {
      // one-off correction of a portfolio: {pid, cash, pos:[[t, dqty, dcost]], order:[id, fill_qty, fill_amt]}
      const F = b.fix, pid = parseInt(F.pid, 10), st = [];
      if (F.cash) st.push(env.DB.prepare('UPDATE c_profiles SET cash=cash+?2 WHERE id=?1').bind(pid, Number(F.cash)));
      if (F.cash) st.push(env.DB.prepare("INSERT INTO c_cash (pid, ts, kind, t, amount, note, ref) VALUES (?1, ?2, 'fix', NULL, ?3, 'admin correction', ?4)").bind(pid, cnow(), Number(F.cash), 'fix:' + cnow() + ':' + Math.random().toString(36).slice(2, 8)));
      for (const [t, dq, dc] of F.pos || []) st.push(env.DB.prepare('UPDATE c_pos SET qty=qty+?3, cost=cost+?4 WHERE pid=?1 AND t=?2').bind(pid, t, Number(dq), Number(dc)));
      if (F.order) st.push(env.DB.prepare('UPDATE c_orders SET fill_qty=?3, fill_amt=?4 WHERE id=?1 AND pid=?2').bind(F.order[0], pid, Number(F.order[1]), Number(F.order[2])));
      if (st.length) await env.DB.batch(st);
      await caches.default.delete(new Request(url.origin + '/c/board'));
      return J({ ok: true, n: st.length });
    }
    if (b.win_period) {
      if (b.clear) await env.DB.prepare('DELETE FROM c_wins WHERE period=?1').bind(String(b.win_period)).run();
      else await env.DB.prepare('INSERT INTO c_wins (period, kind, pid, ret, decided) VALUES (?1, ?2, ?3, NULL, ?4) ON CONFLICT(period) DO UPDATE SET pid=?3, decided=?4')
        .bind(String(b.win_period), /Q/.test(b.win_period) ? 'q' : 'y', parseInt(b.pid, 10), cnow()).run();
      await caches.default.delete(new Request(url.origin + '/c/board'));
      return J({ ok: true });
    }
    if (!['active', 'hidden', 'removed'].includes(b.status)) return J({ error: 'bad status' }, 400);
    await env.DB.prepare('UPDATE c_profiles SET status=?2 WHERE id=?1').bind(parseInt(b.pid, 10), b.status).run();
    await caches.default.delete(new Request(url.origin + '/c/board'));
    return J({ ok: true });
  }
  const m = path.match(/^\/(p|hist)\/(\d+)$/);
  if (req.method === 'GET' && m) {
    const prof = await c1(env, 'SELECT * FROM c_profiles WHERE id=?1', parseInt(m[2], 10));
    if (!prof || (prof.status !== 'active' && !(me && (me.admin || me.cid === prof.cid)))) return J({ error: 'not found' }, 404);
    const see = cCanSee(me, prof);
    if (m[1] === 'hist') {
      if (!see) return J({ locked: true });
      const v = (await cq(env, 'SELECT d, v FROM c_snap WHERE pid=?1 ORDER BY d', prof.id)).map(r => [r.d, r.v]);
      const spy = v.length ? (await cq(env, 'SELECT d, v FROM c_snap WHERE pid=0 AND d>=?1 ORDER BY d', v[0][0])).map(r => [r.d, r.v]) : [];
      return J({ v, spy, spy0: prof.spy0 || null });
    }
    const Q = await cQuotes();
    const pos = await cPositions(env, prof.id);
    const n = await c1(env, "SELECT COUNT(*) n FROM c_orders WHERE pid=?1 AND status='filled'", prof.id);
    const out = { id: prof.id, house: !!prof.house, name: prof.name, strategy: prof.strategy, created: cday(prof.created), value: cValue(prof, pos, Q),
      n_pos: pos.length, n_trades: n ? n.n : 0, spy0: prof.spy0 || null,
      wins: (await cq(env, 'SELECT period, kind, ret FROM c_wins WHERE pid=?1 ORDER BY period', prof.id)), mine: !!(me && me.cid === prof.cid), locked: !see,
      unlock: cnow() >= C_DETAIL_FROM ? 'pro' : 'feb' };
    if (see) Object.assign(out, await cDetail(env, prof, Q));
    return J(out);
  }
  return J({ error: 'not found' }, 404);
}

/* ---------- winners: each finished quarter / year gets one winner (best eligible participant, never a site portfolio) ---------- */
function cPeriods(now) {
  const out = [], start = new Date(C_CONTEST_START + 'T00:00:00Z'), today = cday(now);
  for (let y = start.getUTCFullYear(); y <= new Date(now * 1000).getUTCFullYear(); y++) {
    for (let q = 0; q < 4; q++) {
      const a = `${y}-${String(q * 3 + 1).padStart(2, '0')}-01`, b = q === 3 ? `${y + 1}-01-01` : `${y}-${String(q * 3 + 4).padStart(2, '0')}-01`;
      if (a >= C_CONTEST_START && b <= today) out.push({ period: `${y}-Q${q + 1}`, kind: 'q', a, b });
    }
    if (`${y + 1}-01-01` <= today && `${y}-01-01` >= C_CONTEST_START) out.push({ period: `${y}`, kind: 'y', a: `${y}-01-01`, b: `${y + 1}-01-01` });
  }
  return out;
}
async function cWinners(env) {
  const done = new Set((await cq(env, 'SELECT period FROM c_wins')).map(r => r.period));
  let n = 0;
  for (const P of cPeriods(cnow())) {
    if (done.has(P.period)) continue;
    const startTs = Date.parse(P.a + 'T00:00:00Z') / 1000, endTs = Date.parse(P.b + 'T00:00:00Z') / 1000;
    const rows = await cq(env, `SELECT p.id, p.cid,
        (SELECT v FROM c_snap s WHERE s.pid=p.id AND s.d<?1 ORDER BY d DESC LIMIT 1) v0,
        (SELECT v FROM c_snap s WHERE s.pid=p.id AND s.d<?2 ORDER BY d DESC LIMIT 1) v1,
        (SELECT n FROM c_snap s WHERE s.pid=p.id AND s.d<?2 ORDER BY d DESC LIMIT 1) n1,
        (SELECT COUNT(*) FROM c_orders o WHERE o.pid=p.id AND o.status='filled' AND o.fill_ts>=?3 AND o.fill_ts<?4) tr
      FROM c_profiles p WHERE p.house=0 AND p.status='active' AND p.site='fa' AND p.created<?3`, P.a, P.b, startTs, endTs);
    const ok = rows.filter(r => r.v0 && r.v1 && (r.n1 == null || r.n1 >= C_MIN_STOCKS) && r.tr > 0)
      .map(r => ({ ...r, ret: r.v1 / r.v0 - 1 })).sort((x, y) => y.ret - x.ret);
    if (!ok.length) continue;
    await env.DB.prepare('INSERT OR IGNORE INTO c_wins (period, kind, pid, ret, decided) VALUES (?1, ?2, ?3, ?4, ?5)').bind(P.period, P.kind, ok[0].id, ok[0].ret, cnow()).run();
    await caches.default.delete(new Request('https://rz-events.mreza-hajilou.workers.dev/c/board'));
    n++;
  }
  return n;
}

// ET clock: session ('Open' | 'Pre Market' | 'After Hours' | 'Closed') and the last regular close as an ISO time with offset
function cET(now) {
  const d = new Date(now * 1000), f = new Intl.DateTimeFormat('en-US', { timeZone: 'America/New_York', hourCycle: 'h23', weekday: 'short', year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', timeZoneName: 'shortOffset' });
  const p = Object.fromEntries(f.formatToParts(d).map(x => [x.type, x.value]));
  const min = +p.hour * 60 + +p.minute, wk = !/Sat|Sun/.test(p.weekday), om = String(p.timeZoneName || 'GMT-5').match(/([+-])(\d+)/);
  const off = om ? `${om[1]}${String(om[2]).padStart(2, '0')}:00` : '-05:00';
  const session = !wk ? 'Closed' : min < 240 ? 'Closed' : min < 570 ? 'Pre Market' : min < 960 ? 'Open' : min < 1200 ? 'After Hours' : 'Closed';
  const T = [];   // trading days (weekdays) from the most recent completed session backwards
  for (let b = (wk && min >= 960) ? 0 : 1; T.length < 2 && b < 10; b++) { const x = new Date(Date.UTC(+p.year, +p.month - 1, +p.day) - b * 86400000); if (x.getUTCDay() % 6 !== 0) T.push(x.toISOString().slice(0, 10)); }
  // the screener's last sale trails the market: right after the close it still shows the session before
  const scr = session === 'After Hours' ? T[1] : T[0];
  return { session, min, close: `${T[0]}T16:00:00${off}`, prevclose: `${scr}T16:00:00${off}`, now: `${p.year}-${p.month}-${p.day}T${p.hour}:${p.minute}:00${off}` };
}
// whole US market in one Nasdaq request (screener): price, change, market cap, sector... every 5 minutes while the market is open,
// hourly otherwise. Served as /c/quotes.json (same format as the old GitHub quotes file) and /c/market.json
async function cMarketRefresh(env, force) {
  const now = cnow(), E = cET(now);
  const last = await c1(env, "SELECT ts FROM c_kv WHERE k='quotes'");
  if (!force && last && now - last.ts < 3600) return 0;   // market caps / sectors / closes: hourly is enough
  const r = await fetch('https://api.nasdaq.com/api/screener/stocks?tableonly=true&limit=25000&download=true', { headers: {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36',
    'Accept': 'application/json, text/plain, */*', 'Origin': 'https://www.nasdaq.com', 'Referer': 'https://www.nasdaq.com/' } });
  if (!r.ok) return 0;
  const rows = ((((await r.json()) || {}).data || {}).rows) || [];
  if (rows.length < 3000) return 0;
  const nm = (x) => { const v = parseFloat(String(x == null ? '' : x).replace(/[$,%+]/g, '')); return isNaN(v) ? null : v; };
  // the screener's last sale is the previous close (it lags), never a live price: stamp it as such
  const ts = E.prevclose, q = {}, m = {};
  for (const x of rows) {
    const t = String(x.symbol || '').trim().replace('/', '-').replace('^', '-P'), p = nm(x.lastsale);
    if (!t || !(p > 0)) continue;
    const nc = nm(x.netchange), pc = nm(x.pctchange);
    q[t] = [p, pc, nc != null ? Math.round((p - nc) * 10000) / 10000 : null, ts];
    m[t] = [nm(x.marketCap), (x.sector || '').trim() || null, (x.industry || '').trim() || null, (x.country || '').trim() || null, (x.ipoyear || '').trim() || null];
  }
  // official closes of the last session (branch "closes", written after the daily price job): the screener's last sale
  // lags a day (on 2026-11-14 it still showed Thursday's close), so anything not newer than that close is replaced by it
  try {
    const C = await cFetchJSON(C_RAW + '/closes/closes.json', 600);
    const cs = C && Date.parse(C.stamp);
    if (cs && C.c) for (const t in q) { const o = C.c[t]; if (o && Date.parse(q[t][3]) <= cs) q[t] = [o[0], o[1] ? Math.round((o[0] / o[1] - 1) * 10000) / 100 : null, o[1], C.stamp]; }
  } catch (e) {}
  const asof = new Date(now * 1000).toISOString().slice(0, 19) + 'Z';
  try {   // keep the live prices the rotation already wrote (newer than the screener's close)
    const old = await c1(env, "SELECT v FROM c_kv WHERE k='quotes'");
    if (old) { const oq = JSON.parse(old.v).q || {}; for (const t in oq) if (q[t] && !cOffHours(oq[t][3]) && Date.parse(oq[t][3]) > Date.parse(q[t][3])) q[t] = oq[t]; }
  } catch (e) {}
  await env.DB.batch([
    env.DB.prepare("INSERT INTO c_kv (k, v, ts) VALUES ('quotes', ?1, ?2) ON CONFLICT(k) DO UPDATE SET v=?1, ts=?2").bind(JSON.stringify({ as_of: asof, status: E.session, n: Object.keys(q).length, src: 'worker', q }), now),
    env.DB.prepare("INSERT INTO c_kv (k, v, ts) VALUES ('market', ?1, ?2) ON CONFLICT(k) DO UPDATE SET v=?1, ts=?2").bind(JSON.stringify({ as_of: asof, cols: ['mcap', 'sector', 'industry', 'country', 'ipo'], m }), now)]);
  return Object.keys(q).length;
}
// GitHub runs on its own schedule only a few times a day: when a token is configured (worker secret GH_TOKEN), the worker starts
// the hourly earnings fast lane and the quotes-file refresh itself
// live last-sale prices (Nasdaq watchlist, real trade times) for the 2,000 largest companies, 400 per run while the market is
// open and in the first hour after the close: every large company is refreshed about every 25 minutes (a viewed stock page: 15 s)
async function cLiveRotate(env) {
  const E = cET(cnow());
  if (!(E.session === 'Open' || (E.session === 'After Hours' && E.min < 1020))) return 0;
  const mk = await c1(env, "SELECT v FROM c_kv WHERE k='market'"), cur = await c1(env, "SELECT v FROM c_kv WHERE k='quotes'");
  if (!mk || !cur) return 0;
  const M = JSON.parse(mk.v).m || {};
  const top = Object.keys(M).filter(t => M[t][0] > 0).sort((a, b) => M[b][0] - M[a][0]).slice(0, 2000);
  const rot = await c1(env, "SELECT v FROM c_kv WHERE k='rot'"), i0 = rot ? (parseInt(rot.v, 10) || 0) % top.length : 0;
  const pick = top.slice(i0, i0 + 400);
  const L = await cLive(pick);
  const Q = JSON.parse(cur.v);
  let n = 0;
  for (const t in L) if (!cOffHours(L[t][3]) && (!Q.q[t] || Date.parse(L[t][3]) >= Date.parse(Q.q[t][3]))) { Q.q[t] = L[t]; n++; }
  Q.live_as_of = new Date().toISOString().slice(0, 19) + 'Z';
  Q.status = E.session;
  await env.DB.batch([
    env.DB.prepare("UPDATE c_kv SET v=?1 WHERE k='quotes'").bind(JSON.stringify(Q)),
    env.DB.prepare("INSERT INTO c_kv (k, v, ts) VALUES ('rot', ?1, ?2) ON CONFLICT(k) DO UPDATE SET v=?1, ts=?2").bind(String((i0 + 400) % top.length), cnow())]);
  return n;
}
async function cDispatch(env) {
  if (!env.GH_TOKEN) return;
  const mi = new Date().getUTCMinutes(), go = async (wf) => fetch(`https://api.github.com/repos/mrezahajilou-ops/stock-data/actions/workflows/${wf}/dispatches`,
    { method: 'POST', headers: { 'Authorization': 'Bearer ' + env.GH_TOKEN, 'Accept': 'application/vnd.github+json', 'User-Agent': 'rz-events', 'Content-Type': 'application/json' }, body: '{"ref":"main"}' });
  if (mi < 5) await go('fast.yml');
  if (mi % 15 < 5) await go('quotes.yml');
  if (mi >= 30 && mi < 35) await go('watchdog.yml');
  if (mi % 15 >= 5 && mi % 15 < 10) await go('gold.yml');   // every 15 minutes (prices, yields, Fed odds)
  if (mi % 20 < 5) await go('alerts.yml');
  await go('insider-live.yml');   // insider trading feed (SEC Form 4): every 5 minutes, GitHub's own */5 schedule starts late or skips
  if (mi % 20 >= 10 && mi % 20 < 15) await go('si-watch.yml');   // new 13F filings -> super-investors rebuild
  // official closes (prices.yml -> close_fix.py -> branch "closes"): GitHub's own 00:40 UTC schedule ran ~10 h late
  // (2026-11-17), leaving the previous day's price on every page all night. Start it right after the close, retry later.
  const hu = new Date().getUTCHours(), wd = new Date().getUTCDay();
  if (mi >= 40 && mi < 45 && (((hu === 21 || hu === 22) && wd >= 1 && wd <= 5) || ((hu === 0 || hu === 3) && wd >= 2 && wd <= 6))) await go('prices.yml');
  // Dec 2026: GitHub's own schedule dropped most runs of these jobs (key statistics 3 days old, the earnings calendar
  // ran once a day instead of hourly). The worker starts them at their planned times; a job that already started within
  // `h` hours (e.g. by GitHub's own schedule) is not started twice.
  const goIfStale = async (wf, h) => {
    try {
      const r = await fetch(`https://api.github.com/repos/mrezahajilou-ops/stock-data/actions/workflows/${wf}/runs?per_page=1`,
        { headers: { 'Authorization': 'Bearer ' + env.GH_TOKEN, 'Accept': 'application/vnd.github+json', 'User-Agent': 'rz-events' } });
      const j = await r.json(), last = j.workflow_runs && j.workflow_runs[0] ? Date.parse(j.workflow_runs[0].created_at) : 0;
      if (Date.now() - last > h * 3600e3) await go(wf);
    } catch (e) { await go(wf); }
  };
  const w5 = (m) => mi >= m && mi < m + 5, wkday = wd >= 1 && wd <= 5, aftTrade = wd >= 2 && wd <= 6;
  if (w5(50) && aftTrade && (hu === 7 || hu === 11)) await goIfStale('keystats.yml', 3);
  if (w5(35) && ((wkday && hu >= 11 && hu <= 22) || hu === 5)) await goIfStale('calendar.yml', 0.6);
  if (w5(50) && ((wkday && hu >= 11 && hu <= 22) || hu === 5)) await goIfStale('earnings.yml', 0.6);
  if (w5(20) && ((wkday && hu >= 12) || hu === 6)) await goIfStale('earnings-pr.yml', 0.6);
  if (w5(25) && hu % 2 === 0) await goIfStale('housing.yml', 1.5);
  if (w5(45) && ((wkday && hu === 14) || (aftTrade && hu === 0))) await goIfStale('top30.yml', 3);
  if (w5(40) && wkday && (hu === 9 || hu === 22)) await goIfStale('local.yml', 3);
  if (w5(15) && hu === 6) await goIfStale('fatools.yml', 12);
  if (w5(10) && aftTrade && hu === 8) await goIfStale('scrx.yml', 3);
  // English site (stockanaliz.com): GitHub's own schedule skips runs, so the worker starts its refresh every 4 hours
  // (archive + rebuild + IndexNow). Every rebuild also costs a Cloudflare Pages build (free plan: 500 a month).
  const hr = new Date().getUTCHours();
  const ek = await c1(env, "SELECT v, ts FROM c_kv WHERE k='en_kick'");
  const retry = ek && +ek.v !== 204 && cnow() - ek.ts > 1800;   // last start failed: try again every 30 minutes
  if ((mi >= 40 && mi < 45 && hr % 4 === 0) || retry) {
    const r = await fetch('https://api.github.com/repos/mrezahajilou-ops/stockanaliz-site/actions/workflows/rebuild.yml/dispatches',
      { method: 'POST', headers: { 'Authorization': 'Bearer ' + env.GH_TOKEN, 'Accept': 'application/vnd.github+json', 'User-Agent': 'rz-events', 'Content-Type': 'application/json' }, body: '{"ref":"main"}' });
    await env.DB.prepare("INSERT INTO c_kv (k, v, ts) VALUES ('en_kick', ?1, ?2) ON CONFLICT(k) DO UPDATE SET v=?1, ts=?2").bind(String(r.status), cnow()).run();
  }
}
async function cRefreshQuotes(env) {
  const T = (await cq(env, "SELECT DISTINCT t FROM c_pos WHERE qty>0 UNION SELECT DISTINCT t FROM c_orders WHERE status IN ('pending','filling')")).map(r => r.t).concat(['SPY']);
  const L = await cLive(T);
  // price discontinuity without a matching daily change = split / reverse split not yet in corp.json:
  // freeze the ticker (no fills, valued at the last price) until the split is applied or an admin releases it
  const old = {};
  for (const r of await cq(env, 'SELECT t, p FROM c_quotes')) old[r.t] = r.p;
  const held = new Set((await cq(env, 'SELECT t FROM c_hold')).map(r => r.t));
  for (const [t, q] of Object.entries(L)) {
    if (held.has(t)) {
      // the jump was a single bad tick if the live price is back near the frozen price: release the hold
      const back = old[t] > 0 && q[0] / old[t] < 1.25 && q[0] / old[t] > 0.8 && cSaneQuote(q[0], q[2]);
      if (!back) { delete L[t]; continue; }
      await env.DB.prepare('DELETE FROM c_hold WHERE t=?1').bind(t).run();
    }
    const r = old[t] > 0 ? q[0] / old[t] : 1;
    // the stored price itself was a bad tick (far from this quote's own previous close, while the new price is in line
    // with it): replace it instead of freezing the ticker on the bad price
    const oldBad = old[t] > 0 && q[2] > 0 && !cSaneQuote(old[t], q[2]) && Math.abs(q[0] / q[2] - 1) < 0.35;
    if (!oldBad && (r > 1.8 || r < 0.55) && !(q[1] != null && Math.abs(q[1]) >= 35)) {
      await env.DB.prepare('INSERT OR IGNORE INTO c_hold (t, ts, note) VALUES (?1, ?2, ?3)').bind(t, cnow(), 'jump ' + old[t] + ' -> ' + q[0]).run();
      delete L[t];
    }
  }
  const st = Object.entries(L).map(([t, q]) => env.DB.prepare('INSERT INTO c_quotes (t, p, chg, prev, ts) VALUES (?1, ?2, ?3, ?4, ?5) ON CONFLICT(t) DO UPDATE SET p=?2, chg=?3, prev=?4, ts=?5').bind(t, q[0], q[1], q[2], q[3]));
  for (let i = 0; i < st.length; i += 50) await env.DB.batch(st.slice(i, i + 50));
  return st.length;
}
async function contestCron(env, cron) {
  await cSchema(env);
  try { await cRefreshQuotes(env); } catch (e) { /* keep file quotes */ }
  try { await cCorpFetch(env); } catch (e) { /* next run */ }
  let n;
  if (String(cron).startsWith('45 23 ')) { await cCorpApply(env); await cFill(env); n = await cSnapshot(env); await cWinners(env); try { await cAudit(env); } catch (e) { /* next night */ } }
  else n = await cFill(env);
  // after the contest work: the whole-market refresh is the heaviest step and must never delay fills
  try { await cMarketRefresh(env); } catch (e) { /* next run */ }
  try { await cLiveRotate(env); } catch (e) { /* next run */ }
  try { await cDispatch(env); } catch (e) { /* next run */ }
  return n;
}

/* ---------- English site (stockanaliz.com): same engine, its own board, English messages, no prizes ---------- */
const C_EN_ERR = {
  'پروفایل پیدا نشد': 'Profile not found', 'این پروفایل غیرفعاله': 'This profile is inactive', 'سفارش نامعتبر': 'Invalid order',
  'حداکثر ۴۰ سفارش در ۲۴ ساعت': 'At most 40 orders in 24 hours', 'قیمت این نماد در دسترس نیست': 'No price available for this ticker',
  'حداکثر ۲۰ سفارش باز': 'At most 20 open orders', 'حداقل مبلغ خرید ۱۰ دلاره': 'The minimum buy is $10', 'نقد کافی نداری': 'Not enough cash',
  'بعد از این خرید، این سهم بیش از ۷۰٪ پورتفو می‌شه': 'After this buy the position would be more than 70% of the portfolio',
  'تعداد بیشتر از سهم‌هایی که داری': 'More shares than you hold',
};
// sister sites with their own boards (no prizes); 'fa' = sahamanaliz.com. Each site's device key is signed for its own code.
// (Until Nov 26 2026 pt/de/ja/ko/fr/it/id/vi joined as 'es'; profiles made then stay on the Spanish board.)
const C_SITES = ['en', 'tr', 'es', 'pt', 'de', 'ja', 'ko', 'fr', 'it', 'id', 'vi'];
const C_TR_ERR = {
  'Profile not found': 'Profil bulunamadı', 'This profile is inactive': 'Bu profil aktif değil', 'Invalid order': 'Geçersiz emir',
  'At most 40 orders in 24 hours': '24 saatte en fazla 40 emir', 'No price available for this ticker': 'Bu hisse için fiyat yok',
  'At most 20 open orders': 'En fazla 20 açık emir', 'The minimum buy is $10': 'En düşük alım tutarı 10 $', 'Not enough cash': 'Yeterli nakit yok',
  'After this buy the position would be more than 70% of the portfolio': 'Bu alımdan sonra pozisyon portföyün %70’inden fazla olur',
  'More shares than you hold': 'Sahip olduğundan fazla hisse', 'Please accept the rules': 'Lütfen kuralları kabul et',
  'The profile name needs at least 2 characters': 'Profil adı en az 2 karakter olmalı', 'One new profile every 6 months': '6 ayda bir yeni profil',
  'That name is already taken': 'Bu ad zaten alınmış',
  'This ticker is not allowed (US stocks above $1 billion market cap and $5 a share, or the listed ETFs)': 'Bu hisseye izin verilmiyor (piyasa değeri 1 milyar $ ve fiyatı 5 $ üzerindeki ABD hisseleri ya da listelenen ETF’ler)',
  'Trading in this ticker is paused for a moment (unusual price move, probably a split). Try again later.': 'Bu hissede işlem kısa süreliğine durduruldu (olağan dışı fiyat hareketi, muhtemelen bölünme). Daha sonra tekrar dene.',
};
function cEnErr(o, site) {
  if (o && typeof o.error === 'string') {
    if (C_EN_ERR[o.error]) o.error = C_EN_ERR[o.error];
    else if (o.error.startsWith('این نماد در مسابقه مجاز نیست')) o.error = 'This ticker is not allowed (US stocks above $1 billion market cap and $5 a share, or the listed ETFs)';
    else if (o.error.startsWith('معامله‌ی این نماد موقتاً متوقفه')) o.error = 'Trading in this ticker is paused for a moment (unusual price move, probably a split). Try again later.';
    if (site === 'tr' && C_TR_ERR[o.error]) o.error = C_TR_ERR[o.error];
  }
  return o;
}
async function cRouteEn(req, env, url, path, me, J0, body) {
  const J = (o, s, x) => J0(cEnErr(o, me.site), s, x);
  if (req.method === 'POST' && path === '/profile') {
    const b = await body();
    if (!b.accept) return J({ error: 'Please accept the rules' }, 400);
    const name = cclean(b.name, 40), strategy = cclean(b.strategy, 200);
    if (name.length < 2) return J({ error: 'The profile name needs at least 2 characters' }, 400);
    const last = await c1(env, 'SELECT MAX(created) c FROM c_profiles WHERE cid=?1', me.cid);
    if (last && last.c && cnow() - last.c < C_NEW_EVERY) return J({ error: 'One new profile every 6 months', next: cday(last.c + C_NEW_EVERY) }, 400);
    const dup = await c1(env, "SELECT id FROM c_profiles WHERE lower(name)=lower(?1) AND status!='removed'", name);
    if (dup) return J({ error: 'That name is already taken' }, 400);
    const r = await env.DB.prepare("INSERT INTO c_profiles (cid, email, name, strategy, created, cash, house, site) VALUES (?1, NULL, ?2, ?3, ?4, ?5, 0, ?6)").bind(me.cid, name, strategy, cnow(), C_START, me.site).run();
    await env.DB.prepare('INSERT OR IGNORE INTO c_snap (pid, d, v) VALUES (?1, ?2, ?3)').bind(r.meta.last_row_id, cday(cnow() - 86400), C_START).run();
    await caches.default.delete(new Request(url.origin + '/c/board?site=' + me.site));
    return J({ ok: true, id: r.meta.last_row_id });
  }
  if (req.method === 'POST' && path === '/order') {
    const [s, o] = await cPlace(env, me, await body());
    return J(o, s);
  }
  return null;   // /me, /cancel, /p/:id, /hist/:id: the shared handlers (no Farsi text in them)
}
