import re, json, os, pathlib, hashlib
TOOLS = pathlib.Path(__file__).resolve().parent
OUT = TOOLS.parent
SITE = 'https://iconicrobotics.github.io'
DIMS = json.load(open(TOOLS/'dims.json'))
def ver(p): return hashlib.md5(open(p,'rb').read()).hexdigest()[:8]
CSSV = ver(OUT/'assets/site.css'); JSV = ver(OUT/'assets/site.js')
logo_full = open(TOOLS/'logo-full.svg').read()
logo_mark = open(TOOLS/'logo-mark.svg').read()

# ---------- Title case (AP style) ----------
SMALL = {'a','an','the','and','but','or','nor','for','so','yet','as','at','by','in','of','off','on','per','to','up','via','vs'}
def _cap(w):
    for i,ch in enumerate(w):
        if ch.isalpha():
            return w[:i]+ch.upper()+w[i+1:]
    return w
def title_case(text):
    text = text.strip().rstrip('.')
    words = text.split(' ')
    out = []
    for i,w in enumerate(words):
        core = re.sub(r'^\W+|\W+$','',w).lower()
        if core in SMALL and 0 < i < len(words)-1:
            out.append(w)
        else:
            out.append('-'.join(_cap(p) if (j == 0 or p.lower() not in SMALL) else p for j,p in enumerate(w.split('-'))))
    return ' '.join(out)
def tc_headings(s):
    return re.sub(r'<(h[1-3])([^>]*)>([^<]*)</h[1-3]>', lambda m: f'<{m.group(1)}{m.group(2)}>{title_case(m.group(3))}</{m.group(1)}>', s)

# ---------- Images ----------
def srcset(name):
    W,Hh = DIMS[name]
    parts = []
    if os.path.exists(OUT/f'assets/img/{name}-640.webp'): parts.append(f'assets/img/{name}-640.webp 640w')
    if os.path.exists(OUT/f'assets/img/{name}-800.webp'): parts.append(f'assets/img/{name}-800.webp 800w')
    parts.append(f'assets/img/{name}-1600.webp {min(W,1600)}w')
    return ', '.join(parts), W, Hh
def img(name, alt, sizes='(max-width: 960px) 100vw, 50vw', lazy=True):
    ss, W, Hh = srcset(name)
    l = ' loading="lazy" decoding="async"' if lazy else ' fetchpriority="high"'
    return f'<img src="assets/img/{name}-1600.webp" srcset="{ss}" sizes="{sizes}" width="{W}" height="{Hh}" alt="{alt}"{l}>'
def fig(name, alt, cap=None, sizes='(max-width: 960px) 100vw, 50vw', lazy=True):
    c = f'<figcaption>{cap}</figcaption>' if cap else ''
    return f'<figure>{img(name, alt, sizes, lazy)}{c}</figure>'
def inline(svg, cls='', label=True):
    s = svg.replace('<svg ', f'<svg class="{cls}" ' if cls else '<svg ', 1)
    if not label:
        s = s.replace('role="img" aria-label="Iconic 21868 FIRST Tech Challenge logo"', 'aria-hidden="true" focusable="false"')
    return s


# ---------- FTCScout data (refreshed daily by tools/ftc_sync.py) ----------
import datetime as _dt
FTC = json.load(open(OUT/'data/ftc.json'))
GAMES = {2022:'POWERPLAY',2023:'CENTERSTAGE',2024:'INTO THE DEEP',2025:'DECODE',2026:'BIOBUZZ'}
BLURB = {2026:'Our fifth season. Robots score Pollen as part of FIRST CANOPY.',2025:'Five robot versions, from push bot to gecko wheel launcher.',
         2024:'Our third season of league play.',2023:'The season we reached the SoCal Championship.',2022:'Our rookie season.'}
MONTHS = ['January','February','March','April','May','June','July','August','September','October','November','December']
def game(y): return GAMES.get(y, f'Season {y}')
def ord_(n): return f"{n}{'th' if 10<=n%100<=20 else {1:'st',2:'nd',3:'rd'}.get(n%10,'th')}"
def dparse(s): return _dt.date.fromisoformat(s[:10]) if s else None
def dfmt(d): return f'{MONTHS[d.month-1]} {d.day}, {d.year}'
def clean_name(n):
    n = n.replace('CA-SoCal','SoCal')
    n = re.sub(r'\s+-\s+', ' ', n)
    n = re.sub(r'\s+(Sun|Sunday|Sat|Saturday)$', '', n)
    n = re.sub(r'\s+(TPPA|PHS)$', '', n)
    return n.strip()
AWARD_NAMES = {'Winner':'Winning alliance','Finalist':'Finalist alliance'}
def award_text(a):
    t, pl = a['type'], a.get('placement') or 1
    if t in AWARD_NAMES: return AWARD_NAMES[t] + ', member'
    name = re.sub(r'(?<!^)([A-Z])', r' \1', t) + ' Award'
    return name + (' winner' if pl == 1 else f', {ord_(pl)} place')
def record(e):
    if not e['played']: return ''
    r = f"{e['wins']}-{e['losses']}" + (f"-{e['ties']}" if e['ties'] else '')
    return r
TODAY = _dt.date.today()
CUR = FTC['seasons'][0]
CUR_YEAR = CUR['season']
def season_summary(s):
    played = [e for e in s['events'] if e['played']]
    if not played: return None
    w = sum(e['wins'] for e in played); l = sum(e['losses'] for e in played); t = sum(e['ties'] for e in played)
    ranks = [e['rank'] for e in played if e['rank']]
    avgs = [e['avgNp'] for e in played if e['avgNp']]
    return {'events': len(played), 'record': f'{w}-{l}' + (f'-{t}' if t else ''), 'rank': ord_(min(ranks)) if ranks else 'n/a',
            'avg': f'{max(avgs):.1f}'.rstrip('0').rstrip('.') if avgs else 'n/a'}
SUM = season_summary(CUR) or {'events': 0, 'record': '0-0', 'rank': 'n/a', 'avg': 'n/a'}
upcoming = sorted([e for s in FTC['seasons'][:1] for e in s['events'] if e['start'] and dparse(e['start']) >= TODAY], key=lambda e: e['start'])
NEXT = upcoming[0] if upcoming else None
GEN = dparse(FTC['generatedAt'])
def live_strip(home):
    more = '<a class="more" href="season.html">Full results</a>' if home else ''
    nxt = ''
    if NEXT:
        d = dparse(NEXT['start']); days = (d - TODAY).days
        when = 'today' if days == 0 else ('tomorrow' if days == 1 else f'in {days} days')
        nxt = (f'<p class="live__next" data-next="{NEXT["start"][:10]}"><span class="live__next-label">Next event</span> '
               f'<b>{clean_name(NEXT["name"])}</b> <span>{dfmt(d)}, {NEXT.get("venue") or ""}</span> '
               f'<span class="live__count" data-count>{when}</span></p>')
    return f"""<section class="live" data-live data-season="{CUR_YEAR}">
  <div class="wrap">
    <div class="live__head"><span class="live__dot" aria-hidden="true"></span><h2>This {game(CUR_YEAR)} season</h2>{more}</div>
    <ul class="ledger live__stats">
      <li><b data-k="events">{SUM['events']}</b><span>events played</span></li>
      <li><b data-k="record">{SUM['record']}</b><span>qualification record</span></li>
      <li><b data-k="rank">{SUM['rank']}</b><span>best qualification rank</span></li>
      <li><b data-k="avg">{SUM['avg']}</b><span>points per match at our best event</span></li>
    </ul>
    {nxt}
    <p class="live__src small muted">Live from <a href="https://ftcscout.org/teams/21868" rel="noopener">FTCScout</a>. <span data-k="updated">Updated {dfmt(GEN)}.</span></p>
  </div>
</section>
"""
LIVE_HOME = live_strip(True)
# Verified supporters only: FIRST team listing, portfolio grant and school funding
SUPPORTERS = list(dict.fromkeys(FTC.get('sponsors', []) + ['Gene Haas Foundation', 'Los Osos High School']))
SUP_GROUP = '<ul aria-hidden="true">' + ''.join(f'<li>{n}</li>' for n in SUPPORTERS * 3) + '</ul>'
SUP_GROUP_H = '<ul aria-hidden="true">' + ''.join(f'<li>{n}</li>' for n in SUPPORTERS * 3) + '</ul>'

NAV = [('team.html','Team'),('robot.html','Robot'),('outreach.html','Outreach'),('season.html','Season')]
JSONLD = json.dumps({"@context":"https://schema.org","@type":"SportsTeam","name":"Iconic 21868","alternateName":"Iconic Robotics","sport":"Robotics","url":SITE+"/","logo":SITE+"/assets/logo-full.svg","email":"ftc21868@gmail.com","memberOf":{"@type":"SportsOrganization","name":"FIRST Tech Challenge"},"location":{"@type":"Place","name":"Los Osos High School","address":{"@type":"PostalAddress","addressLocality":"Rancho Cucamonga","addressRegion":"CA","addressCountry":"US"}},"sameAs":["https://www.instagram.com/iconic21868/"]})

def page(fname, title, desc, body, og='hero-inspection'):
    links = ''.join(f'<a href="{h}"{" aria-current=\"page\"" if h==fname else ""}>{t}</a>' for h,t in NAV)
    sp = ' aria-current="page"' if fname=='sponsor.html' else ''
    url = SITE + '/' + ('' if fname=='index.html' else fname)
    body = tc_headings(body)
    doc = f'''<!DOCTYPE html>
<html lang="en" class="no-js">
<head>
<meta charset="utf-8">
<script>document.documentElement.className="js"</script>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Iconic 21868">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/assets/img/{og}.jpg">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#1b1d22">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="assets/apple-touch-icon.png">
<link rel="manifest" href="manifest.webmanifest">
<link rel="preload" href="assets/fonts/archivo-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/site.css?v={CSSV}">
<script type="application/ld+json">{JSONLD}</script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<div class="progress" aria-hidden="true"><i></i></div>
<div class="notice"><div class="wrap"><span>Now building for BIOBUZZ, the 2026 to 2027 FIRST Tech Challenge season.</span> <a href="https://www.instagram.com/iconic21868/" rel="noopener">Follow the build on Instagram</a></div></div>
<header class="site-head">
  <div class="wrap">
    <a class="brand" href="index.html" aria-label="Iconic 21868 home">{inline(logo_mark, label=False)}<span>21868</span></a>
    <button class="menu-btn" type="button" aria-expanded="false" aria-controls="nav">Menu</button>
    <nav class="nav" id="nav" aria-label="Main">{links}<button class="search-btn" type="button" data-search aria-label="Search the site">Search <kbd>Ctrl K</kbd></button><a class="btn" href="sponsor.html"{sp}>Sponsor us</a></nav>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="site-foot">
  <div class="wrap">
    <div class="foot-grid">
      <div>
        {inline(logo_full, label=True)}
        <p class="small" style="margin-top:18px">A student-led FIRST Tech Challenge team at Los Osos High School in Rancho Cucamonga, California.</p>
      </div>
      <div>
        <h2 class="foot-h">Explore</h2>
        <ul><li><a href="team.html">Team</a></li><li><a href="team.html#leadership">Team leadership</a></li><li><a href="robot.html">Robot</a></li><li><a href="outreach.html">Outreach</a></li><li><a href="season.html">Season</a></li></ul>
      </div>
      <div>
        <h2 class="foot-h">Get involved</h2>
        <ul><li><a href="sponsor.html">Sponsor the team</a></li><li><a href="team.html#join">Join Iconic</a></li><li><a href="outreach.html#book">Book a robot demo</a></li></ul>
      </div>
      <div>
        <h2 class="foot-h">Contact</h2>
        <ul><li><a href="mailto:ftc21868@gmail.com">ftc21868@gmail.com</a></li><li><a href="https://www.instagram.com/iconic21868/" rel="noopener">Instagram @iconic21868</a></li><li class="small">Los Osos High School<br>Rancho Cucamonga, CA</li></ul>
      </div>
    </div>
    <div class="legal"><p>Iconic 21868 is a FIRST Tech Challenge team. FIRST&reg; and FIRST&reg; Tech Challenge are registered trademarks of FIRST (For Inspiration and Recognition of Science and Technology).</p><a class="totop" href="#main">Back to top</a></div>
  </div>
</footer>
<dialog class="palette" aria-label="Search the site"><form method="dialog" class="palette__box"><label class="sr" for="pq">Search pages, people and events</label><input id="pq" type="search" placeholder="Search pages, people, events" autocomplete="off"><ul class="palette__list" role="listbox" aria-label="Results"></ul><p class="palette__hint">Use arrow keys to move, Enter to open, Esc to close</p></form></dialog>
<script src="assets/site.js?v={JSV}"></script>
</body>
</html>
'''
    (OUT/fname).write_text(doc)

# ---------------- Data ----------------
subteams = [
  ('Mechanical','Designs the robot in CAD, then builds, wires and maintains every mechanism.','build-gears','Close-up of the launcher gearing, belts and rubber bands',
   [('Felix Zheng','Mechanical Lead'),('Sofie Zeng','Mechanical Lead'),('Catherine Wu','Mechanical'),('Ryan Shi','Mechanical'),('Cassie O.','Mechanical')]),
  ('Programming','Writes the driver controls and autonomous routines that run on the robot.','code-session','Two team members test code on a laptop next to the robot',
   [('Lavinia U','Programming Lead'),('Jim Zhang','Programming Lead'),('Michael Chun','Programming')]),
  ('Outreach','Runs community events, social media, sponsorships and our internship program.','outreach-trunk-costume','A team member at the Trunk or Treat outreach booth',
   [('Andrew He','Outreach Lead'),('Lauren Rolff','Outreach Lead'),('Alisa Su','Social Media'),('Faaria Siddiqui','Social Media'),('Atharv Mitharwal','Internship and Site Supervisor')]),
]
interns = ['Luca','Zzyzik','Jacob','Nathaniel','Romir','Toyin']
def li(n,r): return f'<li><span class="name">{n}</span><span class="role">{r}</span></li>'

# ---------------- HOME ----------------
MARQ_ITEMS = ['build-gears', 'team-test-night', 'build-ramp', 'outreach-trunk-kid', 'pit-webb-3', 'code-session', 'build-hub', 'outreach-trunk-demo', 'build-intake', 'meet-drivers']
def marq_group(hidden):
    ah = ' aria-hidden="true"' if hidden else ''
    return f'<ul class="marquee__group"{ah}>' + ''.join(f'<li><img src="assets/img/{n}-800.webp" width="{DIMS[n][0]}" height="{DIMS[n][1]}" alt="" loading="lazy" decoding="async" style="height:200px;width:auto"></li>' for n in MARQ_ITEMS) + '</ul>'
MARQ = '<div class="marquee__track">' + marq_group(False) + marq_group(True) + '</div>'

sub_cards = ''.join(f'''<a class="sub-card" href="team.html#{t.lower()}">{img(p,a,'(max-width: 960px) 100vw, 33vw')}<div><h3>{t}</h3><p>{d}</p><p class="leads">Led by {" and ".join(n.split(" ")[0] for n,r in m if "Lead" in r)}</p></div></a>''' for t,d,p,a,m in subteams)
home = f'''
<section class="hero">
  <div class="wrap">
    <div class="hero-grid">
      <div class="hero-logo">{inline(logo_full, 'draw')}</div>
      <div>
        <h1>Students who design, build, wire and code their own competition robot.</h1>
        <p class="lede">We are a FIRST Tech Challenge team at Los Osos High School in Rancho Cucamonga, and we bring hands-on STEM to families across the Inland Empire.</p>
        <div class="actions"><a class="btn" href="robot.html">Explore the robot</a><a class="btn ghost" href="sponsor.html">Sponsor the team</a></div>
      </div>
    </div>
    <div class="hero-strip channel grad" role="presentation"></div>
    <figure class="hero-photo">{img('hero-inspection','Iconic team members in team shirts watch a referee inspect their robot at a competition table','(max-width: 1240px) 100vw, 1200px',lazy=False)}<figcaption>Robot inspection at SoCal Group E Scrimmage 1, November 2025</figcaption></figure>
  </div>
</section>

{LIVE_HOME}<section class="section">
  <div class="wrap">
    <div class="section-head">
      <h2>Build it, code it, make it Iconic.</h2>
      <p class="lede muted">What one season of building robots and sharing them with our community added up to.</p>
    </div>
    <ul class="ledger">
      <li><b>5,000+</b><span>people reached through outreach and marketing</span></li>
      <li><b>15+</b><span>interactive community outreach events</span></li>
      <li><b>10</b><span>FTC teams brought together at the first CJUHSD Robotics Day</span></li>
      <li><b>3</b><span>district high schools where FTC programs were launched</span></li>
      <li><b>90%</b><span>of our summer camp students reported more interest in STEM</span></li>
      <li><b>$2,000</b><span>Gene Haas Foundation grant that funded the build season</span></li>
    </ul>
  </div>
</section>

<section class="supporters-wrap" aria-label="Our supporters"><p class="supporters__label">Supported by<span class="sr"> {", ".join(SUPPORTERS)}</span></p><div class="supporters"><div class="supporters__track">{SUP_GROUP}{SUP_GROUP_H}</div></div></section>
<div class="marquee-wrap"><div class="marquee" aria-hidden="true">{MARQ}</div><button class="marquee-toggle" type="button" aria-pressed="false">Pause photos</button></div>

<section class="section">
  <div class="wrap split">
    <div data-img-reveal class="split-media">{fig('build-launcher','A team member mounts foam gecko wheels onto the robot launcher','Mounting the gecko wheel launcher, January 2026')}</div>
    <div>
      <h2>Five versions to get one robot right.</h2>
      <p class="lede">Our 2025 to 2026 DECODE robot went from a small push bot to a three-artifact launcher on a mecanum drivetrain.</p>
      <p>Every version taught us something. Rubber band catapults gave way to a compact catapult, then to a goBILDA gecko wheel launcher with a staged intake that cut jams and motor strain. Students handled every part of it, from CAD to wiring to driving.</p>
      <p><a class="more" href="robot.html">See every iteration</a></p>
    </div>
  </div>
</section>

<section class="section alu">
  <div class="wrap">
    <div class="section-head">
      <h2>Three subteams, one robot</h2>
      <p class="lede muted">Every member belongs to a subteam with two student leads. <a class="more" href="team.html#leadership">See the full team leadership</a></p>
    </div>
    <div class="sub-cards">{sub_cards}</div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="section-head">
      <h2>Out in the community</h2>
      <p class="lede muted">Robot demos at city events, a district robotics day, a summer camp and our school STEM fair.</p>
    </div>
    <div class="photo-row">
      {fig('outreach-trunk-demo','A student kneels beside the robot while a child with balloon animals watches a driving demo','Driving demo at Rancho Cucamonga Trunk or Treat','(max-width: 960px) 100vw, 50vw')}
      {fig('outreach-trunk-kid','A team member in a skeleton shirt shows the robot to a young trick-or-treater','Meeting the youngest engineers','(max-width: 960px) 50vw, 25vw')}
      {fig('team-test-night','Three team members stand behind the robot during a drive test at home','Drive testing between meets','(max-width: 960px) 50vw, 25vw')}
    </div>
    <p style="margin-top:28px"><a class="more" href="outreach.html">Read about our outreach</a></p>
  </div>
</section>

<section class="section alu">
  <div class="wrap cta-band">
    <div>
      <h2>Help us build the next one.</h2>
      <p class="lede">Half of every dollar goes straight into the robot. The rest covers competitions, outreach and the gear that keeps us running.</p>
    </div>
    <div class="actions" style="margin-top:0"><a class="btn" href="sponsor.html">See sponsor levels</a><a class="btn ghost" href="mailto:ftc21868@gmail.com?subject=Sponsoring%20Iconic%2021868">Email the team</a></div>
  </div>
</section>
'''
page('index.html','Iconic 21868 | FIRST Tech Challenge Team at Los Osos High School','Iconic 21868 is a student-led FIRST Tech Challenge robotics team at Los Osos High School in Rancho Cucamonga, California.',home)

# ---------------- TEAM ----------------
sub_html = ''.join(f'<div class="subteam" id="{t.lower()}"><h3>{t}</h3><p class="sub-desc">{d}</p><ul class="roster">{"".join(li(n,r) for n,r in m)}</ul></div>' for t,d,p,a,m in subteams)
intern_html = ''.join(li(n,'Outreach Intern') for n in interns)
team = f'''
<section class="page-head">
  <div class="wrap">
    <h1>The people behind the robot</h1>
    <p class="lede">We are a team where students of every grade learn by doing. Members design in CAD, machine and assemble parts, write the code, drive the robot and run our outreach events.</p>
    <nav class="jump" aria-label="On this page"><a href="#leadership">Team leadership</a><a href="#interns">Interns</a><a href="#mentors">Mentors</a><a href="#growth">Member growth</a><a href="#goals">Goals</a><a href="#join">Join Iconic</a></nav>
  </div>
</section>
<section class="section" style="padding-top:0">
  <div class="wrap split">
    <div class="split-media wide">{fig('team-test-night-2','Three team members kneel and laugh beside the robot during a test session','Testing the DECODE robot, November 2025',lazy=False)}</div>
    <div>
      <h2>What we stand for</h2>
      <p>We want Iconic to be an inclusive, supportive place where any student can grow through hands-on learning, collaboration and leadership. Competing in FIRST Tech Challenge is how we learn engineering. Sharing it with our community through STEM fairs and public robot showcases is how we pass it on.</p>
    </div>
  </div>
</section>
<section class="section alu" id="leadership">
  <div class="wrap">
    <div class="section-head"><h2>Team leadership</h2><p class="lede muted">Our captain leads the whole team, and each subteam is run by two student leads.</p></div>
    <div class="captain"><span class="name">Ginny Zhang</span><span class="role">Team Captain</span></div>
    <div class="subteams">{sub_html}</div>
    <div id="interns" class="interns">
      <h3>Outreach interns</h3>
      <p class="sub-desc">Students who help run outreach events through our internship program, supervised by Atharv Mitharwal.</p>
      <ul class="roster">{intern_html}</ul>
    </div>
  </div>
</section>
<section class="section" id="mentors">
  <div class="wrap">
    <h2>Mentors</h2>
    <div class="mentors">
      <div class="mentor"><h3>Dr. Zeng</h3><p>A technology professional who strengthened our autonomous programming and pushed us to think critically and compete at a higher level.</p></div>
      <div class="mentor"><h3>Ashley</h3><p>An FTC alumna and Cal Poly student who mentors us in CAD, helping us build and refine our 3D models in Onshape.</p></div>
    </div>
  </div>
</section>
<section class="section alu" id="growth">
  <div class="wrap">
    <div class="section-head"><h2>How we grow new members</h2><p class="lede muted">What we changed last season so knowledge stays with the team after seniors graduate.</p></div>
    <ul class="goals">
      <li><h3>Hands-on workshops</h3><p>Internal sessions on CAD, Java, wiring and drivetrain basics, plus cross-training so members understand more than one subteam.</p></li>
      <li><h3>Shadow, then lead</h3><p>New members shadow leads, then take turns presenting at meetings and outreach events until they are ready to run them.</p></li>
      <li><h3>Mentor pairs</h3><p>Every new recruit is paired with an experienced member and gets an onboarding guide on day one.</p></li>
      <li><h3>Documented everything</h3><p>CAD files, code and outreach materials are saved and organized so the next team starts ahead.</p></li>
    </ul>
  </div>
</section>
<section class="section" id="goals">
  <div class="wrap">
    <div class="section-head"><h2>This season's goals</h2><p class="lede muted">Four targets we hold ourselves to.</p></div>
    <ul class="goals">
      <li><h3>Reach 1,500 people</h3><p>Share STEM and FIRST values with more than 1,500 community members.</p></li>
      <li><h3>Keep 90% of new members</h3><p>Make the team a place new recruits want to stay.</p></li>
      <li><h3>A new initiative every month</h3><p>Launch a fresh FIRST outreach project each month of the season.</p></li>
      <li><h3>Compete at States and Worlds</h3><p>Build a robot and a program strong enough to advance.</p></li>
    </ul>
  </div>
</section>
<section class="section alu" id="join">
  <div class="wrap cta-band">
    <div>
      <h2>Join Iconic</h2>
      <p class="lede">Los Osos students of every grade are welcome. Pick the subteam that fits you, whether that is building, coding or outreach, and learn the rest alongside us.</p>
    </div>
    <div class="actions" style="margin-top:0"><a class="btn" href="mailto:ftc21868@gmail.com?subject=Joining%20Iconic%2021868">Email us to join</a><a class="btn ghost" href="https://www.instagram.com/iconic21868/" rel="noopener">Message us on Instagram</a></div>
  </div>
</section>
'''
page('team.html','Team | Iconic 21868','Meet the captain, subteam leads, members, interns and mentors of Iconic 21868, a FIRST Tech Challenge team at Los Osos High School.',team,'team-test-night-2')

# ---------------- ROBOT ----------------
iters = [('V1','Concept prototype','A small, lightweight push bot with a simple intake.'),
         ('V2','Working prototype','A rubber band catapult launcher, inspired by the AndyMark starter bot.'),
         ('V3','Structural upgrade','A compact catapult that dropped the rubber bands.'),
         ('V4','Structural upgrade','A refined catapult. The motors overheated and the intake was unreliable, which pushed us to rethink.'),
         ('V5','Competition robot','A goBILDA gecko wheel launcher that holds three artifacts, fed by a rubber band and gear intake.')]
iter_html = ''.join(f'<li><span class="v">{v}</span><div><h3>{t}</h3><p>{d}</p></div></li>' for v,t,d in iters)
specs = [('Season','2025 to 2026, DECODE presented by RTX'),('Versions built','Five, from push bot to competition robot'),
         ('Drivetrain','Mecanum, four goBILDA 5203 motors'),('Launcher','goBILDA gecko wheels on Yellow Jacket motors, two shot modes'),
         ('Capacity','Three artifacts'),('Intake','Vertically staged, driven by rubber bands and gears'),
         ('Controller','REV Control Hub'),('Autonomous','Time-based routines built from reusable move functions')]
spec_html = ''.join(f'<tr><th scope="row">{k}</th><td>{v}</td></tr>' for k,v in specs)
gal = [('build-ramp','Early prototype with a perforated ramp, black arms and a purple artifact','Early catapult build, October 2025'),
       ('build-catapult','Rubber band catapult prototype with large gears and a clear ramp','Catapult prototype, October 2025'),
       ('build-drivetrain','Inside view of the chassis showing motors and mecanum wheels','Chassis and drivetrain, October 2025'),
       ('build-chassis','Mecanum chassis with goBILDA motors and a REV hub','Chassis rebuild, November 2025'),
       ('build-hub','Robot on a workbench with a REV Control Hub and green artifact','Wiring the control hub, November 2025'),
       ('pit-webb-3','A team member reaches into the robot at a pit table','Pit repairs at the Webb competition, December 2025'),
       ('pit-webb-1','Two team members repair the robot at a pit table','Adjusting the intake in the pit, December 2025'),
       ('build-intake','Front of the robot showing the green intake wheels','Intake rework, December 2025'),
       ('build-gears','Launcher gearing with belts and rubber bands','Launcher gearing, January 2026'),
       ('build-launcher','Gecko wheel launcher being assembled','Gecko wheel launcher, January 2026')]
gal_html = ''.join(f'<a href="assets/img/{s}-1600.webp" data-lightbox data-caption="{c}">{img(s,a,"(max-width: 600px) 100vw, 33vw")}</a>' for s,a,c in gal)
STORY_STEPS = [('build-ramp', 'Early catapult build with a perforated ramp', 'October 2025', 'Prototypes', 'A small push bot and rubber band catapults taught us how artifacts behave when they are launched.'), ('build-drivetrain', 'Inside of the chassis with motors and mecanum wheels', 'October 2025', 'A stiffer frame', 'We switched to a compact catapult without rubber bands and added cross bracing so the frame stopped twisting.'), ('build-hub', 'Robot on a workbench with the control hub wired in', 'November 2025', 'Ready to compete', 'The chassis was rebuilt and rewired before our first scrimmages at The Webb Schools.'), ('pit-webb-3', 'A team member works on the robot at a pit table', 'December 2025', 'Fixing what broke', 'Motors overheated and the intake jammed, so we reworked both between scrimmages.'), ('build-gears', 'Gearing for the gecko wheel launcher', 'January 2026', 'Version five', 'Gecko wheels on high power motors and a rubber band and gear intake gave us a robot that holds and launches three artifacts.'), ('robot-field', 'The finished robot on the field', 'February 2026', 'Think Award, 2nd place', 'At the SoCal Qualifier in Palmdale, judges recognized the engineering portfolio that documented every one of these steps.')]
stage_html = ''.join('<div class="story__frame' + (' on' if i==0 else '') + '" data-frame="' + str(i) + '">' + img(n,a,'(max-width: 960px) 100vw, 50vw') + '</div>' for i,(n,a,w,t,d) in enumerate(STORY_STEPS))
steps_html = ''.join('<li class="story__step' + (' on' if i==0 else '') + '" data-step="' + str(i) + '"><div class="story__mobile-img">' + img(n,a,'100vw') + '</div><span class="story__when">' + w + '</span><h3>' + t + '</h3><p>' + d + '</p></li>' for i,(n,a,w,t,d) in enumerate(STORY_STEPS))
STORY = '<section class="section alu story" id="story">\n  <div class="wrap">\n    <div class="section-head"><h2>The build story</h2><p class="lede muted">Scroll through one season, from the first prototype to an award.</p></div>\n    <div class="story__grid">\n      <div class="story__stage" aria-hidden="true">@STAGE@<div class="story__rail"><i></i></div></div>\n      <ol class="story__steps">@STEPS@</ol>\n    </div>\n  </div>\n</section>'.replace('@STAGE@', stage_html).replace('@STEPS@', steps_html)
robot = f'''
<section class="page-head">
  <div class="wrap">
    <h1>The robot</h1>
    <p class="lede">Every Iconic robot is designed, built, wired, coded and driven by students. We iterate fast and test constantly, prioritizing reliability, agility and scoring consistency.</p>
    <nav class="jump" aria-label="On this page"><a href="#biobuzz">BIOBUZZ</a><a href="#decode">DECODE robot</a><a href="#story">Build story</a><a href="#evolution">Evolution</a><a href="#gameplan">Game plan</a><a href="#subsystems">Subsystems</a><a href="#code">Code</a><a href="#gallery">Build photos</a></nav>
  </div>
</section>
<section class="section alu" id="biobuzz">
  <div class="wrap split">
    <div>
      <span class="season-tag">2026 to 2027 season</span>
      <h2>BIOBUZZ is in build.</h2>
      <p class="lede">This season's game, BIOBUZZ presented by RTX, is part of FIRST CANOPY. Robots score Pollen, plastic balls about three inches across.</p>
      <p>Pollen behaves a lot like last season's artifacts, so our launcher and intake experience carries straight over. We will post our design, iterations and code here as the robot comes together.</p>
      <p><a class="more" href="https://www.instagram.com/iconic21868/" rel="noopener">Follow the build on Instagram</a></p>
    </div>
    <div data-img-reveal class="split-media">{fig('build-session','Team members and a mentor assemble the robot on the floor while a student works on a laptop','A build session at home, January 2026',lazy=False)}</div>
  </div>
</section>
<section class="section" id="decode">
  <div class="wrap">
    <span class="season-tag">2025 to 2026 season</span>
    <div class="section-head">
      <h2>DECODE, in five versions</h2>
      <p class="lede muted">We rebuilt the robot four times. Here is how each version led to the next.</p>
    </div>
    <ol class="iters">{iter_html}</ol>
    <div class="split glance">
      <div><h3>At a glance</h3><table class="spec-table"><tbody>{spec_html}</tbody></table></div>
      <div data-img-reveal class="split-media">{fig('robot-field','The robot with its 21868 number plate on the competition field','The competition robot on the field','(max-width: 960px) 100vw, 40vw')}</div>
    </div>
  </div>
</section>
{STORY}
<section class="section" id="evolution">
  <div class="wrap">
    <div class="section-head"><h2>How each system evolved</h2><p class="lede muted">Pick a system to see what changed between versions and why.</p></div>
    <div class="tabs" data-tabs>
      <div class="tablist" role="tablist" aria-label="Robot systems">
        <button role="tab" id="tab-intake" aria-controls="panel-intake" aria-selected="true">Intake</button>
        <button role="tab" id="tab-launcher" aria-controls="panel-launcher" aria-selected="false" tabindex="-1">Launcher</button>
        <button role="tab" id="tab-drive" aria-controls="panel-drive" aria-selected="false" tabindex="-1">Drivetrain</button>
      </div>
      <div class="tabpanel" role="tabpanel" id="panel-intake" aria-labelledby="tab-intake">
        <ol class="evo">
          <li><b>V1</b><h3>Hook intake</h3><p>Bent aluminum on a servo. It was unreliable.</p></li>
          <li><b>V2 and V3</b><h3>Human player intake</h3><p>A scoop that fed the catapult by hand. Artifacts often fell out.</p></li>
          <li><b>V4</b><h3>Compliant intake</h3><p>A bar of AndyMark compliant wheels and cut zip ties. It was hard to maneuver.</p></li>
          <li><b>V5</b><h3>Rubber bands and gears</h3><p>Geared rollers with rubber band compression columns, linked by chain. Fewer jams and steadier feeding.</p></li>
        </ol>
      </div>
      <div class="tabpanel" role="tabpanel" id="panel-launcher" aria-labelledby="tab-launcher" hidden>
        <ol class="evo">
          <li><b>V1</b><h3>Compliant launcher</h3><p>Two AndyMark compliant wheels. Too weak to score reliably.</p></li>
          <li><b>V2</b><h3>Rubber band catapult</h3><p>A catapult arm powered by rubber bands. The bands broke easily.</p></li>
          <li><b>V3 and V4</b><h3>Catapult launcher</h3><p>A rubber band free catapult. Motors overheated and it could only launch two artifacts at once.</p></li>
          <li><b>V5</b><h3>Gecko wheel launcher</h3><p>Two goBILDA gecko wheels on high power Yellow Jacket motors, holding three artifacts with two calibrated shot modes.</p></li>
        </ol>
      </div>
      <div class="tabpanel" role="tabpanel" id="panel-drive" aria-labelledby="tab-drive" hidden>
        <ol class="evo">
          <li><b>V1 and V2</b><h3>Basic frame</h3><p>Minimal reinforcement and a lot of twisting under load.</p></li>
          <li><b>V3</b><h3>Cross bracing</h3><p>Added cross supports that made the frame much stiffer.</p></li>
          <li><b>V4 and V5</b><h3>Balanced and protected</h3><p>Weight redistributed, battery moved low and centered, and fewer collision risks.</p></li>
        </ol>
      </div>
    </div>
    <div class="compare-block">
      <h3>Then and now</h3>
      <p class="muted">Drag the handle, or focus it and use the arrow keys, to compare an October prototype with the January competition launcher.</p>
      <div class="compare" data-compare style="--pos:50%">
        {img('build-gears','The January 2026 gecko wheel launcher gearing','(max-width: 1240px) 100vw, 1200px')}
        <div class="compare__top">{img('build-ramp','An October 2025 prototype with a ramp and a purple artifact','(max-width: 1240px) 100vw, 1200px')}</div>
        <span class="compare__tag compare__tag--l">October 2025</span><span class="compare__tag compare__tag--r">January 2026</span>
        <span class="compare__handle" aria-hidden="true"></span>
        <input type="range" min="0" max="100" value="50" aria-label="Compare October 2025 prototype with January 2026 launcher">
      </div>
    </div>
  </div>
</section>
<section class="section alu" id="gameplan">
  <div class="wrap">
    <div class="section-head"><h2>Game plan</h2><p class="lede muted">How we played each phase of a DECODE match.</p></div>
    <ol class="phases">
      <li><span class="phase-time">First 30 seconds</span><h3>Autonomous</h3><p>From the close start, the robot backs up, launches the three artifacts it starts with, then drives backward with the intake running to sweep up a full row in one pass. It repeats this for the remaining rows. From the far start, it drives out of the launch zone.</p></li>
      <li><span class="phase-time">Driver control</span><h3>TeleOp</h3><p>We score as many artifacts as possible that match the pattern on the obelisk, keeping the intake running and shooting quickly so there is little idle time between collecting and launching.</p></li>
      <li><span class="phase-time">Final seconds</span><h3>Endgame</h3><p>We switch from scoring to parking in the base zone for endgame points, leaving room for our alliance partner when needed.</p></li>
    </ol>
  </div>
</section>
<section class="section" id="subsystems">
  <div class="wrap">
    <h2>Subsystems</h2>
    <div class="specs">
      <div class="spec">
        <h3>Drivetrain</h3>
        <p>A mecanum drivetrain driven by four goBILDA 5203 motors moves in any direction, which made scoring alignment faster and cut down on turning time.</p>
        <p>A reinforced cross-member chassis resists twisting, and the battery sits low and centered for stability.</p>
      </div>
      <div class="spec">
        <h3>Intake and scoring</h3>
        <p>A vertically staged intake, driven by rubber bands and gears, compresses, carries and steadies each artifact before launch.</p>
        <p>A passive holding stage between the two gecko launcher wheels keeps artifacts from being over-compressed. The result was fewer jams, less motor strain and more repeatable shots.</p>
      </div>
    </div>
    <figure class="diagram" data-diagram>
      <svg viewBox="0 0 560 360" role="img" aria-labelledby="dgT dgD">
        <title id="dgT">How the launcher works</title>
        <desc id="dgD">An artifact rises through the rubber band intake, waits in the holding stage, then two counter-rotating gecko wheels launch it.</desc>
        <path class="dg-frame" d="M120 335 V55 M300 335 V55" />
        <g class="dg-bands"><path d="M135 320 C180 302 240 302 285 320"/><path d="M135 282 C180 264 240 264 285 282"/><path d="M135 244 C180 226 240 226 285 244"/><path d="M135 206 C180 188 240 188 285 206"/></g>
        <g class="dg-wheel dg-wheel--l"><circle cx="160" cy="100" r="36"/><path d="M160 64 V136 M124 100 H196 M135 75 L185 125 M185 75 L135 125"/></g>
        <g class="dg-wheel dg-wheel--r"><circle cx="260" cy="100" r="36"/><path d="M260 64 V136 M224 100 H296 M235 75 L285 125 M285 75 L235 125"/></g>
        <path class="dg-shot" d="M210 64 C240 10 360 -4 470 30" />
        <circle class="dg-ball" cx="210" cy="318" r="17"/>
        <g class="dg-labels">
          <line x1="296" y1="100" x2="356" y2="100"/><text x="364" y="105">Gecko wheels</text>
          <line x1="232" y1="165" x2="356" y2="165"/><text x="364" y="170">Holding stage</text>
          <line x1="285" y1="282" x2="356" y2="282"/><text x="364" y="287">Rubber band intake</text>
        </g>
      </svg>
      <figcaption>How the launcher works. The cycle plays when the diagram is on screen.</figcaption>
    </figure>
  </div>
</section>
<section class="section alu" id="code">
  <div class="wrap">
    <div class="section-head"><h2>The code</h2><p class="lede muted">How the robot thinks during driver control and on its own.</p></div>
    <div class="specs">
      <div class="spec">
        <h3>TeleOp</h3>
        <ul class="code-list">
          <li>Mecanum control for driving, strafing and rotating</li>
          <li>The intake runs continuously while a button is held</li>
          <li>Two calibrated launcher modes for near and far shots</li>
          <li>A servo ball holder cycles between HOLD and FIRE, then resets on its own</li>
        </ul>
      </div>
      <div class="spec">
        <h3>Autonomous</h3>
        <ul class="code-list">
          <li>Time-based control built from reusable functions like <code>forward()</code>, <code>backup()</code>, <code>strafeLeft()</code> and <code>turnLeft()</code></li>
          <li>Each move runs the motors at a set power for a set time, then stops every motor to prevent drift</li>
          <li>A dedicated scoring routine coordinates the holder servo, intake feed and launcher for repeatable shots</li>
        </ul>
      </div>
    </div>
    <figure class="wide-fig" data-img-reveal>{img('code-session','Two team members test code on a laptop next to the robot','(max-width: 1240px) 100vw, 1200px')}<figcaption>Testing code on the robot, November 2025</figcaption></figure>
  </div>
</section>
<section class="section" id="gallery">
  <div class="wrap">
    <div class="section-head"><h2>From the build</h2><p class="lede muted">Select a photo to see it larger, then use the arrow keys to move through them.</p></div>
    <div class="gallery">{gal_html}</div>
  </div>
</section>
'''
page('robot.html','Robot | Iconic 21868','How Iconic 21868 designs, builds and codes its FIRST Tech Challenge robots, from DECODE to BIOBUZZ.',robot,'build-launcher')

# ---------------- OUTREACH ----------------
def event(title, place, text, reach, media):
    r = ''.join(f'<div><b>{x}</b><span>{y}</span></div>' for x,y in reach)
    if media == 'stats':
        return f'<article class="event"><div><h2>{title}</h2><p class="muted sans small">{place}</p><p>{text}</p></div><div class="event-media stats">{r}</div></article>'
    if media == '':
        return f'<article class="event solo"><div><h2>{title}</h2><p class="muted sans small">{place}</p><p>{text}</p></div></article>'
    rr = f'<div class="reach">{r}</div>' if r else ''
    return f'<article class="event"><div><h2>{title}</h2><p class="muted sans small">{place}</p><p>{text}</p>{rr}</div>{media}</article>'
ev = [
 event('CJUHSD Robotics Day','Chaffey Joint Union High School District',
   'We ran the district\'s first unified Robotics Day, with mini scrimmages and seminars on programming, Driver Hub setup, outreach strategy and Onshape CAD. A speaker event brought in STEM professionals, FTC alumni and FIRST leadership.',
   [('10','FTC teams'),('100+','students at the speaker event')], 'stats'),
 event('New FTC teams in our district','Rancho Cucamonga, Etiwanda and Chaffey high schools',
   'We helped launch FTC teams at three CJUHSD high schools and mentor students from feeder schools so they arrive ready to join a team.',
   [('3','high schools with new FTC teams')], 'stats'),
 event('Rancho Cucamonga Trunk or Treat','City community event, Rancho Cucamonga',
   'We ran a booth with hands-on programming and Halloween themed STEM challenges, and let kids watch and drive the robot between trick-or-treat stops.',
   [('500','Inland Empire residents')],
   f'<div class="event-media pair">{img("outreach-trunk-demo","A team member in an Iconic Robotics shirt sets up a driving demo as families watch","(max-width: 600px) 100vw, 35vw")}{img("outreach-trunk-costume","A team member in a skeleton shirt at the Trunk or Treat booth","(max-width: 600px) 100vw, 25vw")}</div>'),
 event('Rancho Cucamonga Egg-Shellebration','Rancho Cucamonga',
   'Live robot demonstrations introduced families to FIRST Tech Challenge and showed kids from groups underrepresented in STEM that robotics is for them too.',
   [('250','families'),('100','younger students')], 'stats'),
 event('Los Osos STEM Fair','Los Osos High School',
   'We helped organize our school\'s annual STEM fair. Activity booths and live robot demos gave families time to talk with team members, and the event raised money for team materials and future outreach.',
   [('200','guests'),('$200','raised for the team')], 'stats'),
 event('Summer Youth Camp','Three-week summer camp',
   'We helped run a three-week camp with workshops on basic coding, robot design and using sensors.',
   [('30','elementary students'),('90%','more interested in STEM')], 'stats'),
 event('Community center demos','Goldy S. Lewis Community Center and other local centers',
   'Interactive robot demonstrations at local community centers help more families learn that FIRST programs exist and how to join one.',
   [], ''),
]
outreach = f'''
<section class="page-head">
  <div class="wrap">
    <h1>Robotics belongs to everyone.</h1>
    <p class="lede">Outreach is half of what we do. We bring the robot to city events, schools and community centers so kids and families can see, touch and drive real engineering.</p>
    <div class="actions"><a class="btn" href="#book">Book a robot demo</a></div>
  </div>
</section>
<section class="section" style="padding-top:0">
  <div class="wrap">
    <ul class="ledger">
      <li><b>5,000+</b><span>people reached through outreach and marketing</span></li>
      <li><b>15+</b><span>interactive outreach events</span></li>
      <li><b>3</b><span>district high schools with new FTC programs</span></li>
    </ul>
  </div>
</section>
<section class="section alu">
  <div class="wrap events">{''.join(ev)}</div>
</section>
<section class="section" id="speakers">
  <div class="wrap">
    <div class="section-head"><h2>Robotics Day speakers</h2><p class="lede muted">Guests who spoke to more than 100 students at the first CJUHSD Robotics Day.</p></div>
    <ul class="speakers">
      <li><h3>Yu Sun</h3><p>Professor of Computer Science at Cal Poly Pomona and founder of Coding Mind.</p></li>
      <li><h3>Tse Yang</h3><p>Staff Engineer at Ramp, who talked about software careers and why coding matters.</p></li>
      <li><h3>Theresa Klemme</h3><p>FIRST Tech Challenge Event Coordinator and Co-Affiliate Partner for Los Angeles.</p></li>
      <li><h3>Amy Zhang</h3><p>FTC alumna, former co-captain of the Los Osos Robotics Club and a UC Berkeley senior.</p></li>
    </ul>
  </div>
</section>
<section class="section alu" id="book">
  <div class="wrap">
    <div class="contact-card">
      <h2>Bring the robot to your event</h2>
      <p>Schools, libraries, city events and community centers can request a robot demo. Tell us the date, place and expected crowd, and our outreach team will follow up.</p>
      <p class="big"><a href="mailto:ftc21868@gmail.com?subject=Robot%20demo%20request">ftc21868@gmail.com</a> <button class="copy" type="button" data-copy="ftc21868@gmail.com">Copy email</button></p>
    </div>
  </div>
</section>
'''
page('outreach.html','Outreach | Iconic 21868','Community outreach by Iconic 21868, from CJUHSD Robotics Day to robot demos across Rancho Cucamonga.',outreach,'outreach-trunk-demo')

# ---------------- SEASON ----------------

def evrow(e):
    d = dparse(e['start'])
    place = ', '.join(x for x in [e.get('venue'), e.get('city')] if x)
    if e['played']:
        res = f"Ranked {ord_(e['rank'])} with a {record(e)} record" if e['rank'] else f"{record(e)} record"
    elif d and d >= TODAY:
        res = 'Coming up'
    else:
        res = 'Results not posted yet'
    aw = [award_text(a) for a in e['awards']]
    if e.get('type') == 'Championship': aw.insert(0, 'Competed at the regional championship')
    cls = ' '.join(c for c in ['win' if aw else '', 'up' if res == 'Coming up' else ''] if c)
    extra = ''.join(f'<p class="res-award">{a}</p>' for a in aw)
    return f'<li class="{cls}"><time datetime="{e["start"][:10] if e["start"] else ""}">{dfmt(d) if d else ""}</time><h3>{clean_name(e["name"])}</h3><p class="small muted">{place}</p><p>{res}</p>{extra}</li>'
# mark most recent played event of current season as "now"
season_html = ''
for s_ in FTC['seasons']:
    rows = [evrow(e) for e in s_['events']]
    if s_ is CUR:
        for i, e in enumerate(s_['events']):
            if e['played']:
                rows[i] = rows[i].replace('<li class="', '<li class="now ', 1); break
    if not rows: continue
    y = s_['season']
    season_html += f'<div class="season-block"><div class="season-block__head"><span class="season-tag">{y} to {y+1}</span><h2>{game(y)}</h2><p class="muted">{BLURB.get(y,"")}</p></div><ol class="timeline results">{"".join(rows)}</ol></div>'

# awards and milestones
award_cards = []
for s_ in reversed(FTC['seasons']):
    for e in sorted(s_['events'], key=lambda e: e['start'] or ''):
        d = dparse(e['start'])
        if e.get('type') == 'Championship':
            award_cards.append(('Regional championship', 'Competed', f"{game(s_['season'])}, {d.year}"))
        for a in e['awards']:
            t = award_text(a)
            if a['type'] in AWARD_NAMES:
                award_cards.append((AWARD_NAMES[a['type']], 'Member', f"{clean_name(e['name'])}, {d.year}"))
            else:
                nm, _, pl = t.partition(', ') if ', ' in t else (t.replace(' winner',''), '', 'Winner')
                award_cards.append((nm.replace(' winner',''), pl[:1].upper() + pl[1:] if pl else 'Winner', f"{game(s_['season'])}, {d.year}"))
award_cards.reverse()
award_html = ''.join(f'<li class="award"><span class="award__nut" aria-hidden="true"></span><h3>{a}</h3><p class="award__place">{p}</p><p class="small muted">{w}</p></li>' for a,p,w in award_cards)

# match score chart for the latest season with match data
chart_season = next((s_ for s_ in FTC['seasons'] if any(e['matches'] for e in s_['events'])), None)
CHART = ''
if chart_season:
    evs = [e for e in sorted(chart_season['events'], key=lambda e: e['start']) if e['matches']]
    ms = [(e, m) for e in evs for m in e['matches'] if m['level'] == 'Quals']
    top = max(max(m['total'] or 0, m['opp'] or 0) for _, m in ms) or 1
    top = int(-(-top // 20) * 20)
    W, Hc, padL, padB, padT = 760, 300, 44, 54, 16
    gap_ev = 26
    n = len(ms); bw = min(46, (W - padL - gap_ev * (len(evs) - 1)) / max(n, 1) - 10)
    x = padL; parts = []; labels = []
    for gi in range(0, top + 1, 20):
        y = padT + (Hc - padT - padB) * (1 - gi / top)
        parts.append(f'<line class="ch-grid" x1="{padL}" x2="{W}" y1="{y:.1f}" y2="{y:.1f}"/><text class="ch-tick" x="{padL-8}" y="{y+4:.1f}">{gi}</text>')
    rows_tbl = []
    for ei, e in enumerate(evs):
        x0 = x
        for m in [m for m in e['matches'] if m['level'] == 'Quals']:
            hgt = Hc - padT - padB
            ya = hgt * (m['auto'] or 0) / top; yt = hgt * (m['teleop'] or 0) / top
            base = Hc - padB
            won = (m['total'] or 0) > (m['opp'] or 0); tie = m['total'] == m['opp']
            res = 'Tie' if tie else ('Win' if won else 'Loss')
            oy = base - hgt * (m['opp'] or 0) / top
            parts.append(f'<g class="ch-bar {res.lower()}"><title>Match {m["id"]}, {res}. Our alliance {m["total"]} points ({m["auto"]} auto, {m["teleop"]} driver control). Opponents {m["opp"]}.</title>'
                         f'<rect class="ch-auto" x="{x:.1f}" y="{base-ya:.1f}" width="{bw:.1f}" height="{ya:.1f}" rx="2"/>'
                         f'<rect class="ch-tele" x="{x:.1f}" y="{base-ya-yt:.1f}" width="{bw:.1f}" height="{yt:.1f}" rx="2"/>'
                         f'<line class="ch-opp" x1="{x-3:.1f}" x2="{x+bw+3:.1f}" y1="{oy:.1f}" y2="{oy:.1f}"/>'
                         f'<text class="ch-res" x="{x+bw/2:.1f}" y="{base+16}">{res[0]}</text></g>')
            rows_tbl.append(f'<tr><td>{clean_name(e["name"])}</td><td>Q{m["id"]}</td><td>{m["auto"]}</td><td>{m["teleop"]}</td><td>{m["total"]}</td><td>{m["opp"]}</td><td>{res}</td></tr>')
            x += bw + 10
        labels.append(f'<text class="ch-ev" x="{(x0 + x - 10)/2:.1f}" y="{Hc-12}">{clean_name(e["name"]).replace("SoCal E ","")}</text>')
        x += gap_ev
    CHART = f"""<figure class="chart" data-chart>
      <div class="chart__scroll" tabindex="0" role="region" aria-label="Match score chart, scroll sideways on small screens"><svg viewBox="0 0 {W} {Hc}" role="img" aria-labelledby="chT chD"><title id="chT">Our alliance score in each qualification match this season</title><defs><linearGradient id="chg" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#e0336f"/><stop offset=".55" stop-color="#f39343"/><stop offset="1" stop-color="#f5b841"/></linearGradient></defs><desc id="chD">Bars show auto and driver control points for our alliance, a line shows the opposing alliance score, and W or L marks the result.</desc>{''.join(parts)}{''.join(labels)}</svg></div>
      <figcaption><span class="key key--auto"></span>Auto <span class="key key--tele"></span>Driver control <span class="key key--opp"></span>Opponent score. W means win, L means loss.</figcaption>
      <details class="chart-table"><summary>Show the numbers</summary><div class="scroll"><table><thead><tr><th>Event</th><th>Match</th><th>Auto</th><th>Driver control</th><th>Total</th><th>Opponent</th><th>Result</th></tr></thead><tbody>{''.join(rows_tbl)}</tbody></table></div></details>
    </figure>"""

total_events = sum(1 for s_ in FTC['seasons'] for e in s_['events'] if e['played'])
total_awards = sum(len(e['awards']) for s_ in FTC['seasons'] for e in s_['events'])
season = f'''
<section class="page-head">
  <div class="wrap">
    <h1>Season results</h1>
    <p class="lede">All {total_events} events we have competed in since our rookie year in {FTC.get('rookieYear') or 2022}, updated automatically every day from FTCScout.</p>
    <nav class="jump" aria-label="On this page"><a href="#scores">Match scores</a><a href="#awards">Awards</a><a href="#results">Results by season</a><a href="#funding">Funding</a></nav>
  </div>
</section>
{live_strip(False)}
<section class="section" id="scores">
  <div class="wrap">
    <div class="section-head"><h2>Match by match</h2><p class="lede muted">Every qualification match of the {game(chart_season['season']) if chart_season else ''} season so far.</p></div>
    {CHART}
  </div>
</section>
<section class="section alu" id="awards">
  <div class="wrap">
    <div class="section-head"><h2>Awards and milestones</h2><p class="lede muted">Judged awards and highlights from {len(FTC['seasons'])} seasons of FIRST Tech Challenge.</p></div>
    <ul class="awards">{award_html}</ul>
  </div>
</section>
<section class="section" id="results">
  <div class="wrap">
    <div class="section-head"><h2>Results by season</h2><p class="lede muted">Qualification rank and record at each event, newest first.</p></div>
    <div class="season-blocks">{season_html}</div>
  </div>
</section>
<section class="section alu" id="funding">
  <div class="wrap split" style="align-items:start">
    <div>
      <div class="section-head" style="display:block"><h2>Funding last season</h2></div>
      <ul class="ledger">
        <li><b>$2,000</b><span>Gene Haas Foundation grant for materials and competition costs</span></li>
        <li><b>$1,500</b><span>in school funding for registration and equipment</span></li>
        <li><b>$500</b><span>in sponsorships dedicated to outreach</span></li>
        <li><b>$200</b><span>raised at our school STEM Fair</span></li>
      </ul>
    </div>
    <div class="stack-figs">
      {fig('meet-drivers','Students sit in the bleachers during a drivers meeting led by a referee','Drivers meeting at Scrimmage 2, December 2025','(max-width: 960px) 100vw, 45vw')}
    </div>
  </div>
</section>
'''
page('season.html','Season Results | Iconic 21868','Every event, record and award for Iconic 21868 since 2022, with live BIOBUZZ stats.',season,'meet-drivers')

# ---------------- SPONSOR ----------------
tiers = [('Supporter','$250',['Your name on our website','A thank you post on Instagram']),
         ('Builder','$500',['Everything in Supporter','Your logo on our website','Your logo on our pit banner']),
         ('Engineer','$1,000',['Everything in Builder','Your logo on our team shirts','A robot demo at your workplace or event']),
         ('Iconic','$2,500+',['Everything in Engineer','A large logo on the robot','A feature on our homepage','A season impact report'])]
tier_html = ''.join(f'<div class="tier"><h3>{n}</h3><div class="price">{p}</div><ul>{"".join(f"<li>{x}</li>" for x in l)}</ul></div>' for n,p,l in tiers)
alloc = [('Robot development',50),('Competition expenses',15),('Outreach and community',15),('Team branding',10),('Emergency reserve',10)]
alloc_html = ''.join(f'<li><span>{n}</span><span class="bar"><i style="width:{v*2}%"></i></span><b>{v}%</b></li>' for n,v in alloc)
helps = [('Parts and tools','Motors, channel, wheels, batteries and shop tools wear out every season.'),
         ('Machining and 3D printing','Custom parts help us move past kit pieces and try bolder designs.'),
         ('Mentorship','Engineers, programmers and designers who can give us an hour of advice.'),
         ('A place to demo','Invite us to your school, store or event and we will bring the robot.')]
help_html = ''.join(f'<li><h3>{t}</h3><p>{d}</p></li>' for t,d in helps)
faqs = [('How do we get the full sponsor packet?','Email ftc21868@gmail.com and we will send it, along with answers to any questions.'),
        ('Can we sponsor with parts or services instead of money?','Yes. In-kind support like parts, machining, printing and mentorship counts toward a sponsor level. Email us and we will build a package that fits.'),
        ('Where does our contribution go?','Half goes to robot development. The rest covers competition fees, outreach events, team branding and a small emergency reserve.'),
        ('Can we see the robot in person?','Yes. We are happy to bring the robot to your workplace or event, and sponsors at the Engineer level and above get a demo as part of their package.')]
faq_html = ''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q,a in faqs)
sponsor = f'''
<section class="page-head">
  <div class="wrap">
    <h1>Sponsor Iconic 21868</h1>
    <p class="lede">Sponsors turn student ideas into working robots and keep our outreach free for families. Every contribution, from parts to funding to mentorship, goes directly into the team.</p>
    <div class="actions"><a class="btn" href="mailto:ftc21868@gmail.com?subject=Sponsorship%20packet%20request">Request our sponsor packet</a></div>
  </div>
</section>
<section class="section" style="padding-top:0">
  <div class="wrap">
    <h2>Sponsor levels</h2>
    <div class="tiers">{tier_html}</div>
  </div>
</section>
<section class="section alu">
  <div class="wrap split" style="align-items:start">
    <div>
      <h2>Where the money goes</h2>
      <p>We follow purchase approval rules, track every expense and plan a seasonal budget. Member dues stay low so cost is never a reason a student cannot join.</p>
      <div class="funding"><h3>Funding last season</h3><ul class="ledger compact">
        <li><b>$2,000</b><span>Gene Haas Foundation grant</span></li>
        <li><b>$1,500</b><span>School funding</span></li>
        <li><b>$500</b><span>Community sponsorships</span></li>
        <li><b>$200</b><span>Raised at our STEM Fair</span></li>
      </ul></div>
    </div>
    <ul class="alloc">{alloc_html}</ul>
  </div>
</section>
<section class="section thanks">
  <div class="wrap">
    <div class="section-head"><h2>Thank you to our sponsors</h2><p class="lede muted">Polaris Education Foundation supports Iconic 21868, along with the Gene Haas Foundation and Los Osos High School.</p></div>
  </div>
</section>
<section class="section">
  <div class="wrap">
    <div class="section-head"><h2>Other ways to help</h2><p class="lede muted">Not every contribution has to be a check.</p></div>
    <ul class="goals">{help_html}</ul>
  </div>
</section>
<div class="divider"><div class="channel thin" role="presentation"></div></div>
<section class="section">
  <div class="wrap split" style="align-items:start">
    <div><h2>Questions sponsors ask</h2></div>
    <div class="faq" id="faq">{faq_html}</div>
  </div>
</section>
<section class="section" style="padding-top:0">
  <div class="wrap">
    <div class="contact-card">
      <h2>Let's talk</h2>
      <p>Questions, sponsorships or a robot demo at your event. We would love to hear from you.</p>
      <p class="big"><a href="mailto:ftc21868@gmail.com">ftc21868@gmail.com</a> <button class="copy" type="button" data-copy="ftc21868@gmail.com">Copy email</button></p>
      <p style="margin:0">Instagram <a href="https://www.instagram.com/iconic21868/" rel="noopener">@iconic21868</a> &nbsp; Los Osos High School, Rancho Cucamonga, CA</p>
    </div>
  </div>
</section>
'''
page('sponsor.html','Sponsor | Iconic 21868','Sponsor Iconic 21868, a FIRST Tech Challenge robotics team at Los Osos High School in Rancho Cucamonga.',sponsor)

# ---------------- 404 ----------------
nf = '''
<section class="page-head" style="padding-bottom:120px">
  <div class="wrap">
    <h1>This page took a wrong turn</h1>
    <p class="lede">The page you were looking for is not here. It may have moved when we rebuilt the site.</p>
    <div class="actions"><a class="btn" href="/">Go to the home page</a><a class="btn ghost" href="/team.html">Meet the team</a></div>
  </div>
</section>
'''
page('404.html','Page Not Found | Iconic 21868','This page could not be found.',nf)

# ---------------- extras ----------------
fav = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><polygon points="32,3 57,17.5 57,46.5 32,61 7,46.5 7,17.5" fill="#1b1d22"/><circle cx="32" cy="32" r="12" fill="#fff"/><circle cx="32" cy="32" r="5" fill="#1b1d22"/></svg>'
(OUT/'assets/favicon.svg').write_text(fav)
pages = ['','team.html','robot.html','outreach.html','season.html','sponsor.html']
(OUT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'  <url><loc>{SITE}/{p}</loc></url>\n' for p in pages) + '</urlset>\n')
(OUT/'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n')
print('built')

# ---------------- search index ----------------
IDX = []
def add(t,g,u,k=''): IDX.append({'t':t,'g':g,'u':u,'k':k})
for u,t,g in [('index.html','Home','Iconic 21868 home page'),('team.html','Team','Captain, subteams, interns and mentors'),('robot.html','Robot','Robot builds, code and photos'),('outreach.html','Outreach','Community events and demos'),('season.html','Season results','Events, records and awards'),('sponsor.html','Sponsor us','Sponsor levels and how to help')]:
    add(t,g,u,'page')
for u,t,g,k in [('team.html#leadership','Team leadership','Team page','captain leads'),('team.html#join','Join Iconic','Team page','recruit member sign up'),('team.html#mentors','Mentors','Team page','Dr. Zeng Ashley'),
                ('robot.html#story','The build story','Robot page','V1 V5 versions season'),('robot.html#evolution','How each system evolved','Robot page','intake launcher drivetrain compare'),
                ('robot.html#gameplan','Game plan','Robot page','autonomous teleop endgame'),('robot.html#subsystems','Subsystems and launcher diagram','Robot page','drivetrain intake gecko wheels'),
                ('robot.html#code','The code','Robot page','java teleop autonomous programming'),('robot.html#gallery','Build photos','Robot page','gallery pictures'),
                ('outreach.html#book','Book a robot demo','Outreach page','event school library'),('outreach.html#speakers','Robotics Day speakers','Outreach page','Yu Sun Tse Yang Theresa Klemme Amy Zhang'),
                ('season.html#awards','Awards and milestones','Season page','Think Connect Promote championship'),('season.html#results','Results by season','Season page','scrimmage qualifier ranking record'),
                ('sponsor.html#faq','Sponsor questions','Sponsor page','packet in-kind'),('mailto:ftc21868@gmail.com','Email the team','ftc21868@gmail.com','contact')]:
    add(t,g,u,k)
add('Ginny Zhang','Team Captain','team.html#leadership','captain')
for t,d,p,a,m in subteams:
    for n,r in m: add(n,r,'team.html#'+t.lower(),t)
for n in interns: add(n,'Outreach Intern','team.html#interns','intern')
for n,g in [('CJUHSD Robotics Day','10 teams, first unified district robotics day'),('Rancho Cucamonga Trunk or Treat','500 residents'),('Rancho Cucamonga Egg-Shellebration','250 families'),('Los Osos STEM Fair','200 guests'),('Summer Youth Camp','30 elementary students')]:
    add(n,'Outreach event, '+g,'outreach.html','event')
(OUT/'assets/search.json').write_text(json.dumps(IDX))
print('search index', len(IDX))
