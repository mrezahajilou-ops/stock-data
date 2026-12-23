#!/usr/bin/env python3
"""Super investors / fund manager portfolios from SEC 13F filings (public data).

For every manager in MANAGERS:
  - reads the filing list (data.sec.gov/submissions), takes the last 8 quarters of 13F-HR filings
    (amendments: RESTATEMENT replaces the quarter, NEW HOLDINGS is added to it)
  - parses the information table (all rows of one CUSIP are summed; options and bonds kept apart)
  - CUSIP -> ticker via OpenFIGI (cached in the output branch, so each CUSIP is looked up once)
  - quarter-over-quarter activity per position (new / add / reduce / sold out), split-adjusted
Writes to ./superinvestors (published to the branch "superinvestors"):
  index.json   managers + "most owned", "most bought", "most sold", latest filings
  m/<id>.json  one manager: holdings, activity, 8 quarters of value
  owners.json  ticker -> [[manager id, % of portfolio, activity]] (for the stock page)
  cusip.json   CUSIP -> [ticker, name, security type] cache
"""
import gzip, json, os, re, sys, time, urllib.request, urllib.error
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, 'superinvestors')
UA = os.environ.get('SEC_USER_AGENT', 'SahamAnaliz research contact@sahamanaliz.com')
NQ = 8          # quarters kept per manager
TOP = 200       # holdings stored per manager (rest only counted)

# id, CIK (or several, newest first, when a manager moved to a new SEC registration), words that must appear in the SEC filer name, person (en), firm (en), person (fa), firm (fa), style, bio (fa)
MANAGERS = [
    ('buffett', 1067983, 'BERKSHIRE', 'Warren Buffett', 'Berkshire Hathaway', 'وارن بافت', 'برکشایر هاتاوی', 'ارزشی',
     'مشهورترین سرمایه‌گذار دنیا؛ برکشایر سهم شرکت‌های باکیفیت رو برای سال‌های طولانی نگه می‌داره. از ژانویه‌ی ۲۰۲۶ گرگ ایبل مدیرعامله و از سپتامبر ۲۰۲۶ هوارد بافت، پسر وارن، رئیس هیئت‌مدیره است. وارن بافت ۱ دسامبر ۲۰۲۶ در ۹۶ سالگی درگذشت.'),
    ('ackman', (2026053, 1336528), 'PERSHING', 'Bill Ackman', 'Pershing Square', 'بیل اکمن', 'پرشینگ اسکوئر', 'متمرکز / فعال',
     'پورتفوی خیلی متمرکز (معمولاً کمتر از ۱۲ سهم) از شرکت‌های بزرگ و ساده؛ گاهی برای تغییر مدیریت فشار میاره.'),
    ('burry', 1649339, 'SCION', 'Michael Burry', 'Scion Asset Management', 'مایکل بِری', 'سایون', 'ارزشی / مخالف‌جریان',
     'همون کسی که بحران ۲۰۰۸ رو پیش‌بینی کرد (فیلم Big Short). معاملاتش سریع و مخالف جریان بازاره. صندوقش در اواخر ۲۰۲۵ ثبتش رو پس گرفت، پس آخرین گزارش قدیمیه.'),
    ('lilu', 1709323, 'HIMALAYA', 'Li Lu', 'Himalaya Capital', 'لی لو', 'هیمالیا کپیتال', 'ارزشی',
     'مدیری که چارلی مانگر پولش رو بهش سپرده بود؛ فقط چند سهم رو با اطمینان بالا و برای مدت خیلی طولانی نگه می‌داره.'),
    ('smith', 1569205, 'FUNDSMITH', 'Terry Smith', 'Fundsmith', 'تری اسمیت', 'فاندزمیت', 'کیفیت',
     'شعارش «سهام خوب بخر، گرون نخر، هیچ کاری نکن». روی شرکت‌های با بازده سرمایه‌ی بالا و رشد پایدار تمرکز داره.'),
    ('pabrai', 1549575, 'DALAL', 'Mohnish Pabrai', 'Pabrai (Dalal Street)', 'مونیش پابرای', 'پابرای', 'ارزشی / متمرکز',
     'شاگرد سبک بافت و مانگر؛ شرط‌های کم و بزرگ روی سهم‌های خیلی ارزون. بخش بزرگی از پورتفوش خارج از آمریکاست که اینجا دیده نمیشه.'),
    ('klarman', 1061768, 'BAUPOST', 'Seth Klarman', 'Baupost Group', 'ست کلارمن', 'باپوست', 'ارزشی',
     'نویسنده‌ی کتاب افسانه‌ای Margin of Safety؛ خیلی محتاطه و فقط وقتی قیمت با حاشیه‌ی امن زیاد پایینه می‌خره.'),
    ('tepper', 1656456, 'APPALOOSA', 'David Tepper', 'Appaloosa', 'دیوید تپر', 'آپالوسا', 'رشد / فرصت‌طلب',
     'یکی از موفق‌ترین مدیران صندوق پوشش ریسک؛ وقتی بازار ترسیده با جسارت می‌خره. این روزها بیشتر روی تکنولوژی و چین.'),
    ('druck', 1536411, 'DUQUESNE', 'Stanley Druckenmiller', 'Duquesne Family Office', 'استنلی دراکن‌میلر', 'دوکین (دفتر خانوادگی دراکن‌میلر)', 'کلان / رشد',
     'شریک قدیمی سوروس و یکی از بهترین سابقه‌های بازدهی تاریخ؛ بر اساس روندهای کلان اقتصاد سریع جابه‌جا میشه.'),
    ('icahn', 921669, 'ICAHN', 'Carl Icahn', 'Icahn Capital', 'کارل آیکان', 'آیکان', 'فعال',
     'معروف‌ترین سرمایه‌گذار فعال (اکتیویست)؛ سهم بزرگ می‌خره و هیئت‌مدیره رو برای تغییر تحت فشار می‌ذاره.'),
    ('loeb', 1040273, 'THIRD POINT', 'Dan Loeb', 'Third Point', 'دن لوب', 'تِرد پوینت', 'فعال / رویدادمحور',
     'اکتیویست معروف با نامه‌های تند به مدیران شرکت‌ها؛ روی رویدادهایی مثل جداسازی و تغییر مدیریت سرمایه‌گذاری می‌کنه.'),
    ('coleman', 1167483, 'TIGER GLOBAL', 'Chase Coleman', 'Tiger Global', 'چیس کلمن', 'تایگر گلوبال', 'رشد / تکنولوژی',
     'از «توله‌ببرهای» جولین رابرتسون؛ روی شرکت‌های اینترنتی و نرم‌افزاری پررشد تمرکز داره.'),
    ('mandel', 1061165, 'LONE PINE', 'Stephen Mandel', 'Lone Pine Capital', 'استیون مندل', 'لون پاین', 'رشد',
     'یکی دیگه از شاگردهای تایگر؛ سهم‌های رشدی باکیفیت با مدیریت قوی.'),
    ('halvorsen', 1103804, 'VIKING', 'Andreas Halvorsen', 'Viking Global', 'آندریاس هالوورسن', 'وایکینگ گلوبال', 'رشد / بنیادی',
     'صندوق بزرگ با تحلیل بنیادی دقیق؛ پورتفوی متنوع از شرکت‌های بزرگ در همه‌ی بخش‌ها.'),
    ('laffont', 1135730, 'COATUE', 'Philippe Laffont', 'Coatue Management', 'فیلیپ لافون', 'کواتو', 'تکنولوژی',
     'متخصص سهام تکنولوژی؛ از اولین‌ها در هوش مصنوعی و نیمه‌هادی‌ها.'),
    ('dalio', 1350694, 'BRIDGEWATER', 'Ray Dalio', 'Bridgewater Associates', 'بریج‌واتر', 'بنیان‌گذار: ری دالیو', 'کلان',
     'بزرگ‌ترین صندوق پوشش ریسک دنیا که ری دالیو ساخت؛ دالیو از ۲۰۲۲ کنار رفته و صندوق رو تیم مدیریت جدید اداره می‌کنه. پورتفوی خیلی متنوع و بر پایه‌ی مدل‌های اقتصاد کلان.'),
    ('soros', 1029160, 'SOROS FUND', 'George Soros', 'Soros Fund Management', 'سوروس فاند', 'جورج سوروس / الکس سوروس', 'کلان',
     'جورج سوروس با شرط علیه پوند انگلیس معروف شد؛ امروز دفتر خانوادگیش رو پسرش الکس سوروس و تیم سرمایه‌گذاری اداره می‌کنن.'),
    ('gates', 1166559, 'GATES FOUNDATION', 'Bill Gates', 'Gates Foundation Trust', 'بیل گیتس', 'بنیاد گیتس', 'ارزشی / بلندمدت',
     'صندوق بنیاد بیل و ملیندا گیتس؛ سهم بزرگی از مایکروسافت و برکشایر و چند شرکت باثبات دیگه.'),
    ('gayner', 1096343, 'MARKEL', 'Tom Gayner', 'Markel Group', 'تام گینر', 'مارکل', 'کیفیت',
     'به «برکشایر کوچک» معروفه؛ شرکت‌های باکیفیت با مدیران صادق رو برای سال‌ها نگه می‌داره.'),
    ('watsa', 915191, 'FAIRFAX', 'Prem Watsa', 'Fairfax Financial', 'پرم واتسا', 'فیرفکس', 'ارزشی',
     'به «وارن بافت کانادا» معروفه؛ سرمایه‌گذاری ارزشی و مخالف جریان.'),
    ('munger', 783412, 'DAILY JOURNAL', 'Daily Journal', 'Daily Journal (Munger legacy)', 'دیلی ژورنال', 'میراث چارلی مانگر', 'ارزشی',
     'چارلی مانگر، شریک افسانه‌ای بافت، نوامبر ۲۰۲۳ درگذشت. این پورتفوی شرکت دیلی ژورناله که خودش ساخته بود و هنوز تقریباً دست‌نخورده مونده؛ پس «انتخاب‌های مانگر» رو نشون میده، نه تصمیم‌های امروز او.'),
    ('akre', 1112520, 'AKRE', 'Chuck Akre', 'Akre Capital', 'ایکر کپیتال', 'بنیان‌گذار: چاک ایکر', 'کیفیت',
     'چاک ایکر در ۲۰۲۰ مدیریت رو به جان نف و کریس سرونه سپرد و خودش کنار رفت؛ فلسفه همون «چارپایه‌ی سه‌پایه» مونده: کسب‌وکار عالی، مدیران عالی، و فرصت سرمایه‌گذاری مجدد.'),
    ('rochon', 1641864, 'GIVERNY', 'François Rochon', 'Giverny Capital', 'فرانسوا روشون', 'جیورنی', 'کیفیت',
     'مدیر کانادایی با سابقه‌ی بلند شکست دادن بازار؛ شرکت‌های باکیفیت با قیمت منطقی.'),
    ('marks', 949509, 'OAKTREE', 'Howard Marks', 'Oaktree Capital', 'هوارد مارکس', 'اوک‌تری', 'ارزشی / اعتباری',
     'نویسنده‌ی یادداشت‌های معروف و کتاب The Most Important Thing؛ اوک‌تری بیشتر در اوراق قرضه و دارایی‌های تحت فشار فعاله.'),
    ('elliott', 1791786, 'ELLIOTT', 'Paul Singer', 'Elliott Investment Management', 'پل سینگر', 'الیوت', 'فعال',
     'قدرتمندترین صندوق اکتیویست دنیا؛ در شرکت‌های بزرگ سهم می‌خره و برای تغییر استراتژی فشار میاره.'),
    ('valueact', 1418814, 'VALUEACT', 'Mason Morfit', 'ValueAct Capital', 'میسون مورفیت', 'ولیو اکت', 'فعال / ارزشی',
     'اکتیویست آرام؛ به جای جنگ با مدیریت، معمولاً با یه کرسی در هیئت‌مدیره همکاری می‌کنه. میسون مورفیت سال ۲۰۰۰ اولین تحلیلگر ولیو اکت شد، از ۲۰۱۷ مدیر ارشد سرمایه‌گذاری و از ۲۰۲۰ مدیرعامل صندوقه (از ۲۰۲۴ همراه با رابرت هیل). از مارس ۲۰۲۳ عضو هیئت‌مدیره‌ی سیلزفورسه و قبلاً عضو هیئت‌مدیره‌ی مایکروسافت هم بوده.'),
    ('peltz', 1345471, 'TRIAN', 'Nelson Peltz', 'Trian Fund Management', 'نلسون پلتز', 'ترایان', 'فعال',
     'اکتیویست معروف در شرکت‌های بزرگ مصرفی و صنعتی؛ معمولاً پورتفوی خیلی متمرکز.'),
    ('starboard', 1517137, 'STARBOARD', 'Jeff Smith', 'Starboard Value', 'جف اسمیت', 'استاربورد', 'فعال',
     'اکتیویستی که روی بهبود حاشیه‌ی سود و کارایی شرکت‌ها تمرکز داره.'),
    ('gerstner', 1541617, 'ALTIMETER', 'Brad Gerstner', 'Altimeter Capital', 'برد گرستنر', 'آلتیمیتر', 'تکنولوژی',
     'سرمایه‌گذار تکنولوژی؛ از حامیان بزرگ انویدیا و سهام هوش مصنوعی.'),
    ('wood', 1697748, 'ARK INVEST', 'Cathie Wood', 'ARK Investment', 'کتی وود', 'آرک اینوست', 'نوآوری',
     'روی نوآوری‌های بزرگ مثل هوش مصنوعی، رباتیک، ژنتیک و رمزارز سرمایه‌گذاری می‌کنه؛ پرنوسان و پرمعامله.'),
    ('polen', 1034524, 'POLEN', 'Dan Davidowitz', 'Polen Capital', 'دن دیویدوویتز', 'پولن کپیتال', 'رشد باکیفیت',
     'فقط شرکت‌هایی که سال‌ها رشد پایدار سود با ترازنامه‌ی قوی داشتن.'),
    ('nygren', 813917, 'HARRIS ASSOCIATES', 'Bill Nygren', 'Harris Associates (Oakmark)', 'بیل نایگرن', 'هریس / اوک‌مارک', 'ارزشی',
     'مدیر صندوق‌های معروف اوک‌مارک؛ سهام ارزون نسبت به ارزش ذاتی.'),
    ('sequoia', 1720792, 'RUANE', 'Ruane Cunniff', 'Sequoia Fund (Ruane Cunniff)', 'روان کانیف', 'صندوق سکویا', 'کیفیت',
     'صندوقی که بافت در دهه‌ی ۷۰ به سرمایه‌گذارهاش پیشنهاد داد؛ پورتفوی متمرکز از شرکت‌های عالی.'),
    ('russo', 860643, 'GARDNER RUSSO', 'Thomas Russo', 'Gardner Russo & Quinn', 'تامس روسو', 'گاردنر روسو', 'کیفیت / جهانی',
     'برندهای جهانی مصرفی که ده‌ها سال رشد می‌کنن؛ سهم‌ها رو خیلی طولانی نگه می‌داره.'),
    ('bloomstran', 1115373, 'SEMPER AUGUSTUS', 'Chris Bloomstran', 'Semper Augustus', 'کریس بلومستران', 'سمپر آگوستوس', 'ارزشی',
     'از بهترین تحلیلگرهای برکشایر؛ پورتفوی متمرکز و نامه‌های سالانه‌ی خیلی مفصل.'),
    ('firsteagle', 1325447, 'FIRST EAGLE', 'First Eagle', 'First Eagle Investment', 'فرست ایگل', 'فرست ایگل', 'ارزشی / محافظه‌کار',
     'سرمایه‌گذاری محتاطانه با حاشیه‌ی امن؛ همیشه بخشی رو در طلا نگه می‌داره.'),
    ('tweedy', 732905, 'TWEEDY', 'Tweedy, Browne', 'Tweedy, Browne', 'تویدی براون', 'تویدی براون', 'ارزشی',
     'یکی از قدیمی‌ترین شرکت‌های سرمایه‌گذاری ارزشی به سبک بنجامین گراهام.'),
    ('hawkins', 807985, 'SOUTHEASTERN', 'Mason Hawkins', 'Southeastern Asset Management', 'میسون هاوکینز', 'ساوث‌ایسترن (لانگ‌لیف)', 'ارزشی',
     'مدیر صندوق‌های لانگ‌لیف؛ شرکت‌های خوب با قیمت حدود ۶۰٪ ارزش ذاتی.'),
    ('weitz', 883965, 'WEITZ', 'Wally Weitz', 'Weitz Investment', 'والی وایتز', 'وایتز', 'ارزشی',
     'سرمایه‌گذار ارزشی اهل اوماها، همشهری بافت.'),
    ('train', 1484150, 'LINDSELL', 'Nick Train', 'Lindsell Train', 'نیک ترین', 'لیندسل ترین', 'کیفیت',
     'مدیر انگلیسی با چرخش خیلی کم؛ برندهای قدرتمند و کسب‌وکارهای دیجیتال.'),
    ('altarock', 1631014, 'ALTAROCK', 'Mark Massey', 'AltaRock Partners', 'مارک مسی', 'آلتاراک', 'کیفیت / متمرکز',
     'پورتفوی خیلی متمرکز از چند شرکت عالی که سال‌ها نگه داشته میشن.'),
    ('durable', 1798849, 'DURABLE', 'Henry Ellenbogen', 'Durable Capital', 'هنری النبوگن', 'دیوربل کپیتال', 'رشد',
     'مدیر سابق تی‌رو پرایس؛ شرکت‌های پررشد که می‌تونن سال‌ها مرکب رشد کنن.'),
    ('sundheim', 1747057, 'D1 CAPITAL', 'Dan Sundheim', 'D1 Capital Partners', 'دن ساندهایم', 'دی‌وان کپیتال', 'رشد',
     'مدیر سابق وایکینگ؛ ترکیب سهام بورسی و شرکت‌های خصوصی.'),
    ('abrams', 1358706, 'ABRAMS CAPITAL', 'David Abrams', 'Abrams Capital', 'دیوید آبرامز', 'آبرامز کپیتال', 'ارزشی',
     'شاگرد ست کلارمن؛ کم حرف و صبور، با تمرکز روی حاشیه‌ی امن.'),
    ('hohn', 1647251, 'TCI FUND', 'Chris Hohn', 'TCI Fund Management', 'کریس هون', 'تی‌سی‌آی', 'کیفیت / فعال',
     'مدیر انگلیسی با یکی از بهترین بازدهی‌های دهه‌ی اخیر؛ چند شرکت انحصاری مثل فرودگاه‌ها و ویزا/مسترکارت.'),
    ('davis', 1036325, 'DAVIS SELECTED', 'Chris Davis', 'Davis Advisors', 'کریس دیویس', 'دیویس', 'ارزشی / رشد',
     'خانواده‌ای که سه نسل سرمایه‌گذاری بلندمدت کردن؛ تمرکز روی بانک‌ها و شرکت‌های باکیفیت.'),
    ('yacktman', 905567, 'YACKTMAN', 'Yacktman', 'Yacktman Asset Management', 'یکتمن', 'یکتمن', 'ارزشی / کیفیت',
     'شرکت‌های باکیفیت و کم‌ریسک با قیمت مناسب؛ خیلی محافظه‌کار.'),
    ('pzena', 1027796, 'PZENA', 'Richard Pzena', 'Pzena Investment', 'ریچارد پزنا', 'پزنا', 'ارزشی عمیق',
     'سهام خیلی ارزون که بازار ازشون ناامید شده؛ سبک ارزشی عمیق.'),
    ('dodge', 200217, 'DODGE', 'Dodge & Cox', 'Dodge & Cox', 'داج اند کاکس', 'داج اند کاکس', 'ارزشی',
     'یکی از قدیمی‌ترین مدیران صندوق آمریکا (از ۱۹۳۰)؛ ارزشی و بلندمدت.'),
    ('greenberg', 1553733, 'BRAVE WARRIOR', 'Glenn Greenberg', 'Brave Warrior Advisors', 'گلن گرینبرگ', 'بریو واریر', 'متمرکز',
     'پورتفوی خیلی متمرکز از حدود ده شرکت که عمیق می‌شناسه.'),
    ('gabelli', 807249, 'GAMCO', 'Mario Gabelli', 'GAMCO Investors', 'ماریو گابلی', 'گمکو', 'ارزشی',
     'سرمایه‌گذار ارزشی قدیمی با تمرکز روی شرکت‌های رسانه‌ای و صنعتی و موقعیت‌های ادغام.'),
    # added Nov 2026 (well-known managers, mostly from Dataroma's list)
    ('miller', 1135778, 'MILLER VALUE', 'Bill Miller', 'Miller Value Partners', 'بیل میلر', 'میلر ولیو', 'ارزشی / مخالف‌جریان',
     'تنها مدیری که ۱۵ سال پشت سر هم شاخص اس‌اند‌پی ۵۰۰ رو شکست داد؛ از اولین خریدارهای بزرگ آمازون و بیت‌کوین.'),
    ('spier', (1953324, 1404599), 'AQUAMARINE', 'Guy Spier', 'Aquamarine', 'گای اسپیر', 'آکوامارین', 'ارزشی',
     'نویسنده‌ی کتاب «تحصیلات یک سرمایه‌گذار ارزشی»؛ همونی که با مونیش پابرای ۶۵۰ هزار دلار برای ناهار با بافت داد. پورتفوی کم‌تحرک و متمرکز.'),
    ('einhorn', 1489933, 'DME', 'David Einhorn', 'Greenlight (DME Capital)', 'دیوید آینهورن', 'گرین‌لایت', 'ارزشی / فروش استقراضی',
     'با شرط علیه بانک لیمن برادرز قبل از بحران ۲۰۰۸ معروف شد؛ سهام ارزون می‌خره و سهام گرون رو استقراضی می‌فروشه.'),
    ('cooperman', 898382, 'COOPERMAN', 'Leon Cooperman', 'Omega Family Office', 'لئون کوپرمن', 'دفتر خانوادگی اومگا', 'ارزشی',
     'مدیر سابق گلدمن ساکس که صندوق اومگا رو ساخت؛ حالا پول خودش رو در سهام ارزون و پرسود مدیریت می‌کنه.'),
    ('berkowitz', 1056831, 'FAIRHOLME', 'Bruce Berkowitz', 'Fairholme Capital', 'بروس برکوویتز', 'فیرهولم', 'متمرکز / مخالف‌جریان',
     'یکی از متمرکزترین پورتفوهای آمریکا؛ سال‌ها بخش بزرگی از پولش در یک سهم (سنت جو) بوده.'),
    ('greenblatt', 1510387, 'GOTHAM', 'Joel Greenblatt', 'Gotham Asset Management', 'جوئل گرینبلات', 'گاتهام', 'ارزشی / کمی',
     'نویسنده‌ی «کتاب کوچکی که بازار را شکست می‌دهد» و صاحب «فرمول جادویی»؛ صدها سهم ارزون و باکیفیت رو با مدل انتخاب می‌کنه.'),
    ('ainslie', 934639, 'MAVERICK', 'Lee Ainslie', 'Maverick Capital', 'لی اینزلی', 'ماوریک', 'رشد / بنیادی',
     'از «توله‌ببرهای» جولین رابرتسون؛ تحلیل بنیادی دقیق روی شرکت‌های بزرگ.'),
    ('duan', 1759760, 'H&H', 'Duan Yongping', 'H&H International', 'دوآن یونگ‌پینگ', 'اچ‌اند‌اچ', 'ارزشی / متمرکز',
     'به «بافت چین» معروفه؛ کارآفرین چینی که ناهار با بافت رو خرید و پورتفویی خیلی متمرکز، بیشتر اپل، داره.'),
    ('grantham', 1352662, 'GRANTHAM', 'Jeremy Grantham', 'GMO', 'جرمی گرانتام', 'جی‌ام‌او', 'ارزشی / کلان',
     'به هشدار درباره‌ی حباب‌ها معروفه (۲۰۰۰ و ۲۰۰۸)؛ روی ارزش‌گذاری بلندمدت و سهام باکیفیت تمرکز داره.'),
    ('romick', 1377581, 'FIRST PACIFIC', 'Steven Romick', 'FPA', 'استیون رومیک', 'اف‌پی‌ای', 'ارزشی / انعطاف‌پذیر',
     'مدیر صندوق معروف «کرسنت»؛ هر جا ارزش ببینه سرمایه‌گذاری می‌کنه و اگه چیز ارزونی نباشه نقد نگه می‌داره.'),
    ('chou', 1389403, 'CHOU', 'Francis Chou', 'Chou Associates', 'فرانسیس چو', 'چو اسوشیتس', 'ارزشی عمیق',
     'مدیر کانادایی به سبک بنجامین گراهام؛ سهام خیلی ارزون و تحت فشار.'),
    ('kahn', 1039565, 'KAHN', 'Thomas Kahn', 'Kahn Brothers', 'تامس کان', 'کان برادرز', 'ارزشی',
     'شرکتی که اروینگ کان، شاگرد مستقیم بنجامین گراهام، ساخت؛ سرمایه‌گذاری ارزشی کلاسیک.'),
    ('jensen', 1106129, 'JENSEN', 'Jensen', 'Jensen Investment Management', 'جنسن', 'جنسن', 'کیفیت',
     'فقط شرکت‌هایی که ده سال پشت سر هم بازده حقوق صاحبان سهام بالای ۱۵٪ داشتن.'),
    ('ako', 1376879, 'AKO', 'Nicolai Tangen', 'AKO Capital', 'نیکلای تانگن', 'آکو کپیتال', 'کیفیت',
     'صندوقی که نیکلای تانگن ساخت (او حالا مدیر صندوق ثروت ملی نروژه)؛ شرکت‌های باکیفیت اروپایی و آمریکایی.'),
    ('kantesaria', 1697868, 'VALLEY FORGE', 'Dev Kantesaria', 'Valley Forge Capital', 'دو کانتساریا', 'ولی فورج', 'کیفیت / متمرکز',
     'پورتفوی خیلی متمرکز از چند شرکت انحصاری مثل مودیز و ویزا؛ تقریباً هیچ معامله‌ای نمی‌کنه.'),
    ('triplefrond', 1454502, 'TRIPLE FROND', 'Triple Frond', 'Triple Frond Partners', 'تریپل فراند', 'تریپل فراند', 'کیفیت / متمرکز',
     'صندوق کوچک و متمرکز با سابقه‌ی خوب؛ چند شرکت عالی برای مدت طولانی.'),
    ('hong', 1766908, 'SHAWSPRING', 'Dennis Hong', 'ShawSpring Partners', 'دنیس هونگ', 'شاواسپرینگ', 'رشد باکیفیت',
     'شرکت‌های پررشد با مزیت رقابتی قوی؛ بیشتر نرم‌افزار و اینترنت.'),
    ('rolfe', 859804, 'WEDGEWOOD', 'David Rolfe', 'Wedgewood Partners', 'دیوید رولف', 'ودجوود', 'رشد باکیفیت',
     'پورتفوی متمرکز از حدود ۲۰ شرکت باکیفیت با رشد پایدار.'),
    ('torray', 98758, 'TORRAY', 'Robert Torray', 'Torray', 'رابرت توری', 'توری', 'ارزشی',
     'سرمایه‌گذار ارزشی قدیمی؛ شرکت‌های بزرگ و باثبات.'),
    ('cantillon', 1279936, 'CANTILLON', 'William von Mueffling', 'Cantillon Capital', 'ویلیام فون موفلینگ', 'کانتیلون', 'کیفیت',
     'شرکت‌های جهانی باکیفیت با مدیران قوی؛ نگهداری طولانی.'),
    ('mairs', 1070134, 'MAIRS', 'Mairs & Power', 'Mairs & Power', 'میرز اند پاور', 'میرز اند پاور', 'کیفیت / محلی',
     'شرکت قدیمی اهل مینه‌سوتا؛ بیشتر سهام شرکت‌های همون منطقه رو برای سال‌ها نگه می‌داره.'),
    ('thirdavenue', 1099281, 'THIRD AVENUE', 'Third Avenue', 'Third Avenue Management', 'تِرد اونیو', 'تِرد اونیو', 'ارزشی عمیق',
     'صندوقی که مارتی ویتمن ساخت؛ سهام خیلی ارزون با ترازنامه‌ی قوی.'),
    ('wachenheim', 846222, 'GREENHAVEN', 'Edgar Wachenheim', 'Greenhaven Associates', 'ادگار واکنهایم', 'گرین‌هیون', 'ارزشی',
     'نویسنده‌ی کتاب «سرمایه‌گذاری با عقل سلیم»؛ سهام ارزون شرکت‌های صنعتی و مصرفی.'),
    ('burn', 820124, 'SOUND SHORE', 'Harry Burn', 'Sound Shore Management', 'هری برن', 'ساوند شور', 'ارزشی',
     'سهام ارزون شرکت‌های بزرگ آمریکایی؛ سبک ارزشی آرام و بلندمدت.'),
    ('armitage', 1581811, 'EGERTON', 'John Armitage', 'Egerton Capital', 'جان آرمیتج', 'اجرتون', 'کیفیت',
     'مدیر انگلیسی با پورتفوی متمرکز از شرکت‌های باکیفیت جهانی.'),
    ('tarasoff', 1766504, 'GREENLEA', 'Josh Tarasoff', 'Greenlea Lane Capital', 'جاش تاراسوف', 'گرینلی لین', 'کیفیت / متمرکز',
     'چند شرکت عالی که می‌تونن ده‌ها سال رشد کنن؛ تقریباً هیچ وقت نمی‌فروشه.'),
    ('lou', 1631664, 'PUNCH CARD', 'Norbert Lou', 'Punch Card Management', 'نوربرت لو', 'پانچ کارت', 'متمرکز',
     'اسم صندوقش از توصیه‌ی بافته: «انگار فقط ۲۰ بار در عمرت حق خرید داری». خیلی متمرکز.'),
    ('dorsey', 1671657, 'DORSEY', 'Pat Dorsey', 'Dorsey Asset Management', 'پت دورسی', 'دورسی', 'کیفیت',
     'نویسنده‌ی کتاب «مزیت رقابتی کوچک» و مدیر سابق تحقیقات مورنینگ‌استار؛ فقط شرکت‌های دارای خندق اقتصادی.'),
    ('lawrence', 1657335, 'OAKCLIFF', 'Bryan Lawrence', 'Oakcliff Capital', 'برایان لارنس', 'اوک‌کلیف', 'ارزشی / متمرکز',
     'پورتفوی کوچک و متمرکز از شرکت‌هایی با قیمت مناسب.'),
    ('rogers', 936753, 'ARIEL', 'John Rogers', 'Ariel Investments', 'جان راجرز', 'آریل', 'ارزشی',
     'شعارش «آهسته و پیوسته برنده‌ی مسابقه است»؛ سهام شرکت‌های کوچک و متوسط ارزون.'),
    ('ketterer', 1165797, 'CAUSEWAY', 'Sarah Ketterer', 'Causeway Capital', 'سارا کترر', 'کازوی', 'ارزشی / جهانی',
     'سهام ارزون جهانی، بیشتر خارج از آمریکا.'),
    ('baillie', 1088875, 'BAILLIE', 'Baillie Gifford', 'Baillie Gifford', 'بیلی گیفورد', 'بیلی گیفورد', 'رشد',
     'صندوق قدیمی اسکاتلندی و از اولین سرمایه‌گذارهای بزرگ تسلا، آمازون و انویدیا؛ رشد بلندمدت.'),
    ('rosenstein', (1998597, 1159159), 'JANA', 'Barry Rosenstein', 'Jana Partners', 'بری روزنستاین', 'جانا', 'فعال',
     'اکتیویست معروف؛ سهم می‌خره و برای فروش یا تغییر استراتژی شرکت فشار میاره.'),
    ('sacerdote', 1387322, 'WHALE ROCK', 'Alex Sacerdote', 'Whale Rock Capital', 'الکس ساکردوته', 'ویل راک', 'تکنولوژی',
     'صندوق متخصص تکنولوژی؛ نرم‌افزار، اینترنت و نیمه‌هادی.'),
    ('hillman', 1314620, 'HILLMAN CAPITAL', 'Mark Hillman', 'Hillman Capital', 'مارک هیلمن', 'هیلمن', 'ارزشی',
     'شرکت‌های بزرگ با مزیت رقابتی، وقتی موقتاً ارزون شدن.'),
]


# Large institutions and asset managers (shown on the English site stockanaliz.com only). Written to separate files
# (index_inst.json, owners_inst.json), so the Farsi site's index.json / owners.json do not change. Same tuple layout as
# MANAGERS; the Farsi fields are unused.
INSTITUTIONS = [
    ('i-vanguard', 102909, 'VANGUARD', 'Vanguard', 'The Vanguard Group', '', '', 'Index / Asset manager',
     'The largest mutual fund and ETF provider in the US. Its holdings mostly mirror the market, because most of its money sits in index funds.'),
    ('i-blackrock', (2012383, 1364742), 'BLACKROCK', 'BlackRock', 'BlackRock, Inc.', '', '', 'Index / Asset manager',
     "The world's largest asset manager and the company behind iShares ETFs; like Vanguard, its holdings largely track the market."),
    ('i-statestreet', 93751, 'STATE STREET', 'State Street', 'State Street Corporation', '', '', 'Index / Asset manager',
     'Custody bank and asset manager behind the SPDR ETFs, including SPY, the oldest S&P 500 ETF.'),
    ('i-fidelity', 315066, 'FMR', 'Fidelity', 'FMR LLC (Fidelity Investments)', '', '', 'Asset manager',
     'Fidelity Investments, one of the biggest active fund managers, known for funds such as Contrafund.'),
    ('i-capitalgroup', 1422848, 'CAPITAL RESEARCH', 'Capital Group', 'Capital Research Global Investors', '', '', 'Asset manager',
     'Part of Capital Group, the active manager behind the American Funds family.'),
    ('i-troweprice', 80255, 'ROWE', 'T. Rowe Price', 'T. Rowe Price Associates', '', '', 'Growth / Asset manager',
     'Baltimore-based active manager with a long tradition of growth investing.'),
    ('i-geode', 1214717, 'GEODE', 'Geode Capital', 'Geode Capital Management', '', '', 'Index / Asset manager',
     "Runs many of Fidelity's index funds, so its portfolio closely follows the broad market."),
    ('i-wellington', 902219, 'WELLINGTON', 'Wellington', 'Wellington Management', '', '', 'Asset manager',
     "One of the oldest independent investment firms, managing money for Vanguard's active funds and pension plans."),
    ('i-jpmorgan', 19617, 'JPMORGAN', 'JPMorgan Chase', 'JPMorgan Chase & Co.', '', '', 'Bank',
     "America's largest bank; its 13F covers the stocks held by its asset and wealth management arms."),
    ('i-morganstanley', 895421, 'MORGAN STANLEY', 'Morgan Stanley', 'Morgan Stanley', '', '', 'Bank',
     'Investment bank and one of the largest wealth managers in the US.'),
    ('i-goldman', 886982, 'GOLDMAN', 'Goldman Sachs', 'The Goldman Sachs Group', '', '', 'Bank',
     'Global investment bank; its 13F reflects asset management and trading positions.'),
    ('i-bofa', 70858, 'BANK OF AMERICA', 'Bank of America', 'Bank of America Corporation', '', '', 'Bank',
     'Second-largest US bank, including Merrill Lynch wealth management.'),
    ('i-northerntrust', 73124, 'NORTHERN TRUST', 'Northern Trust', 'Northern Trust Corporation', '', '', 'Bank / Asset manager',
     'Chicago custody bank and asset manager for pension funds and wealthy families.'),
    ('i-invesco', 914208, 'INVESCO', 'Invesco', 'Invesco Ltd.', '', '', 'Asset manager',
     'Global asset manager behind the Invesco QQQ ETF that tracks the Nasdaq-100.'),
    ('i-renaissance', 1037389, 'RENAISSANCE', 'Renaissance Technologies', 'Renaissance Technologies', '', '', 'Quant',
     "The quant fund founded by mathematician Jim Simons, famous for the Medallion fund's returns."),
    ('i-citadel', 1423053, 'CITADEL', 'Citadel', 'Citadel Advisors (Ken Griffin)', '', '', 'Hedge fund',
     "Ken Griffin's multi-strategy hedge fund, one of the most profitable in history."),
    ('i-twosigma', 1179392, 'TWO SIGMA', 'Two Sigma', 'Two Sigma Investments', '', '', 'Quant',
     'A data- and technology-driven quant fund.'),
]

# order of the default "most famous" view on the page
FAME = ['buffett', 'ackman', 'druck', 'lilu', 'smith', 'burry', 'klarman', 'tepper', 'pabrai', 'icahn', 'munger', 'soros',
        'dalio', 'gates', 'wood', 'marks', 'loeb', 'coleman', 'gayner', 'watsa', 'akre', 'hohn', 'train', 'sequoia', 'elliott', 'peltz',
        'miller', 'einhorn', 'greenblatt', 'duan', 'spier', 'grantham', 'cooperman', 'baillie', 'dorsey', 'berkowitz']


def get(url, tries=4, data=None, headers=None):
    h = {'User-Agent': UA, 'Accept-Encoding': 'gzip'}
    h.update(headers or {})
    for i in range(tries):
        try:
            req = urllib.request.Request(url, data=data, headers=h)
            with urllib.request.urlopen(req, timeout=60) as r:
                b = r.read()
                if r.headers.get('Content-Encoding') == 'gzip':
                    b = gzip.decompress(b)
                return b
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            if e.code == 429:
                time.sleep(15 * (i + 1))
                continue
            time.sleep(2 * (i + 1))
        except Exception:
            time.sleep(2 * (i + 1))
    return None


_last = [0.0]
DEBUG = {}


def sec(url):
    dt = time.time() - _last[0]
    if dt < 0.13:  # SEC asks for at most 10 requests per second
        time.sleep(0.13 - dt)
    _last[0] = time.time()
    return get(url)


def local(tag):
    return tag.rsplit('}', 1)[-1]


def parse_table(xml):
    rows = []
    root = ET.fromstring(xml)
    for it in root.iter():
        if local(it.tag) != 'infoTable':
            continue
        d = {}
        for c in it.iter():
            k = local(c.tag)
            if k in ('nameOfIssuer', 'titleOfClass', 'cusip', 'value', 'sshPrnamt', 'sshPrnamtType', 'putCall'):
                d[k] = (c.text or '').strip()
        rows.append(d)
    return rows


ACC_DIR = os.path.join(OUT, 'acc')  # filings never change, so each parsed filing is kept here between runs
ACC_STATS = Counter()


def acc_cache(kind, acc, fn):
    p = os.path.join(ACC_DIR, '%s-%s.json.gz' % (kind, acc))
    try:
        with gzip.open(p, 'rt', encoding='utf-8') as fh:
            ACC_STATS['hit'] += 1
            return json.load(fh)
    except Exception:
        pass
    v = fn()
    ACC_STATS['miss'] += 1
    if v:
        os.makedirs(ACC_DIR, exist_ok=True)
        with gzip.open(p, 'wt', encoding='utf-8') as fh:
            json.dump(v, fh, separators=(',', ':'), ensure_ascii=False)
    return v


def amendment_type(cik, acc):
    return acc_cache('t', acc, lambda: _amendment_type(cik, acc))


def info_table(cik, acc):
    return acc_cache('r', acc, lambda: _info_table(cik, acc))


def _amendment_type(cik, acc):
    b = sec('https://www.sec.gov/Archives/edgar/data/%d/%s/primary_doc.xml' % (cik, acc.replace('-', '')))
    if not b:
        return 'RESTATEMENT'
    m = re.search(rb'<(?:\w+:)?amendmentType>\s*([^<]+)<', b)
    return m.group(1).decode().strip().upper() if m else 'RESTATEMENT'


def _info_table(cik, acc):
    base ='https://www.sec.gov/Archives/edgar/data/%d/%s/' % (cik, acc.replace('-', ''))
    b = sec(base + 'index.json')
    if not b:
        return None
    items = json.loads(b).get('directory', {}).get('item', [])
    xs = [i for i in items if i['name'].lower().endswith('.xml') and i['name'].lower() != 'primary_doc.xml']
    if not xs:
        return None
    xs.sort(key=lambda i: (('info' in i['name'].lower() or 'table' in i['name'].lower()), int(i.get('size') or 0)), reverse=True)
    x = sec(base + xs[0]['name'])
    return parse_table(x) if x else None


def num(s):
    try:
        return float(str(s).replace(',', ''))
    except ValueError:
        return 0.0


def quarter_rows(rows, filed):
    """Sum rows per CUSIP. Returns {cusip: {...}} for shares (common/ADR/ETF) and options separately."""
    eq, opt = {}, {}
    for r in rows:
        cu = (r.get('cusip') or '').upper().strip()
        if not cu:
            continue
        v, n = num(r.get('value')), num(r.get('sshPrnamt'))
        pc = (r.get('putCall') or '').strip().upper()
        if pc:
            o = opt.setdefault((cu, pc), {'cusip': cu, 'pc': pc, 'name': r.get('nameOfIssuer'), 'v': 0.0, 'n': 0.0})
            o['v'] += v; o['n'] += n
            continue
        if (r.get('sshPrnamtType') or 'SH').upper() != 'SH':
            continue  # bonds / notes
        o = eq.setdefault(cu, {'cusip': cu, 'name': r.get('nameOfIssuer'), 'cls': r.get('titleOfClass'), 'v': 0.0, 'n': 0.0})
        o['v'] += v; o['n'] += n
    # values were reported in thousands of dollars before 2023
    mult = 1000.0 if filed < '2023-01-03' else 1.0
    px = sorted(o['v'] / o['n'] for o in eq.values() if o['n'] > 0 and o['v'] > 0)
    if mult == 1.0 and px and px[len(px) // 2] < 0.5:
        mult = 1000.0  # filer still reports in thousands
    for o in list(eq.values()) + list(opt.values()):
        o['v'] *= mult
    return eq, opt


def load_manager(m, nq=NQ):
    mid, word = m[0], m[2]
    ciks = m[1] if isinstance(m[1], (tuple, list)) else (m[1],)
    fs, name = [], ''
    for cik in ciks:
        b = sec('https://data.sec.gov/submissions/CIK%010d.json' % cik)
        if not b:
            print('::warning::%s: no SEC submissions (CIK %d)' % (mid, cik)); continue
        j = json.loads(b)
        nm = j.get('name') or ''
        if word.upper() not in nm.upper():
            print('::warning::%s: CIK %d is "%s" - expected %s, skipped' % (mid, cik, nm, word)); continue
        name = name or nm
        rc = j['filings']['recent']
        fs += [dict(form=rc['form'][i], acc=rc['accessionNumber'][i], filed=rc['filingDate'][i], period=rc['reportDate'][i], cik=cik)
               for i in range(len(rc['form'])) if rc['form'][i] in ('13F-HR', '13F-HR/A')]
    fs.sort(key=lambda f: f['filed'], reverse=True)
    if not fs:
        print('::warning::%s: no 13F filings' % mid); return None
    periods = sorted({f['period'] for f in fs if f['form'] == '13F-HR'}, reverse=True)[:nq]
    Q = []
    for p in periods:
        group = sorted([f for f in fs if f['period'] == p], key=lambda f: f['filed'])
        orig = [f for f in group if f['form'] == '13F-HR']
        base = orig[-1]
        rows = info_table(base['cik'], base['acc']) or []
        filed = base['filed']
        for a in [f for f in group if f['form'] == '13F-HR/A' and f['filed'] >= base['filed']]:
            t = amendment_type(a['cik'], a['acc'])
            ar = info_table(a['cik'], a['acc']) or []
            if not ar:
                continue
            rows = ar if t.startswith('RESTATEMENT') else rows + ar
            filed = a['filed']
        eq, opt = quarter_rows(rows, base['filed'])
        Q.append({'period': p, 'filed': filed, 'first_filed': base['filed'], 'eq': eq, 'opt': opt})
    DEBUG[mid] = {'sec': name, 'forms': [[f['form'], f['period'], f['filed']] for f in fs[:6]]}
    print('%s: %s, %d quarters, latest %s (%d positions)' % (mid, name, len(Q), Q[0]['period'] if Q else '-', len(Q[0]['eq']) if Q else 0))
    return {'m': m, 'sec_name': name, 'Q': Q}


# ------------------------------------------------------------------ CUSIP -> ticker
def figi(cusips, cache):
    todo = [c for c in cusips if c not in cache]
    print('OpenFIGI: %d new CUSIPs (%d cached)' % (len(todo), len(cache)))
    key = os.environ.get('OPENFIGI_KEY')
    step, pause = (100, 0.3) if key else (10, 2.6)
    hdr = {'Content-Type': 'application/json'}
    if key:
        hdr['X-OPENFIGI-APIKEY'] = key
    for i in range(0, len(todo), step):
        chunk = todo[i:i + step]
        body = json.dumps([{'idType': 'ID_CUSIP', 'idValue': c, 'exchCode': 'US'} for c in chunk]).encode()
        b = get('https://api.openfigi.com/v3/mapping', data=body, headers=hdr, tries=6)
        time.sleep(pause)
        if not b:
            continue
        for c, res in zip(chunk, json.loads(b)):
            d = (res.get('data') or [None])[0] if isinstance(res, dict) else None
            if d and d.get('ticker'):
                cache[c] = [d['ticker'].replace('/', '-').upper(), d.get('name') or '', d.get('securityType') or '']
            elif isinstance(res, dict) and 'error' in res and 'No identifier' in str(res.get('error')):
                cache[c] = [None, '', '']
    # second pass for misses (foreign-domiciled CUSIPs etc.): any exchange, keep a US listing if there is one
    US = ('US', 'UN', 'UW', 'UQ', 'UA', 'UR', 'UP', 'UV', 'UF')
    miss = [c for c in cusips if c in cache and not cache[c][0] and len(cache[c]) < 4]
    print('OpenFIGI retry: %d' % len(miss))
    for i in range(0, len(miss), step):
        chunk = miss[i:i + step]
        body = json.dumps([{'idType': 'ID_CUSIP', 'idValue': c} for c in chunk]).encode()
        b = get('https://api.openfigi.com/v3/mapping', data=body, headers=hdr, tries=6)
        time.sleep(pause)
        if not b:
            continue
        for c, res in zip(chunk, json.loads(b)):
            ds = (res.get('data') or []) if isinstance(res, dict) else []
            us = [d for d in ds if d.get('exchCode') in US and d.get('ticker')]
            if us:
                d = us[0]
                cache[c] = [d['ticker'].replace('/', '-').upper(), d.get('name') or '', d.get('securityType') or '']
            elif isinstance(res, dict) and ('data' in res or 'No identifier' in str(res.get('error'))):
                cache[c] = [None, (ds[0].get('name') if ds else '') or '', '', 1]
    return cache


def norm(s):
    s = re.sub(r'[^A-Z0-9 ]', ' ', (s or '').upper())
    s = re.sub(r'\b(INC|CORP|CORPORATION|CO|COMPANY|LTD|LIMITED|PLC|PUB|HOLDINGS?|HLDGS?|HLDNGS|GROUP|GRP|THE|CL|CLASS|A|B|C|NEW|DEL|COM|SA|NV|N V|AG|SE|SPONSORED|ADR|ADS|IRELAND|INTL|INTERNATIONAL|INTERNATION)\b', ' ', s)
    return ' '.join(s.split())


# ------------------------------------------------------------------ main
def main(MANAGERS=MANAGERS, tag='', nq=NQ, top_map=None):
    """tag='' builds the super investors (both sites); tag='_inst' the large institutions (English site only, separate files)."""
    os.makedirs(os.path.join(OUT, 'm'), exist_ok=True)
    idx = json.load(open(os.path.join(ROOT, 'data', 'index.json')))
    aliases = json.load(open(os.path.join(ROOT, 'data', 'aliases.json')))
    universe = {r['t'] for r in idx}
    names_by_t = {r['t']: r['n'] for r in idx}
    byname = {}
    byname2 = {}
    for r in idx:
        byname.setdefault(norm(r['n']), r['t'])
        k2 = ' '.join(norm(r['n']).split()[:2])
        byname2[k2] = r['t'] if k2 not in byname2 else None  # only unique prefixes
    try:
        cache = json.load(open(os.path.join(OUT, 'cusip.json')))
    except Exception:
        cache = {}

    data = []
    for m in MANAGERS:
        try:
            d = load_manager(m, nq)
        except Exception as e:  # one bad filing must not stop the rest
            print('::warning::%s failed: %s' % (m[0], str(e)[:200])); d = None
        if d and d['Q']:
            data.append(d)
    if len(data) < len(MANAGERS) // 2:
        sys.exit('too few managers loaded (%d) - not publishing' % len(data))

    cus = set()
    for d in data:
        for q in d['Q'][:2]:
            # institutions hold thousands of stocks: map only their largest positions (the page shows the top 200)
            cus.update(q['eq'].keys() if top_map is None else sorted(q['eq'], key=lambda c: -q['eq'][c]['v'])[:top_map])
            cus.update(k[0] for k in q['opt'].keys())
        for q in d['Q'][2:]:
            cus.update(sorted(q['eq'], key=lambda c: -q['eq'][c]['v'])[:40])
    figi(sorted(cus), cache)
    json.dump(cache, open(os.path.join(OUT, 'cusip.json'), 'w'), separators=(',', ':'))

    def ticker(cu, name):
        c = cache.get(cu)
        t = c[0] if c else None
        if t:
            if t not in universe:
                t = aliases.get(t, t)
            if t not in universe and t.replace('-', '') in universe:
                t = t.replace('-', '')
            return t
        k = norm(name)
        if k in byname:
            return byname[k]
        k2 = ' '.join(k.split()[:2])
        return byname2.get(k2) if len(k2) >= 6 else None

    # Dec 2026: 13F short names that read badly on the pages (cut off mid-word); shown under their common name
    SHORT_FIX = {'SPACE EXPLORATION TECHN-CL A': 'SpaceX', 'SPACE EXPLORATION TECHN': 'SpaceX'}

    def title(s):
        # SEC issuer names carry suffixes such as "WALT DISNEY CO/THE" or "XYZ INC/DE"; drop them before casing
        s = re.sub(r'\s*/\s*(?:THE|DE|DEL|MD|NV|NY|NJ|PA|VA|TX|CA|MN|WA|OH|MA|NEW)?\s*/?\s*$', '', (s or '').strip(), flags=re.I)
        s = re.sub(r'[-\s]+SPONS(?:ORED)?\s+ADR$', ' ADR', s, flags=re.I)   # "NOVO-NORDISK A/S-SPONS ADR"
        k = s.upper().strip()
        if k in SHORT_FIX:
            return SHORT_FIX[k]
        # 23 Dec 2026: share-class tails ("ECHOSTAR CORP-A", "BERKSHIRE HATHAWAY INC-CL B") are shown by the ticker
        # anyway, and hyphenated names were cased as "Coca-cola"; "COS" (companies) stayed upper case ("Lowe's COS Inc")
        s = re.sub(r'\s*-\s*(?:CL(?:ASS)?\s*)?[A-C]$', '', s, flags=re.I)

        def cap(w):
            if (len(w) <= 3 and w.isupper() and w not in ('INC', 'COM', 'NEW', 'THE', 'CO', 'COS')) or ('&' in w and len(w) <= 5):
                return w
            if w.upper() == 'A/S':
                return 'A/S'
            return '-'.join(p_.capitalize() for p_ in w.split('-'))
        return ' '.join(cap(w) for w in (s or '').split())

    # Corporate reorganisations that swap the CUSIP of the same listed share (holders keep their shares).
    # Without this, every holder shows a fake "sold" of the old CUSIP and a fake "new" buy of the new one.
    REMAP = {'30231G102': '30233Q108'}  # Exxon Mobil Corp -> ExxonMobil Holdings Corp (XOM), 2026
    for d in data:
        for q in d['Q']:
            for old_cu, new_cu in REMAP.items():
                o = q['eq'].pop(old_cu, None)
                if not o:
                    continue
                x = q['eq'].get(new_cu)
                if x:
                    x['v'] += o['v']; x['n'] += o['n']
                else:
                    o['cusip'] = new_cu; q['eq'][new_cu] = o

    SAME = {'GOOG': 'GOOGL', 'BRK-A': 'BRK-B', 'FOX': 'FOXA', 'NWS': 'NWSA', 'FWONK': 'FWONA', 'LBRDA': 'LBRDK', 'LSXMK': 'LSXMA', 'UHAL': 'UHAL-B', 'HEI-A': 'HEI'}
    latest_all = max(d['Q'][0]['period'] for d in data)
    summary, owners, act_all = [], defaultdict(list), []
    for d in data:
        m, Q = d['m'], d['Q']
        mid = m[0]
        tot = [sum(o['v'] for o in q['eq'].values()) for q in Q]
        cur, prev = Q[0], (Q[1] if len(Q) > 1 else None)
        T0 = tot[0] or 1
        # shares history per CUSIP (split-adjusted backwards)
        hold = []
        for cu, o in sorted(cur['eq'].items(), key=lambda kv: -kv[1]['v']):
            p = prev['eq'].get(cu) if prev else None
            n, pn = o['n'], (p['n'] if p else 0.0)
            px = o['v'] / n if n else None
            ppx = p['v'] / p['n'] if p and p['n'] else None
            split = 1
            if pn and px and ppx:
                r, pr = n / pn, px / ppx
                for k in (2, 3, 4, 5, 6, 8, 10, 15, 20, 25, 30, 40, 50):
                    if abs(r / k - 1) < 0.08 and abs(r * pr - 1) < 0.4 and pr < 0.75:
                        split = k; break
                    if abs(r * k - 1) < 0.08 and abs(r * pr - 1) < 0.4 and pr > 1.4:
                        split = 1.0 / k; break
            pa = pn * split
            if not prev:
                act, ch = '', None
            elif pa <= 0:
                act, ch = 'new', None
            elif n > pa * 1.005:
                act, ch = 'add', n / pa - 1
            elif n < pa * 0.995:
                act, ch = 'cut', 1 - n / pa
            else:
                act, ch = '', 0.0
            eff = ((n - pa) * px / T0) if (px and prev) else None
            hs = []
            for q in Q[:NQ]:
                x = q['eq'].get(cu)
                hs.append(round(x['n']) if x else 0)
            t = ticker(cu, o['name'])
            hold.append({'t': t, 'n': title(cache.get(cu, [None, ''])[1] or o['name']) if cache.get(cu, [None, ''])[1] else title(o['name']),
                         'cu': cu, 'sh': round(n), 'v': round(o['v']), 'w': round(o['v'] / T0, 5), 'px': round(px, 2) if px else None,
                         'a': act, 'c': round(ch, 4) if ch is not None else None, 'e': round(eff, 5) if eff is not None else None,
                         'u': 1 if t in universe else 0, 'h': hs})
        sold = []
        if prev:
            Tp = tot[1] or 1
            for cu, p in sorted(prev['eq'].items(), key=lambda kv: -kv[1]['v']):
                if cu in cur['eq']:
                    continue
                t = ticker(cu, p['name'])
                sold.append({'t': t, 'n': title(cache.get(cu, [None, ''])[1] or p['name']), 'sh': round(p['n']), 'v': round(p['v']),
                             'w': round(p['v'] / Tp, 5), 'px': round(p['v'] / p['n'], 2) if p['n'] else None, 'u': 1 if t in universe else 0})
        opts = [{'t': ticker(k[0], o['name']), 'n': title(o['name']), 'pc': o['pc'], 'v': round(o['v']), 'sh': round(o['n'])}
                for k, o in sorted(cur['opt'].items(), key=lambda kv: -kv[1]['v'])][:30]
        stale = cur['period'] < quarter_back(latest_all, 1)
        q_hist = [{'p': q['period'], 'f': q['filed'], 'v': round(tot[i]), 'n': len(q['eq'])} for i, q in enumerate(Q)]
        top10 = sum(h['w'] for h in hold[:10])
        turnover = None
        if prev:
            turnover = round(sum(abs(h['e'] or 0) for h in hold) / 2 + sum(s['w'] for s in sold) / 2, 4)
        rec = {'rank': FAME.index(mid) if mid in FAME else 100 + [x[0] for x in MANAGERS].index(mid), 'id': mid, 'who': m[3], 'firm': m[4], 'fa': m[5], 'ffa': m[6], 'style': m[7], 'bio': m[8], 'sec': d['sec_name'],
               'cik': (m[1][0] if isinstance(m[1], (tuple, list)) else m[1]), 'period': cur['period'], 'filed': cur['filed'], 'value': round(tot[0]), 'n': len(cur['eq']),
               'chg': round(tot[0] / tot[1] - 1, 4) if len(tot) > 1 and tot[1] else None, 'top10': round(top10, 4), 'turn': turnover,
               'stale': stale, 'nnew': sum(1 for h in hold if h['a'] == 'new'), 'nadd': sum(1 for h in hold if h['a'] == 'add'),
               'ncut': sum(1 for h in hold if h['a'] == 'cut'), 'nsold': len(sold),
               'top': [[h['t'] or '', h['n'], h['w']] for h in hold[:5]]}
        summary.append(rec)
        full = dict(rec, q=q_hist, hold=hold[:TOP], more=max(0, len(hold) - TOP), sold=sold[:60], opt=opts)
        json.dump(full, open(os.path.join(OUT, 'm', mid + '.json'), 'w'), separators=(',', ':'), ensure_ascii=False)
        if not stale:
            agg = {}
            for h in hold:
                if h['t'] and h['w'] >= 0.001:
                    k = SAME.get(h['t'], h['t'])
                    if k in agg:
                        agg[k][1] += h['w']
                        if not agg[k][2]:
                            agg[k][2] = h['a']
                    else:
                        agg[k] = [mid, h['w'], h['a'], h['c'], h['n'] if k == h['t'] else (names_by_t.get(k) or h['n'])]
            for k, v in agg.items():
                v[1] = round(v[1], 5)
                owners[k].append(v)
            seen = set()
            for s in sold:
                if s['t'] and SAME.get(s['t'], s['t']) not in agg:
                    k = SAME.get(s['t'], s['t'])
                    if k not in seen:
                        seen.add(k); act_all.append((k, s['n'], mid, 'sold', s['w']))
            for h in hold:
                if h['t'] and h['a'] in ('new', 'add', 'cut'):
                    k = SAME.get(h['t'], h['t'])
                    if k not in seen:
                        seen.add(k); act_all.append((k, h['n'], mid, h['a'], h['e'] or 0))

    # most owned
    pop = []
    for t, L in owners.items():
        pop.append({'t': t, 'n': L[0][4], 'k': len(L), 'sw': round(sum(x[1] for x in L), 4),
                    'o': sorted([[x[0], x[1], x[2]] for x in L], key=lambda x: -x[1]), 'u': 1 if t in universe else 0})
    pop.sort(key=lambda r: (-r['k'], -r['sw']))
    # most bought / sold this quarter (by number of managers, then by portfolio effect)
    B, S = defaultdict(lambda: {'k': 0, 'new': 0, 'e': 0.0, 'o': []}), defaultdict(lambda: {'k': 0, 'sold': 0, 'e': 0.0, 'o': []})
    names = {}
    for t, n, mid, a, e in act_all:
        names[t] = n
        if a in ('new', 'add'):
            r = B[t]; r['k'] += 1; r['new'] += a == 'new'; r['e'] += e; r['o'].append([mid, a, round(e, 5)])
        else:
            r = S[t]; r['k'] += 1; r['sold'] += a == 'sold'; r['e'] += abs(e); r['o'].append([mid, a, round(abs(e), 5)])
    def lst(D):
        out = [dict(t=t, n=names[t], u=1 if t in universe else 0, **{k: (round(v, 5) if isinstance(v, float) else v) for k, v in r.items()}) for t, r in D.items()]
        out.sort(key=lambda r: (-r['k'], -r['e']))
        return out[:80]
    summary.sort(key=lambda r: -r['value'])
    recent = sorted(summary, key=lambda r: r['filed'], reverse=True)
    index = {'as_of': time.strftime('%Y-%m-%dT%H:%MZ', time.gmtime()), 'latest': latest_all, 'managers': summary,
             'popular': pop[:100], 'buys': lst(B), 'sells': lst(S),
             'recent': [[r['id'], r['filed'], r['period']] for r in recent[:20]]}
    json.dump(index, open(os.path.join(OUT, 'index%s.json' % tag), 'w'), separators=(',', ':'), ensure_ascii=False)
    json.dump({t: [[x[0], x[1], x[2]] for x in sorted(L, key=lambda x: -x[1])] for t, L in owners.items()},
              open(os.path.join(OUT, 'owners%s.json' % tag), 'w'), separators=(',', ':'))
    json.dump(DEBUG, open(os.path.join(OUT, 'debug%s.json' % tag), 'w'), indent=0)
    print('filing cache: %d reused, %d downloaded' % (ACC_STATS['hit'], ACC_STATS['miss']))
    print('done: %d managers, %d stocks owned, latest quarter %s' % (len(summary), len(owners), latest_all))


def quarter_back(p, n):
    y, mth = int(p[:4]), int(p[5:7])
    q = (mth - 1) // 3 - n
    y += q // 4; q %= 4
    return '%04d-%02d-%02d' % (y, q * 3 + 3, 30 if q in (1, 2) else 31)


if __name__ == '__main__':
    main()
    # institutions are an extra for the English site: a failure here must never block the super investors above
    if os.environ.get('SI_INSTITUTIONS', '1') == '1':
        try:
            DEBUG.clear()
            main(INSTITUTIONS, '_inst', nq=4, top_map=250)
        except BaseException as e:
            print('::warning::institutions failed: %s' % str(e)[:300])
