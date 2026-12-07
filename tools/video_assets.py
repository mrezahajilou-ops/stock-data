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
                await edge_tts.Communicate(text, d["voice"], rate=d.get("rate", "+0%")).save(fn)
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
                await pg.goto(u, wait_until="networkidle", timeout=60000)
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


if __name__ == "__main__":
    script, out, urls = sys.argv[1], sys.argv[2], sys.argv[3:]
    os.makedirs(out, exist_ok=True)
    total_return(script, out)
    if json.load(open(script)).get("scenes"):
        asyncio.run(tts(script, out))
    asyncio.run(shots(urls, out))
