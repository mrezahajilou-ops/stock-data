#!/usr/bin/env python3
"""Assets for a StockAnaliz YouTube video (workflow video-assets.yml -> branch "video").
1) voiceover: one mp3 per scene with edge-tts from tools/video/<name>_script.json, plus durations.json
2) site footage: 1920x1080 screenshots (top, and scrolled) and a smooth-scroll recording of each URL."""
import time, asyncio, json, os, sys, subprocess


async def tts(script, out):
    import edge_tts
    d = json.load(open(script))
    dur = {}
    for key, text in d["scenes"]:
        fn = os.path.join(out, "vo_%s.mp3" % key)
        for attempt in range(8):
            try:
                # stream instead of save(): also keep when each word is spoken (vo_<key>.json: [kind, start s, length s, text]),
                # so the edit can show a number at the moment the voice says it
                try:
                    com = edge_tts.Communicate(text, d["voice"], rate=d.get("rate", "+0%"), boundary="WordBoundary")
                except TypeError:   # older edge-tts: word boundaries are the default
                    com = edge_tts.Communicate(text, d["voice"], rate=d.get("rate", "+0%"))
                words = []
                with open(fn, "wb") as f:
                    async for ch in com.stream():
                        if ch["type"] == "audio":
                            f.write(ch["data"])
                        elif ch["type"] in ("WordBoundary", "SentenceBoundary"):
                            words.append([ch["type"][0], round(ch["offset"] / 1e7, 3), round(ch["duration"] / 1e7, 3), ch["text"]])
                if os.path.getsize(fn) < 2000:
                    raise RuntimeError("empty audio")
                json.dump(words, open(os.path.join(out, "vo_%s.json" % key), "w"))
                break
            except Exception as e:
                print("retry", key, attempt, str(e)[:80])
                await asyncio.sleep(5 + attempt * 5)
        else:
            raise SystemExit("tts failed: " + key)
        await asyncio.sleep(1.5)
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", fn], capture_output=True, text=True)
        dur[key] = float(r.stdout.strip() or 0)
        print(key, dur[key])
    json.dump(dur, open(os.path.join(out, "durations.json"), "w"), indent=1)


async def shots(urls, out):
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        for i, u in enumerate(urls):
            ctx = await b.new_context(viewport={"width": 1920, "height": 1080}, device_scale_factor=1,
                                      record_video_dir=os.path.join(out, "rec%02d" % i), record_video_size={"width": 1920, "height": 1080})
            pg = await ctx.new_page()
            click = None
            if '~click=' in u:   # "url~click=Tab%20text" (URL-encoded, shell-safe): click that tab or button before filming
                from urllib.parse import unquote
                u, click = u.split('~click=', 1)
                click = unquote(click)
            try:
                await pg.goto(u, wait_until="load", timeout=45000)   # not "networkidle": pages that poll live prices never go idle
            except Exception as e:
                print("goto", u, e)
            await pg.wait_for_timeout(3500)
            if click:
                try:
                    await pg.get_by_text(click, exact=True).first.click(timeout=8000)
                    await pg.wait_for_timeout(2500)
                except Exception as e:
                    print("click", click, e)
            # close cookie/pw banners if any
            await pg.evaluate("document.querySelectorAll('.rzpw-rem,.rzpw-bar').forEach(e=>e.remove())")
            h = await pg.evaluate("document.documentElement.scrollHeight")
            for k, y in enumerate([0, 900, 1800, 2700, 3600]):
                if y > h - 600: break
                await pg.evaluate("window.scrollTo(0,%d)" % y)
                await pg.wait_for_timeout(700)
                await pg.screenshot(path=os.path.join(out, "shot%02d_%d.jpg" % (i, k)), type="jpeg", quality=92)
            await pg.evaluate("window.scrollTo(0,0)")
            await pg.wait_for_timeout(1500)
            end = min(h - 1080, 4200)
            steps = 240
            for s in range(steps + 1):  # ~8 s smooth scroll
                await pg.evaluate("window.scrollTo(0,%d)" % int(end * (1 - (1 - s / steps) ** 2)))
                await pg.wait_for_timeout(33)
            await pg.wait_for_timeout(1200)
            await ctx.close()
            # a crisp (2x) capture of the whole page plus where its headings, cards, list items and table rows sit
            # (full<i>.jpg, boxes<i>.json in page pixels): lets the edit zoom into a section and outline a number
            try:
                ctx2 = await b.new_context(viewport={"width": 1920, "height": 1080}, device_scale_factor=2)
                pg2 = await ctx2.new_page()
                try:
                    await pg2.goto(u, wait_until="load", timeout=45000)
                except Exception as e:
                    print("goto2", u, e)
                await pg2.wait_for_timeout(2500)
                if click:
                    try:
                        await pg2.get_by_text(click, exact=True).first.click(timeout=8000)
                        await pg2.wait_for_timeout(2000)
                    except Exception as e:
                        print("click2", click, e)
                await pg2.evaluate("document.querySelectorAll('.rzpw-rem,.rzpw-bar').forEach(e=>e.remove())")
                h2 = await pg2.evaluate("document.documentElement.scrollHeight")
                for y in range(0, min(h2, 6000), 900):   # let lazy parts load
                    await pg2.evaluate("window.scrollTo(0,%d)" % y)
                    await pg2.wait_for_timeout(150)
                await pg2.evaluate("window.scrollTo(0,0)")
                await pg2.wait_for_timeout(600)
                boxes = await pg2.evaluate("""() => [...document.querySelectorAll('h1,h2,h3,section,.kv>div,li,tr,p.sub,p.note,a.btn,button')].map(e => {
                    const r = e.getBoundingClientRect();
                    return [e.tagName, Math.round(r.x), Math.round(r.y + scrollY), Math.round(r.width), Math.round(r.height), (e.innerText || '').slice(0, 90)]
                }).filter(b => b[3] > 0 && b[4] > 0)""")
                json.dump(boxes, open(os.path.join(out, "boxes%02d.json" % i), "w"))
                await pg2.screenshot(path=os.path.join(out, "full%02d.jpg" % i), type="jpeg", quality=88, full_page=True,
                                     clip={"x": 0, "y": 0, "width": 1920, "height": min(h2, 5400)})
                await ctx2.close()
            except Exception as e:
                print("full", u, str(e)[:200])
            print("shot", i, u, h)
        await b.close()


def total_return(script, out):
    """Optional "tr": [{"key", "start", "tickers": [..]}] -> tr.json: $1,000 growth with dividends reinvested (Yahoo adjusted close)."""
    import urllib.request, datetime as dt
    spec = json.load(open(script)).get("tr") or []
    if not spec:
        return
    res = {}
    for g in spec:
        rows = {}
        for t in g["tickers"]:
            sym = t if isinstance(t, str) else t[0]
            start = g.get("start") if isinstance(t, str) else t[1]
            p1 = int(dt.datetime.fromisoformat(start).timestamp())
            url = ("https://query1.finance.yahoo.com/v8/finance/chart/%s?period1=%d&period2=%d&interval=1d&events=div%%2Csplit"
                   % (sym, p1, int(time.time())))
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/126.0"})
            try:
                j = json.loads(urllib.request.urlopen(req, timeout=40).read())["chart"]["result"][0]
                ts = j["timestamp"]; adj = j["indicators"]["adjclose"][0]["adjclose"]; cl = j["indicators"]["quote"][0]["close"]
                pts = [(a, b, c) for a, b, c in zip(ts, adj, cl) if b]
                a0 = pts[0][1]
                series, last_m = [], None
                for t_, a_, c_ in pts:
                    m = dt.datetime.utcfromtimestamp(t_).strftime("%Y-%m")
                    if m != last_m:
                        series.append([m, round(1000 * a_ / a0, 2)]); last_m = m
                series.append([dt.datetime.utcfromtimestamp(pts[-1][0]).strftime("%Y-%m-%d"), round(1000 * pts[-1][1] / a0, 2)])
                rows[sym] = {"start": dt.datetime.utcfromtimestamp(pts[0][0]).strftime("%Y-%m-%d"), "first_close": pts[0][2],
                             "last_close": pts[-1][2], "end": dt.datetime.utcfromtimestamp(pts[-1][0]).strftime("%Y-%m-%d"),
                             "value": round(1000 * pts[-1][1] / a0, 2), "series": series}
            except Exception as e:
                rows[sym] = {"error": str(e)}
            print(g["key"], sym, rows[sym].get("value"), rows[sym].get("error", ""))
            time.sleep(1)
        res[g["key"]] = rows
    json.dump(res, open(os.path.join(out, "tr.json"), "w"), indent=1)


def div_history(script, out):
    """Optional "div": {"start": "YYYY-MM-DD", "tickers": [..]} -> div.json. Per ticker: "m" = first close of each month
    [date, close adjusted for splits, close adjusted for splits and dividends], "div" = every dividend
    [ex-date, amount per share (split-adjusted), close and adjusted close that day, close and adjusted close the day before],
    "split" = splits and spin-offs as Yahoo records them. Enough to work out what a past purchase pays today."""
    import urllib.request, datetime as dt
    spec = json.load(open(script)).get("div")
    if not spec:
        return
    p1 = int(dt.datetime.fromisoformat(spec["start"]).replace(tzinfo=dt.timezone.utc).timestamp())
    day = lambda t: dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime("%Y-%m-%d")
    res = {}
    for sym in spec["tickers"]:
        url = ("https://query1.finance.yahoo.com/v8/finance/chart/%s?period1=%d&period2=%d&interval=1d&events=div%%2Csplit"
               % (sym, p1, int(time.time())))
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/126.0"})
        for attempt in range(4):
            try:
                j = json.loads(urllib.request.urlopen(req, timeout=40).read())["chart"]["result"][0]
                rows = [(t, c, a) for t, c, a in zip(j["timestamp"], j["indicators"]["quote"][0]["close"],
                                                     j["indicators"]["adjclose"][0]["adjclose"]) if c and a]
                monthly, last_m = [], None
                for t, c, a in rows:
                    if day(t)[:7] != last_m:
                        monthly.append([day(t), round(c, 4), round(a, 4)]); last_m = day(t)[:7]
                monthly.append([day(rows[-1][0]), round(rows[-1][1], 4), round(rows[-1][2], 4)])
                idx = {day(t): i for i, (t, c, a) in enumerate(rows)}
                ev = j.get("events") or {}
                divs = []
                for v in sorted(ev.get("dividends", {}).values(), key=lambda v: v["date"]):
                    i = idx.get(day(v["date"]))
                    cur = rows[i] if i is not None else (None, None, None)
                    prev = rows[i - 1] if i else (None, None, None)
                    divs.append([day(v["date"]), v["amount"], cur[1], cur[2], prev[1], prev[2]])
                splits = [[day(v["date"]), v.get("numerator"), v.get("denominator")]
                          for v in sorted(ev.get("splits", {}).values(), key=lambda v: v["date"])]
                res[sym] = {"m": monthly, "div": divs, "split": splits}
                break
            except Exception as e:
                res[sym] = {"error": str(e)[:200]}
                time.sleep(4)
        print("div", sym, len(res[sym].get("m", [])), len(res[sym].get("div", [])), res[sym].get("split"), res[sym].get("error", ""))
        time.sleep(1)
    json.dump(res, open(os.path.join(out, "div.json"), "w"))


if __name__ == "__main__":
    script, out, urls = sys.argv[1], sys.argv[2], [u for u in sys.argv[3:] if u.startswith("http")]   # "none" = no footage
    os.makedirs(out, exist_ok=True)
    total_return(script, out)
    div_history(script, out)
    if json.load(open(script)).get("scenes"):
        asyncio.run(tts(script, out))
    asyncio.run(shots(urls, out))
