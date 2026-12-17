# SEO rules for this site (set 29 Nov 2026 by the owner, Reza — binding for every session)

On 23 Nov 2026 a "crawl focus" rule hid thousands of indexable pages (noindex by company size / page size).
Google impressions on stockanaliz.com fell from ~5,600/day to ~450 within three days; saqrmarkets.com and the
other stock sites fell with it. The owner's income depends on this traffic. So:

1. Never add noindex, remove pages from the sitemap, delete or rename URLs, or change canonicals for a GROUP of
   pages (by market cap, size, tab type, language, "thin", "crawl focus", "index focus", anything) without the
   owner's explicit yes in chat for that exact change. A single broken or empty page may still be fixed.
2. SEO freeze until 14 Dec 2026: no site-wide changes to titles, meta descriptions, URL structure, internal-link
   structure, robots rules or templates for SEO reasons. Daily content (news, elections, data refresh, new pages)
   continues as normal.
3. The build runs tools/seo_guard.py (stock-data) / scripts/seo_guard.py before deploy. It fails the build when
   indexable pages drop more than 1.5% (and 150) against the live site, or more than 5% below the site's peak.
   Do not weaken the guard and do not set SEO_GUARD_ALLOW=1 without the owner's explicit yes in chat.
4. Before any change that could affect indexing, compare Search Console impressions per page first; never hide a
   page that had impressions in the last 28 days.


## Original text per site (BIG CHANGE, set 17 Dec 2026 by the owner, Reza — binding for every session)

Reza, 17 Dec 2026: "instead of translate, we make original content and text for each website". From now on no page,
article, note or FAQ on this site may be a translation of another site's text.
1. Write every new text for this site (news, market pages, earnings and mover notes, company write-ups, FAQs, titles,
   descriptions) in its own language and voice: its own lead, angle, choice and order of points, headings and questions.
   Shared verified facts and numbers are fine; shared wording and structure are not.
2. Stock pages carry the site's own reading of each company (tools/voice_<lang>.py; numbers only from
   stock-data/tools/narr_facts.py). Keep that voice when templates change.
3. Never write one version and translate it into the other languages. When one run covers several sites, write each
   site's version separately. Plan and status: /home/claude/work/bigchange/PLAN.md.
