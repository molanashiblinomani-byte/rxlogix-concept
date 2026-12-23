#!/usr/bin/env python3
"""Static site generator for the RxLogix concept site (hand-coded templates, no frameworks)."""
import os, json, html, shutil, re
from data import *

OUT = "/workspace/work/rxlogix/site"
BASE404 = "/rxlogix-concept/"
LIVE = "https://molanashiblinomani-byte.github.io/rxlogix-concept/"
E = html.escape
PAGES = []  # for search index + sitemap
SINGULAR = {"webinar":"Webinar","case-study":"Case study","event":"Event","podcast":"Podcast","insight":"Insight","publication":"Publication","news":"News"}

def prefix(path):
    depth = path.count("/")
    return "../" * depth

def mod_url(P, slug): return f"{P}platform/{slug}/"
def dom_url(P, slug): return f"{P}solutions/{slug}/"

def grp_name(g): return {k: n for k, n, t in GROUPS}[g]

# ---------------- Header / footer ----------------
def header(P, lang="en", alt=None):
    ja = lang == "ja"
    L = (lambda en, jp: jp if ja else en)
    def plinks():
        out = ""
        for g, gname, task in GROUPS:
            items = "".join(f'<li><a href="{mod_url(P,m["slug"])}">{m["name"]}<span>{E(m["task"])}</span></a></li>' for m in MODULES if m["group"] == g)
            out += f'<div class="pgroup"><h3>{E(gname)}</h3><ul>{items}</ul></div>'
        return out
    sol = "".join(f'<li><a href="{dom_url(P,d["slug"])}">{d["name"]}<span>{E(d["desc"])}</span></a></li>' for d in DOMAINS[:4])
    sol2 = "".join(f'<li><a href="{dom_url(P,d["slug"])}">{d["name"]}<span>{E(d["desc"])}</span></a></li>' for d in DOMAINS[4:])
    menus = [
      ("platform", L("Platform","プラットフォーム"), L("Products by task","タスク別の製品"), L("14 connected modules on one governed data foundation, grouped by the job you need done.","1つのデータ基盤上の14モジュールを、目的別に。"), f'{plinks()}', f'{P}platform/', L("See the whole platform","プラットフォーム全体")),
      ("solutions", L("Solutions","ソリューション"), L("Safety domains","安全性ドメイン"), L("Eight safety and medical domains, each with a recommended starting product.","8つの安全性・医療ドメインと推奨製品。"), f'<div class="pgroup"><h3>Domains</h3><ul>{sol}</ul></div><div class="pgroup"><h3>&nbsp;</h3><ul>{sol2}</ul></div>', f'{P}solutions/', L("All 8 domains","全8ドメイン")),
      ("pvone", "PVOne.AI", L("Intelligence layer","インテリジェンス層"), L("One governed AI layer across cases, reporting and signals. AI suggests; qualified people decide.","症例・報告・シグナルを横断する統制されたAI。"), f'<div class="pgroup"><h3>Explore</h3><ul><li><a href="{P}pvone-ai/#use-cases">Use cases<span>Cases, reporting and signal review</span></a></li><li><a href="{P}pvone-ai/#agents">AI agents<span>Purpose, trigger, output, review point</span></a></li><li><a href="{P}pvone-ai/#governance">AI governance<span>Every decision traceable</span></a></li></ul></div>', f'{P}pvone-ai/', "PVOne.AI"),
      ("interact", L("Interact","インタラクト"), L("Watch, read, join","視聴・閲覧・参加"), L("Webinars, case studies, events and podcasts. Find a recording without knowing a product name.","ウェビナー、事例、イベント、ポッドキャスト。"), f'<div class="pgroup"><h3>Content types</h3><ul><li><a href="{P}interact/?format=webinar">Webinars<span>Register or watch recordings</span></a></li><li><a href="{P}interact/?format=case-study">Case Studies<span>Measured customer outcomes</span></a></li><li><a href="{P}interact/?format=event">Events<span>Meet the team</span></a></li><li><a href="{P}interact/?format=podcast">Podcasts<span>Listen with transcript</span></a></li></ul></div><div class="pgroup"><h3>&nbsp;</h3><ul><li><a href="{P}interact/?format=insight">Insights<span>Articles and analysis</span></a></li><li><a href="{P}interact/?format=publication">Publications<span>Brochures and papers</span></a></li><li><a href="{P}interact/?format=news">News<span>Company announcements</span></a></li></ul></div>', f'{P}interact/', L("Browse everything","すべて見る")),
      ("company", L("Company","会社情報"), L("About RxLogix","RxLogixについて"), L("Purpose, people, places and partners behind the platform.","会社の目的、人材、拠点、パートナー。"), f'<div class="pgroup"><h3>Company</h3><ul><li><a href="{P}company/">About<span>Mission and strengths</span></a></li><li><a href="{P}company/#leadership">Leadership<span>Who leads RxLogix</span></a></li><li><a href="{P}company/#locations">Locations<span>Offices by region</span></a></li></ul></div><div class="pgroup"><h3>&nbsp;</h3><ul><li><a href="{P}company/#careers">Careers<span>Open positions</span></a></li><li><a href="{P}company/#partners">Partners<span>Partner with us</span></a></li><li><a href="{P}contact/">Contact<span>Sales, support, safety</span></a></li></ul></div>', f'{P}company/', L("About RxLogix","会社概要")),
    ]
    nav = ""; panels = ""
    for key, label, h, intro, body, url, allx in menus:
        nav += f'<li><button class="navbtn" aria-expanded="false" aria-controls="m-{key}">{label}{icon("chev")}</button></li>'
        panels += f'<div class="panel" id="m-{key}" hidden><div class="wrap"><div class="panel-intro"><span class="eyebrow">{E(h)}</span><h2>{label}</h2><p>{E(intro)}</p><a class="more" href="{url}">{E(allx)}</a></div><div class="pgroups">{body}</div></div></div>'
    # mobile: all links visible at once (no extra expansion)
    mob = f'<h2>{L("Platform — products by task","プラットフォーム")}</h2><ul>'
    for g, gname, task in GROUPS:
        mob += f'<li class="mgrp">{E(task)}</li>' + "".join(f'<li><a href="{mod_url(P,m["slug"])}">{m["name"]}</a></li>' for m in MODULES if m["group"] == g)
    mob += f'<li><a href="{P}platform/">{L("Platform overview","概要")}</a></li></ul>'
    mob += f'<h2>{L("Solutions — domains","ソリューション")}</h2><ul>' + "".join(f'<li><a href="{dom_url(P,d["slug"])}">{d["name"]}</a></li>' for d in DOMAINS) + '</ul>'
    mob += f'<h2>PVOne.AI</h2><ul><li><a href="{P}pvone-ai/">PVOne.AI</a></li><li><a href="{P}pvone-ai/#governance">AI governance</a></li></ul>'
    mob += f'<h2>{L("Interact","インタラクト")}</h2><ul><li><a href="{P}interact/?format=webinar">Webinars</a></li><li><a href="{P}interact/?format=case-study">Case Studies</a></li><li><a href="{P}interact/?format=event">Events</a></li><li><a href="{P}interact/?format=podcast">Podcasts</a></li></ul>'
    mob += f'<h2>{L("Company","会社情報")}</h2><ul><li><a href="{P}company/">About</a></li><li><a href="{P}company/#careers">Careers</a></li><li><a href="{P}contact/">Contact</a></li><li><a href="{P}search/">Search</a></li></ul>'
    langhref = alt if alt else (f"{P}ja/" if not ja else f"{P}")
    langlbl = "日本語" if not ja else "English"
    home = P if not ja else f"{P}ja/"
    demo = f"{P}request-a-demo/" if not ja else f"{P}ja/request-a-demo/"
    return f'''<a class="skip" href="#main">{L("Skip to content","本文へスキップ")}</a>
<header class="hdr"><div class="wrap">
<a class="brand" href="{home}" aria-label="RxLogix home (concept)"><span class="wordmark">Rx<b>Logix</b></span><small>Concept</small></a>
<nav aria-label="{L('Main','メイン')}"><ul class="nav">{nav}</ul></nav>
<div class="hdr-tools">
<a class="iconbtn search-link" href="{P}search/" aria-label="{L('Search','検索')}">{icon("search")}</a>
<a class="iconbtn lang-full" href="{langhref}" lang="{'ja' if not ja else 'en'}" hreflang="{'ja' if not ja else 'en'}">{icon("globe")}{langlbl}</a>
<a class="btn sm" href="{demo}">{L("Request a Demo","デモを依頼")}</a>
<button class="iconbtn menu-toggle" aria-expanded="false" aria-controls="mnav" data-open="{L('Menu','メニュー')}" data-close="{L('Close','閉じる')}">{icon("menu")}<span class="lbl">{L('Menu','メニュー')}</span></button>
</div></div>{panels}
<div class="mnav" id="mnav" hidden><a class="chip" href="{langhref}">{icon("globe")}{langlbl}</a>{mob}</div>
</header>'''

def footer(P, lang="en"):
    ja = lang == "ja"
    cols = [
      ("Platform", [(m["name"], mod_url(P, m["slug"])) for m in MODULES if m.get("core")] + [("PV DataHub", mod_url(P,"pv-datahub")), ("All 14 modules", f"{P}platform/")]),
      ("Solutions", [(d["name"], dom_url(P, d["slug"])) for d in DOMAINS[:5]] + [("All 8 domains", f"{P}solutions/")]),
      ("Interact", [("Webinars", f"{P}interact/?format=webinar"), ("Case studies", f"{P}interact/?format=case-study"), ("Events", f"{P}interact/?format=event"), ("Podcasts", f"{P}interact/?format=podcast"), ("PVOne.AI", f"{P}pvone-ai/")]),
      ("Company", [("About", f"{P}company/"), ("Careers", f"{P}company/#careers"), ("Contact", f"{P}contact/"), ("Trust Center", f"{P}trust/"), ("Privacy", f"{P}privacy/"), ("Safety reporting", f"{P}safety-reporting/")]),
    ]
    c = ""
    for h, links in cols:
        lis = "".join(f'<li><a href="{u}">{E(t)}</a></li>' for t, u in links)
        if h == "Company": lis += '<li><button type="button" data-open-prefs>Cookie choices</button></li>'
        c += f'<div><h2>{h}</h2><ul>{lis}</ul></div>'
    note = ("Ali Digital Services が Freelancer コンテスト用に制作したコンセプトサイトです。RxLogix とは提携・承認関係にありません。" if ja else "")
    return f'''<footer class="ftr"><div class="wrap"><div class="ftr-grid">
<div><a class="brand" href="{P}"><span class="wordmark">Rx<b>Logix</b></span></a><p style="color:var(--muted);max-width:320px;margin-top:10px">One platform for drug safety: case management, reporting, signals and governed AI on one source of truth.</p><a class="btn sm" href="{P}request-a-demo/?from=footer">Request a Demo</a>
<p class="honesty"><strong>Concept site by Ali Digital Services for a Freelancer contest. Not affiliated with or endorsed by RxLogix.</strong> Product names and published figures come from rxlogix.com and the contest brief; all examples use synthetic data. {note}</p></div>
{c}</div>
<div class="ftr-base"><span>Hand-coded HTML, CSS and JavaScript · No trackers · No AI-generated images</span><span><a href="{P}">English</a> · <a href="{P}ja/" lang="ja">日本語</a> · <a href="{P}search/">Search</a></span></div>
</div></footer>
<dialog class="film" id="filmDialog" aria-labeledby="filmTitle"><div class="film-head"><h2 id="filmTitle">Film</h2><button class="closebtn" type="button">Close ✕</button></div>{player_html("dlgPlayer", None)}</dialog>
<dialog class="prefs" id="prefsDialog" aria-labeledby="prefsH"><h2 id="prefsH">Cookie choices</h2><p>This concept site sets no optional cookies or trackers. At launch, optional analytics would wait for your approval here and stop if you withdraw.</p><p id="prefsState" role="status"></p><div class="cta-row"><button class="btn sm" data-consent="accepted">Accept</button><button class="btn sm ghost" data-consent="rejected">Reject</button><button class="btn sm ghost" data-consent="withdrawn">Withdraw</button><button class="btn sm dark" data-close-prefs>Done</button></div></dialog>'''

def player_html(pid, film, title=None, sub="Silent, code-drawn demo · captions on"):
    attrs = f' data-film="{film}"' if film else ' data-film="brand"'
    t = E(title or (FILMS[film]["title"] if film else FILMS["brand"]["title"]))
    return f'''<div class="player" id="{pid}"{attrs} tabindex="-1" role="region" aria-label="Video player" data-play='{icon("play")}' data-pause='{icon("pause")}'>
<div class="stage"></div>
<div class="poster"><button class="bigplay" type="button" aria-label="Play">{icon("play")}</button><h3>{t}</h3><p>{E(sub)}</p></div>
<div class="caption" aria-live="polite"></div>
<div class="controls"><button class="pp" type="button" aria-label="Play">{icon("play")}</button><input type="range" min="0" value="0" aria-label="Seek"><span class="t">0:00</span><button class="ccb" type="button" aria-pressed="true" aria-label="Captions">{icon("cc")}</button></div>
</div><details class="transcript more-panel"><summary>Transcript</summary><div><ol></ol></div></details>'''

def page(path, title, desc, body, lang="en", alt=None, P=None):
    P = P if P is not None else prefix(path)
    canon = LIVE + path.replace("index.html", "")
    films = json.dumps({k: dict(title=v["title"], length=v["length"], scenes=v["scenes"]) for k, v in FILMS.items()})
    alt_tags = ""
    if path in ("index.html", "ja/index.html"):
        alt_tags = f'<link rel="alternate" hreflang="en" href="{LIVE}"><link rel="alternate" hreflang="ja" href="{LIVE}ja/">'
    doc = f'''<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc)}"><link rel="canonical" href="{canon}">{alt_tags}
<meta name="robots" content="noindex"><meta name="theme-color" content="#C2410C">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='8' fill='%23C2410C'/%3E%3Ctext x='16' y='22' font-family='Arial' font-weight='900' font-size='15' fill='white' text-anchor='middle'%3ERx%3C/text%3E%3C/svg%3E">
<link rel="stylesheet" href="{P}assets/site.css">
<script type="application/ld+json">{json.dumps({"@context":"https://schema.org","@type":"WebPage","name":title,"description":desc,"inLanguage":lang})}</script>
</head><body>
{header(P, lang, alt)}
<main id="main" tabindex="-1">{body}</main>
{footer(P, lang)}
<script>window.RX_FILMS={films};</script><script src="{P}assets/site.js" defer></script>
</body></html>'''
    fp = os.path.join(OUT, path); os.makedirs(os.path.dirname(fp), exist_ok=True)
    open(fp, "w").write(doc)

def crumbs(P, items):
    li = ""
    for i, (t, u) in enumerate(items):
        if i == len(items) - 1: li += f'<li><span aria-current="page">{E(t)}</span></li>'
        else: li += f'<li><a href="{u}">{E(t)}</a></li>'
    return f'<nav class="crumbs wrap" aria-label="Breadcrumb"><ol>{li}</ol></nav>'

def reg(title, url, cat, desc, keys=""):
    PAGES.append(dict(t=title, u=url, c=cat, d=desc, k=keys))

# ---------------- Visual components (SVG / HTML drawn in code) ----------------
def hero_svg():
    nodes = [(260, 70, "Manage cases", "case"), (90, 300, "Prepare reports", "reports"), (430, 300, "Detect signals", "signal")]
    s = '<svg viewBox="0 0 520 470" role="img" aria-labeledby="heroSvgT" xmlns="http://www.w3.org/2000/svg"><title id="heroSvgT">Diagram: three core products connected to the PVOne.AI intelligence layer, all on the PV DataHub data foundation</title>'
    s += '<defs><radialGradient id="g1" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#FFE4D1"/><stop offset="1" stop-color="#FFF4EC" stop-opacity="0"/></radialGradient></defs>'
    s += '<circle cx="260" cy="220" r="210" fill="url(#g1)"/>'
    s += '<circle cx="260" cy="220" r="150" fill="none" stroke="#F3C6A5" stroke-width="1.5" class="dash"/>'
    for x, y, t, ic in nodes:
        s += f'<line x1="260" y1="220" x2="{x}" y2="{y}" stroke="#F47A20" stroke-width="2" stroke-dasharray="4 6"/>'
    # module satellites
    import math
    for (x, y, t, ic), n in zip(nodes, [4, 5, 4]):
        for i in range(n):
            a = (i / n) * 2 * math.pi + 0.4
            sx, sy = x + 62 * math.cos(a), y + 62 * math.sin(a)
            s += f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="7" fill="#fff" stroke="#E8590C" stroke-width="2"/>'
    for x, y, t, ic in nodes:
        s += f'<circle cx="{x}" cy="{y}" r="44" fill="#fff" stroke="#E8590C" stroke-width="3"/>'
        s += f'<g transform="translate({x-14},{y-24}) scale(1.17)" fill="none" stroke="#C2410C" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{ICONS[ic]}</g>'
        s += f'<text x="{x}" y="{y+22}" text-anchor="middle" font-size="11" font-weight="800" fill="#14161A" font-family="system-ui,Arial">{t.split()[1].upper()}</text>'
    s += '<circle cx="260" cy="220" r="66" fill="#1E3A8A" class="orbit-pulse" opacity=".12"/>'
    s += '<circle cx="260" cy="220" r="56" fill="#1E3A8A"/><text x="260" y="216" text-anchor="middle" font-size="15" font-weight="900" fill="#fff" font-family="system-ui,Arial">PVOne.AI</text><text x="260" y="234" text-anchor="middle" font-size="9.5" font-weight="600" fill="#C7D2FE" font-family="system-ui,Arial">intelligence layer</text>'
    s += '<rect x="40" y="400" width="440" height="50" rx="14" fill="#14161A"/><text x="260" y="431" text-anchor="middle" font-size="15" font-weight="800" fill="#fff" font-family="system-ui,Arial">PV DataHub · one governed source of truth</text>'
    s += '<line x1="90" y1="344" x2="90" y2="400" stroke="#9AA1AC" stroke-width="2"/><line x1="430" y1="344" x2="430" y2="400" stroke="#9AA1AC" stroke-width="2"/><line x1="260" y1="276" x2="260" y2="400" stroke="#9AA1AC" stroke-width="2"/>'
    s += '</svg>'
    return s

def mini_case():
    rows = [("CS-04817", "Review", "now"), ("CS-04818", "Follow-up", ""), ("CS-04819", "Submitted", "done")]
    r = "".join(f'<div style="display:flex;justify-content:space-between;align-items:center;background:#fff;border:1px solid #E6E8EC;border-radius:8px;padding:8px 10px;margin-bottom:6px;font-size:.8rem"><b style="color:#14161A">{a}</b><ul class="steps" style="margin:0"><li class="{c}">{b}</li></ul></div>' for a, b, c in rows)
    return f'<div class="mini" aria-hidden="true">{r}</div>'

def mini_reports():
    return '<div class="mini" aria-hidden="true"><div style="font-size:.78rem;font-weight:800;color:#4B5563;margin-bottom:8px">PBRER · Jan–Jun (synthetic)</div><div class="bars"><span style="height:40%"></span><span style="height:62%"></span><span style="height:50%"></span><span class="hi" style="height:88%"></span><span style="height:70%"></span><span style="height:58%"></span></div><div style="display:flex;justify-content:space-between;font-size:.72rem;color:#4B5563;margin-top:6px"><span>Jan</span><span>Jun</span></div></div>'

def mini_signal():
    return '<div class="mini" aria-hidden="true"><svg viewBox="0 0 260 110"><polyline points="0,90 30,84 60,88 90,76 120,80 150,60 180,64 210,30 240,36 260,22" fill="none" stroke="#9AA1AC" stroke-width="2"/><line x1="0" y1="55" x2="260" y2="55" stroke="#E8590C" stroke-dasharray="4 4"/><circle cx="210" cy="30" r="7" fill="#C2410C"/><text x="150" y="20" font-size="11" font-weight="800" fill="#14161A" font-family="system-ui,Arial">Alert · PRR 3.1</text><text x="4" y="50" font-size="9" fill="#4B5563" font-family="system-ui,Arial">threshold</text></svg></div>'

def app_mock(m, big=True):
    ex = m["ex"]
    rows = "".join(f"<dt>{E(k)}</dt><dd>{E(v)}</dd>" for k, v in ex["rows"])
    steps = "".join(f'<li class="{"done" if i < ex["now"] else ("now" if i == ex["now"] else "")}">{E(s)}</li>' for i, s in enumerate(ex["steps"]))
    bars = ""
    if ex.get("bars"):
        mx = max(ex["bars"])
        bars = '<div class="bars" style="margin-bottom:10px">' + "".join(f'<span class="{"hi" if b==mx else ""}" style="height:{int(b/mx*100)}%"></span>' for b in ex["bars"]) + '</div>'
    side = "".join(f'<span class="{"on" if i==1 else ""}" style="width:{w}%"></span>' for i, w in enumerate([80, 90, 60, 75, 55, 70]))
    return f'''<figure class="app" style="margin:0" aria-label="Product screen mock-up for {E(m['name'])} with synthetic data">
<div class="app-bar" aria-hidden="true"><i></i><i></i><i></i><b>{E(m['name'])}</b></div>
<div class="app-body"><div class="app-side" aria-hidden="true"><em>{E(m['abbr'])}</em>{side}</div>
<div class="app-main"><h4>{E(ex['title'])}<span class="synth">Synthetic data</span></h4>
<ul class="steps" aria-label="Workflow status">{steps}</ul>{bars}<dl class="kv">{rows}</dl><p class="note" style="margin:0">{E(ex['note'])}</p></div></div>
<figcaption class="sr-only">{E(ex['note'])}</figcaption></figure>'''

def mod_card(P, m):
    return f'<a class="card mod-card" href="{mod_url(P,m["slug"])}" data-tags="{m["group"]}"><span class="abbr">{m["abbr"]}</span><span class="ico">{icon(m["icon"])}</span><span class="task-tag">{E(m["task"])}</span><h3>{m["name"]}</h3><p>{E(m["benefit"])}</p><span class="grp">{grp_name(m["group"])}</span></a>'

def cta_band(P, h="See it with your own workflow", p="A 30-minute walkthrough of the platform, tailored to your products and domains.", q=""):
    return f'<section><div class="wrap"><div class="cta-band"><div><h2>{E(h)}</h2><p>{E(p)}</p></div><div class="cta-row"><a class="btn" href="{P}request-a-demo/{q}">Request a Demo</a><a class="btn ghost" href="{P}interact/?format=webinar">Watch a session</a></div></div></div></section>'

# ---------------- Pages ----------------
def build_home():
    P = ""
    core = [MOD["pv-case-management"], MOD["pv-reports"], MOD["pv-signal"]]
    minis = [mini_case(), mini_reports(), mini_signal()]
    corec = "".join(f'<a class="card prod-card" href="{mod_url(P,m["slug"])}">{mi}<span class="task-tag">{E(m["task"])}</span><h3>{m["name"]}</h3><p>{E(m["benefit"])}</p></a>' for m, mi in zip(core, minis))
    doms = "".join(f'<a class="dom" href="{dom_url(P,d["slug"])}"><span class="ico">{icon(d["icon"])}</span>{d["name"]}</a>' for d in DOMAINS)
    news = [i for i in INTERACT if i["id"] in ("w2", "n1", "e1")]
    newsc = "".join(f'<a class="card news" href="{P}interact/?format={i["fmt"]}"><div class="meta">{SINGULAR[i["fmt"]]} · {E(i["date"])}</div><h3>{E(i["title"])}</h3><p>{E(i["desc"])}</p></a>' for i in news)
    body = f'''
<section class="hero"><div class="wrap">
<div><span class="eyebrow">Unified drug safety platform</span>
<h1>You discover medicines. <span class="o">We power drug safety.</span></h1>
<p class="lead">One AI-powered pharmacovigilance platform for case management, safety reporting and signal detection, on one governed source of truth.</p>
<div class="cta-row"><a class="btn" href="{P}platform/">Explore the Platform</a><button class="btn ghost" type="button" data-open-film="brand">{icon("play")}Watch Film</button></div>
<div class="tasks"><span>I want to:</span><a class="chip" href="{P}platform/">{icon("search")}Find a product</a><a class="chip" href="{P}interact/?format=webinar">{icon("play")}Play a recording</a><a class="chip" href="{P}request-a-demo/?from=home-hero">{icon("demo")}Request a demo</a></div>
</div>
<div class="hero-art">{hero_svg()}</div>
</div></section>

<section style="padding-top:8px" aria-labeledby="eqH"><div class="wrap">
<h2 id="eqH" class="sr-only">The platform equation</h2>
<div class="equation">
<a class="eq-item" href="{P}platform/#core"><span class="eq-num">3</span><span class="eq-label">Core Products</span><span class="eq-hint">Cases, reports, signals</span></a><span class="eq-op" aria-hidden="true">×</span>
<a class="eq-item" href="{P}platform/"><span class="eq-num">14</span><span class="eq-label">Connected Modules</span><span class="eq-hint">The full module list</span></a><span class="eq-op" aria-hidden="true">×</span>
<a class="eq-item" href="{P}solutions/"><span class="eq-num">8</span><span class="eq-label">Domains</span><span class="eq-hint">Human health to devices</span></a><span class="eq-op" aria-hidden="true">×</span>
<a class="eq-item" href="{P}pvone-ai/"><span class="eq-num">1</span><span class="eq-label">Intelligence Layer</span><span class="eq-hint">PVOne.AI across all</span></a>
</div></div></section>

<section class="sec-soft" aria-labeledby="coreH"><div class="wrap">
<div class="sec-head"><div><span class="eyebrow">Start with the task</span><h2 id="coreH">Three core products</h2></div><p>Pick the job you need done. Each product opens directly — no film required.</p></div>
<div class="grid g3">{corec}</div>
<p style="margin-top:20px"><a class="more" href="{P}platform/">Explore the Platform: all 14 modules</a></p>
</div></section>

<section aria-labeledby="domH"><div class="wrap">
<div class="sec-head"><div><span class="eyebrow">Solutions</span><h2 id="domH">Eight safety domains</h2></div><p>From human health to medical devices, each domain starts with a recommended product.</p></div>
<div class="dom-grid">{doms}</div>
</div></section>

<section class="sec-tint" aria-labeledby="aiH"><div class="wrap two">
<div><span class="eyebrow">PVOne.AI</span><h2 id="aiH">AI suggests. Your reviewer decides.</h2><p class="lead">One governed intelligence layer drafts the work; qualified people make every decision, and each step is recorded.</p><a class="more" href="{P}pvone-ai/#governance">See this example on PVOne.AI</a></div>
<div class="ai-ex">
<div class="sugg"><span class="tag ai">{icon("spark")} AI suggestion</span><p style="margin:0;color:var(--ink)"><strong>Seriousness:</strong> Hospitalization</p><div class="conf" aria-hidden="true"><span style="width:92%"></span></div><small style="color:#1E3A8A;font-weight:700">Confidence 0.92 · model v2.4 (sample)</small></div>
<div class="decis"><span class="tag hu">{icon("check")} Reviewer decision</span><p style="margin:0;color:var(--ink)"><strong>Seriousness:</strong> Life-threatening</p><small style="color:var(--ok);font-weight:700">Corrected by case reviewer · recorded in audit trail</small></div>
</div></div></section>

<section aria-labeledby="valH"><div class="wrap">
<div class="sec-head"><div><span class="eyebrow">Business value</span><h2 id="valH">Published results</h2></div><p>Figures as published by RxLogix. Scope and evidence are linked under each number.</p></div>
<div class="grid g4">
<div class="metric"><div class="n">60–80%</div><div class="u">fewer manual touchpoints</div><p>Scope: platform automation, as stated on rxlogix.com.</p><a href="https://rxlogix.com/" rel="noopener">Source: rxlogix.com</a></div>
<div class="metric"><div class="n">80%</div><div class="u">faster reporting</div><p>Scope: safety reporting, as stated on rxlogix.com.</p><a href="https://rxlogix.com/" rel="noopener">Source: rxlogix.com</a></div>
<div class="metric"><div class="n">30–50%</div><div class="u">operational cost reduction</div><p>Scope: operations cost, as stated on rxlogix.com.</p><a href="https://rxlogix.com/" rel="noopener">Source: rxlogix.com</a></div>
<div class="metric"><div class="n">4–6 mo</div><div class="u">typical deployment</div><p>Versus 12–24 months for legacy systems, per RxLogix.</p><a href="https://rxlogix.com/company/" rel="noopener">Source: rxlogix.com/company</a></div>
</div></div></section>

<section class="sec-soft" aria-labeledby="trustH"><div class="wrap two">
<div><span class="eyebrow">Global trust</span><h2 id="trustH">Trusted where safety is regulated</h2><p class="lead">RxLogix reports FDA use for 4+ years and an EMA go-live in December 2025.</p><a class="more" href="{P}trust/">Open the Trust Center</a></div>
<div><div class="trust-row">
<span class="badge">{icon("check")}FDA · operational 4+ years</span><span class="badge">{icon("check")}EMA · live Dec 2025</span><span class="badge">{icon("check")}GxP &amp; 21 CFR Part 11 aligned</span><span class="badge">{icon("check")}GVP Module IX</span><span class="badge">{icon("check")}8 of top 10 pharma</span></div>
<p style="font-size:.88rem;color:var(--muted);margin-top:14px">References as published on rxlogix.com/company; no endorsement implied. Customer logos appear only with current permission.</p></div>
</div></section>

<section aria-labeledby="storyH"><div class="wrap two">
<div><span class="eyebrow">Success story</span><h2 id="storyH" class="quote">A global top 10 pharma cut PV processing time by</h2><div class="big-stat">53%</div><p style="color:var(--muted)">PV Case Management · figure as published by RxLogix.</p><a class="more" href="{P}interact/?format=case-study">Read the full story</a></div>
<div class="card" style="background:var(--soft)"><p class="quote" style="font-size:1.35rem">“What we spent days compiling — now takes minutes.”</p><p style="margin-top:12px"><strong style="color:var(--ink)">Director, Safety Systems</strong> · customer quote published on rxlogix.com</p></div>
</div></section>

<section class="sec-soft" aria-labeledby="newH"><div class="wrap">
<div class="sec-head"><div><span class="eyebrow">What’s new</span><h2 id="newH">From Interact</h2></div><a class="more" href="{P}interact/">All webinars, events and news</a></div>
<div class="grid g3">{newsc}</div>
</div></section>
{cta_band(P, "Ready to see one platform for drug safety?", "Book a tailored demo. It opens the same form as the header button.", "?from=home")}
'''
    page("index.html", "RxLogix — You discover medicines. We power drug safety. (Concept)", "Unified AI-powered pharmacovigilance platform: case management, safety reporting, signal detection and PVOne.AI. Concept site.", body)
    reg("Home", "", "Home", "You discover medicines. We power drug safety.", "home rxlogix")

def build_platform():
    P = "../"
    cards = "".join(mod_card(P, m) for m in MODULES)
    chips = '<button class="chip" data-v="all" aria-pressed="true">All 14</button>' + "".join(f'<button class="chip" data-v="{g}" aria-pressed="false">{E(n)} ({sum(1 for m in MODULES if m["group"]==g)})</button>' for g, n, t in GROUPS)
    cols = ""
    for g, n, t in GROUPS[:3]:
        lis = "".join(f'<li><a href="{mod_url(P,m["slug"])}">{m["name"]}</a></li>' for m in MODULES if m["group"] == g)
        cols += f'<div class="arch-col" data-g="{g}"><h3>{E(n)} <span class="task-tag">{E(t)}</span></h3><ul>{lis}</ul></div>'
    picks = "".join(f'<button class="chip arch-pick" data-g="{g}" aria-pressed="false">{E(n)}</button>' for g, n, t in GROUPS[:3])
    core = "".join(f'<a class="card" href="{mod_url(P,s)}"><span class="ico">{icon(MOD[s]["icon"])}</span><span class="task-tag">{E(MOD[s]["task"])}</span><h3>{MOD[s]["name"]}</h3><p>{E(MOD[s]["benefit"])}</p></a>' for s in ("pv-case-management", "pv-reports", "pv-signal"))
    body = f'''{crumbs(P, [("Home", P), ("Platform", "")])}
<section class="phero"><div class="wrap"><div class="inner"><span class="eyebrow">The RxLogix Platform</span><h1>One platform. 14 connected modules.</h1><p class="lead">Three core products and a shared data foundation, with PVOne.AI working across all of them. Filter by the job you need done.</p>
<div class="cta-row"><a class="btn" href="{P}request-a-demo/?from=platform">Request a Demo</a><a class="btn ghost" href="#architecture">See how it connects</a></div></div></div></section>
<section class="sec-soft" id="explorer" aria-labeledby="exH" style="padding-top:48px"><div class="wrap">
<h2 id="exH">Module explorer</h2>
<div class="filters" role="group" aria-label="Filter modules by product" data-filter-list="#modGrid" data-unit="modules">{chips}</div>
<p class="count" role="status" aria-live="polite">Showing 14 modules</p>
<div class="grid g4" id="modGrid">{cards}</div>
</div></section>
<section id="core" aria-labeledby="coreH"><div class="wrap"><div class="sec-head"><div><span class="eyebrow">3 core products</span><h2 id="coreH">Where most teams start</h2></div><p>Case management, reporting and signal detection, each with its connected modules.</p></div><div class="grid g3">{core}</div></div></section>
<section class="sec-tint" id="architecture" aria-labeledby="arH"><div class="wrap">
<div class="sec-head"><div><span class="eyebrow">Architecture</span><h2 id="arH">How the platform connects</h2></div><p>PV DataHub is the shared data foundation. PVOne.AI is the intelligence layer across all three products — not a module.</p></div>
<div class="filters" role="group" aria-label="Highlight a product">{picks}</div><p id="archLive" class="sr-only" role="status" aria-live="polite"></p>
<div class="arch"><div class="arch-ai">PVOne.AI · intelligence layer across all products · <a href="{P}pvone-ai/">Explore PVOne.AI</a></div>
<div class="arch-cols">{cols}</div>
<div class="arch-hub">PV DataHub · shared data foundation for every module · <a href="{mod_url(P,'pv-datahub')}">Open PV DataHub</a></div></div>
</div></section>
<section aria-labeledby="whyH"><div class="wrap"><div class="sec-head"><div><span class="eyebrow">Why RxLogix</span><h2 id="whyH">Platform discipline, not point solutions</h2></div></div>
<div class="grid g4">
<div class="card"><h3>Breadth</h3><p>20+ applications on one platform, per rxlogix.com.</p></div>
<div class="card"><h3>Regulatory adoption</h3><p>FDA 4+ years; EMA live Dec 2025, as published.</p></div>
<div class="card"><h3>Innovation</h3><p>Governed, explainable AI embedded in workflows.</p></div>
<div class="card"><h3>Results</h3><p>4–6 month deployments vs 12–24 for legacy, per RxLogix.</p></div>
</div><details class="more-panel"><summary>Integrations and compliance details</summary><div><p>Open APIs for Argus, ArisGlobal, Veeva, Salesforce and Medidata. Validated for GxP, HIPAA, FDA and EMA; supports hybrid and cloud environments (as stated on rxlogix.com/platform). See the <a href="{P}trust/">Trust Center</a>.</p></div></details>
</div></section>
{cta_band(P)}'''
    page("platform/index.html", "Platform — 14 connected modules | RxLogix (Concept)", "Explore the RxLogix platform: PV Case Management, PV Reports, PV Signal and PV DataHub, with PVOne.AI.", body)
    reg("Platform", "platform/", "Platform", "All 14 modules by product", "platform modules products explorer architecture")

def build_module(m):
    path = f"platform/{m['slug']}/index.html"; P = "../../"
    caps = "".join(f'<div class="card"><h3>{E(t)}</h3><p>{E(d)}</p></div>' for t, d in m["caps"])
    flow = "".join(f'<li><b>{E(t)}</b><span>{E(d)}</span></li>' for t, d in m["flow"])
    rel = "".join(mod_card(P, MOD[s]) for s in m["related"])
    doms = [d for d in DOMAINS if m["slug"] in d["mods"]]
    domlinks = ", ".join(f'<a href="{dom_url(P,d["slug"])}">{d["name"]}</a>' for d in doms) or "All domains"
    if m["value"]:
        n, txt, src = m["value"]
        val = f'<div class="metric"><div class="n">{n}</div><p style="font-size:1rem;color:var(--ink);font-weight:700">{E(txt)}</p><a href="{src}" rel="noopener">Evidence: {src.replace("https://","")}</a></div>'
    else:
        val = '<p style="color:var(--muted)">Measured outcomes for this module appear here once approved in the claims register. Unapproved metrics stay hidden.</p>'
    body = f'''{crumbs(P, [("Home", P), ("Platform", P + "platform/"), (m["name"], "")])}
<section class="mhero"><div class="wrap">
<div><span class="eyebrow">{E(grp_name(m["group"]))} · {E(m["task"])}</span><h1>{m["name"]}</h1><p class="benefit">{E(m["benefit"])}</p>
<div class="cta-row" style="margin-top:22px"><a class="btn" href="{P}request-a-demo/?product={m["slug"]}&amp;from=module">Request a demo of {m["name"]}</a><a class="btn ghost" href="#example">See the example</a></div></div>
<div>{app_mock(m)}</div>
</div></section>
<section class="sec-soft" aria-labeledby="pbH"><div class="wrap two">
<div><span class="eyebrow">The business problem</span><h2 id="pbH">Why teams choose {m["name"]}</h2><p class="lead">{E(m["problem"])}</p></div>
<div><h3>Business value</h3>{val}</div>
</div></section>
<section aria-labeledby="capH"><div class="wrap"><div class="sec-head"><div><span class="eyebrow">Capabilities</span><h2 id="capH">What it does</h2></div></div><div class="grid g4">{caps}</div></div></section>
<section class="sec-soft" aria-labeledby="wfH"><div class="wrap"><div class="sec-head"><div><span class="eyebrow">Workflow</span><h2 id="wfH">How work flows</h2></div></div><ol class="flow">{flow}</ol></div></section>
<section id="example" aria-labeledby="exH"><div class="wrap two">
<div><span class="eyebrow">Worked example</span><h2 id="exH">{E(m["ex"]["title"])}</h2><p class="lead">{E(m["ex"]["note"])}</p>
<details class="more-panel"><summary>How PVOne.AI helps here</summary><div><p>{E(m["ai"])}</p><a href="{P}pvone-ai/#governance">How AI decisions are governed</a></div></details>
<details class="more-panel"><summary>Domains that use {m["name"]}</summary><div><p>{domlinks}</p></div></details>
<details class="more-panel"><summary>Data and compliance</summary><div><p>Built on <a href="{mod_url(P,'pv-datahub')}">PV DataHub</a>. Version control, audit logging and role-based access. Screens show synthetic data only; no customer or patient identifiers.</p></div></details>
</div>
<div class="card"><h3 style="margin-bottom:16px">Step by step<span class="synth">Synthetic data</span></h3><ol class="timeline">{"".join(f"<li><b>{E(k)}</b><span>{E(v)}</span></li>" for k, v in m["ex"]["rows"])}</ol></div>
</div></section>
<section class="sec-soft" aria-labeledby="relH"><div class="wrap"><div class="sec-head"><div><span class="eyebrow">Related products</span><h2 id="relH">Works with</h2></div><a class="more" href="{P}platform/">Back to all 14 modules</a></div><div class="grid g3">{rel}</div></div></section>
{cta_band(P, f"See {m['name']} in action", "We open the demo form with this module already selected.", f"?product={m['slug']}&amp;from=module")}'''
    page(path, f"{m['name']} — {m['task']} | RxLogix (Concept)", m["benefit"], body)
    reg(m["name"], f"platform/{m['slug']}/", "Module", m["benefit"], m["abbr"].lower() + " " + m["keys"] + " " + m["task"].lower())

def build_solutions():
    P = "../"
    cards = ""
    for d in DOMAINS:
        tags = " ".join(d["mods"])
        cards += f'<a class="card" href="{dom_url(P,d["slug"])}" data-tags="{tags}"><span class="ico">{icon(d["icon"])}</span><h3>{d["name"]}</h3><p>{E(d["desc"])}</p><span class="grp" style="font-size:.85rem;font-weight:700;color:var(--muted);margin-top:12px">Start with {MOD[d["rec"]]["name"]}</span></a>'
    used = []
    for d in DOMAINS:
        for s in d["mods"]:
            if s not in used: used.append(s)
    chips = '<button class="chip" data-v="all" aria-pressed="true">All 8</button>' + "".join(f'<button class="chip" data-v="{s}" aria-pressed="false">{MOD[s]["name"]}</button>' for s in used)
    body = f'''{crumbs(P, [("Home", P), ("Solutions", "")])}
<section class="phero"><div class="wrap"><div class="inner"><span class="eyebrow">Solutions</span><h1>Eight safety domains. One platform.</h1><p class="lead">Each domain connects a buyer problem to a worked example and a recommended starting product. Filter by product to see where it fits.</p></div></div></section>
<section class="sec-soft" style="padding-top:48px"><div class="wrap">
<div class="filters" role="group" aria-label="Filter domains by product" data-filter-list="#domList" data-unit="domains">{chips}</div>
<p class="count" role="status" aria-live="polite">Showing 8 domains</p>
<div class="grid g4" id="domList">{cards}</div></div></section>
{cta_band(P)}'''
    page("solutions/index.html", "Solutions — 8 safety domains | RxLogix (Concept)", "Human health, animal health, medical devices, cosmetovigilance, product complaints, medical affairs, medical inquiries and medication errors.", body)
    reg("Solutions", "solutions/", "Solutions", "All 8 safety domains", "solutions domains")

def build_domain(d):
    path = f"solutions/{d['slug']}/index.html"; P = "../../"
    rec = MOD[d["rec"]]
    rows = "".join(f"<dt>{E(k)}</dt><dd>{E(v)}</dd>" for k, v in d["ex"])
    rel = "".join(mod_card(P, MOD[s]) for s in d["mods"])
    body = f'''{crumbs(P, [("Home", P), ("Solutions", P + "solutions/"), (d["name"], "")])}
<section class="phero split"><div class="wrap">
<div><span class="eyebrow">Domain</span><h1>{d["name"]}</h1><p class="lead">{E(d["problem"])}</p>
<div class="cta-row"><a class="btn" href="{P}request-a-demo/?domain={d["slug"]}&amp;product={rec["slug"]}&amp;from=domain">Request a demo for {d["name"]}</a><a class="btn ghost" href="{P}solutions/">All domains</a></div></div>
<figure class="app" style="margin:0" aria-label="Worked example with synthetic data"><div class="app-bar" aria-hidden="true"><i></i><i></i><i></i><b>{E(d["name"])} · worked example</b></div>
<div class="app-main" style="padding:22px"><h4>Reviewed example<span class="synth">Synthetic data</span></h4><dl class="kv">{rows}</dl><p class="note" style="margin:0">Proposed product mapping to be confirmed by RxLogix Product before publication.</p></div></figure>
</div></section>
<section class="sec-tint" aria-labeledby="recH"><div class="wrap two">
<div><span class="eyebrow">Recommended starting point</span><h2 id="recH">Start with {rec["name"]}</h2><p class="lead">{E(d["why"])}</p><a class="btn" href="{mod_url(P,rec["slug"])}">Open {rec["name"]}</a></div>
<a class="card" href="{mod_url(P,rec["slug"])}"><span class="ico">{icon(rec["icon"])}</span><span class="task-tag">{E(rec["task"])}</span><h3>{rec["name"]}</h3><p>{E(rec["benefit"])}</p></a>
</div></section>
<section aria-labeledby="rpH"><div class="wrap"><div class="sec-head"><div><span class="eyebrow">Relevant products</span><h2 id="rpH">Products for {d["name"]}</h2></div><p>Availability by market is confirmed during your demo. Future features are labeled separately.</p></div><div class="grid g3">{rel}</div></div></section>
{cta_band(P, f"Talk about {d['name']}", "We pass this domain to the demo form so the session starts in the right place.", f"?domain={d['slug']}&amp;from=domain")}'''
    page(path, f"{d['name']} — Solutions | RxLogix (Concept)", d["desc"], body)
    reg(d["name"], f"solutions/{d['slug']}/", "Domain", d["desc"], d["slug"].replace("-", " "))

def build_pvone():
    P = "../"
    uses = [("pv-case-management", "Cases", "Call-center note about a rash", "Draft case with coded event (MedDRA) and seriousness", "Case processor"),
            ("pv-reports", "Reporting", "Six months of cases and exposure data", "Draft PBRER table commentary", "Medical writer"),
            ("pv-signal", "Signal review", "Disproportionality alert + 14 supporting cases", "Ranked alert with evidence summary", "Signal review team")]
    uc = "".join(f'<div class="card"><span class="task-tag">{t}</span><h3><a href="{mod_url(P,s)}">{MOD[s]["name"]}</a></h3><dl class="kv" style="margin-top:10px"><dt>Input</dt><dd>{E(i)}</dd><dt>AI output</dt><dd>{E(o)}</dd><dt>Decides</dt><dd>{E(w)}</dd></dl></div>' for s, t, i, o, w in uses)
    agents = [("intake", "Intake agent", "Turns unstructured reports into draft cases", "New email, call note or literature hit", "Draft case fields", "Case processor confirms fields", "pv-case-management", "Example"),
              ("intake", "Follow-up agent", "Proposes the most useful follow-up questions", "Case with missing data", "Draft follow-up request", "Processor approves before sending", "pv-portal", "Example"),
              ("reporting", "Narrative agent", "Drafts table commentary for periodic reports", "Approved report tables", "Draft narrative", "Medical writer edits and approves", "pv-publisher", "Example"),
              ("reporting", "Deadline agent", "Forecasts items at risk of lateness", "Workload and due dates", "Risk list", "Operations lead reassigns work", "pv-central", "Planned"),
              ("signal", "Literature agent", "Screens literature for safety signals", "New publications", "Ranked hits", "Signal scientist reviews", "pv-signal", "Example"),
              ("signal", "Evidence agent", "Summarizes cases behind an alert", "Validated alert", "Evidence summary", "Signal team records disposition", "pv-signal", "Planned")]
    ag = "".join(f'<div class="card agent" data-w="{w}"><span class="task-tag">{w.title()} · {st}{" (unreleased)" if st=="Planned" else ""}</span><h3>{n}</h3><p>{E(p)}</p><dl class="kv" style="margin-top:10px"><dt>Trigger</dt><dd>{E(tr)}</dd><dt>Output</dt><dd>{E(o)}</dd><dt>Review point</dt><dd>{E(r)}</dd><dt>Module</dt><dd><a href="{mod_url(P,mo)}">{MOD[mo]["name"]}</a></dd></dl></div>' for w, n, p, tr, o, r, mo, st in agents)
    body = f'''{crumbs(P, [("Home", P), ("PVOne.AI", "")])}
<section class="phero split"><div class="wrap"><div><span class="eyebrow">1 intelligence layer</span><h1>PVOne.AI</h1><p class="lead">The same governed AI layer supports cases, reporting and signal review. It drafts and ranks; qualified people decide, and every decision is traceable.</p><div class="cta-row"><a class="btn" href="{P}request-a-demo/?from=pvone">Request a Demo</a><button class="btn ghost" type="button" data-open-film="ai">{icon("play")}Watch 30-second demo</button></div></div>
<div class="ai-ex"><div class="sugg"><span class="tag ai">{icon("spark")} Suggests</span><p style="margin:0;color:var(--ink)">Drafts fields, narratives and rankings with a confidence score.</p></div><div class="decis"><span class="tag hu">{icon("check")} People decide</span><p style="margin:0;color:var(--ink)">A named reviewer accepts or corrects. The audit trail records both.</p></div></div></div></section>
<section class="sec-soft" id="use-cases" aria-labeledby="ucH"><div class="wrap"><div class="sec-head"><div><span class="eyebrow">Use cases</span><h2 id="ucH">One layer, three products</h2></div><p>Each use case shows the input, the AI output and the person responsible for the decision.</p></div><div class="grid g3">{uc}</div></div></section>
<section id="agents" aria-labeledby="agH"><div class="wrap"><div class="sec-head"><div><span class="eyebrow">AI agents</span><h2 id="agH">Agent directory</h2></div><p>Illustrative agents by workflow. The final list is approved by the RxLogix AI lead; unreleased agents are labeled.</p></div>
<div class="filters" id="agentChips" role="group" aria-label="Filter agents by workflow"><button class="chip" data-v="all" aria-pressed="true">All</button><button class="chip" data-v="intake" aria-pressed="false">Intake</button><button class="chip" data-v="reporting" aria-pressed="false">Reporting</button><button class="chip" data-v="signal" aria-pressed="false">Signal</button></div>
<div class="grid g3" id="agentList">{ag}</div></div></section>
<section class="sec-tint" id="governance" aria-labeledby="gvH"><div class="wrap two">
<div><span class="eyebrow">AI governance</span><h2 id="gvH">Every decision is traceable</h2><p class="lead">A reviewer can trace the original suggestion, model version, edit and recorded decision — the example from our homepage.</p><a class="btn" href="{P}request-a-demo/?from=pvone-governance">See governance in a demo</a></div>
<figure class="app" style="margin:0" aria-label="Decision history with synthetic data"><div class="app-bar" aria-hidden="true"><i></i><i></i><i></i><b>Decision history · Case CS-2026-04817</b></div><div class="app-main" style="padding:20px">
<h4>Seriousness field<span class="synth">Synthetic data</span></h4>
<ol class="flow" style="grid-template-columns:1fr;gap:8px">
<li><b>Synthetic input</b><span>“Patient admitted to ICU with airway swelling after dose.”</span></li>
<li><b>AI suggestion · model v2.4 (sample)</b><span>Hospitalization — confidence 0.92</span></li>
<li><b>Reviewer edit · case reviewer</b><span>Changed to Life-threatening (airway compromise)</span></li>
<li><b>Recorded decision</b><span>Final: Life-threatening · 2026-12-02 10:41 UTC · audit ID AU-77812</span></li>
</ol></div></figure>
</div></section>
{cta_band(P)}'''
    page("pvone-ai/index.html", "PVOne.AI — the intelligence layer | RxLogix (Concept)", "Governed, explainable AI across case management, reporting and signal detection.", body)
    reg("PVOne.AI", "pvone-ai/", "PVOne.AI", "Intelligence layer, agents and governance", "ai pvone agents governance artificial intelligence")

def build_interact():
    P = "../"
    chips = "".join(f'<button class="chip" data-v="{k}" aria-pressed="{"true" if k=="all" else "false"}">{v}</button>' for k, v in FORMATS)
    popt = '<option value="">All products</option>' + "".join(f'<option value="{m["slug"]}">{m["name"]}</option>' for m in MODULES)
    dopt = '<option value="">All domains</option>' + "".join(f'<option value="{d["slug"]}">{d["name"]}</option>' for d in DOMAINS)
    items = ""
    for i in INTERACT:
        fl = dict(FORMATS)[i["fmt"]]
        if i["status"] == "recording":
            act = f'<button class="btn sm" type="button" data-open-film="{i["film"]}">{icon("play")}{"Listen" if i["fmt"]=="podcast" else "Watch"}</button>'
        elif i["status"] == "upcoming":
            act = f'<a class="btn sm" href="{P}request-a-demo/?product={i["product"]}&amp;from=register-{i["id"]}">Register</a>'
        else:
            act = ""
        det = f'<details><summary>Read summary</summary><p>{E(i["desc"])}</p><p><a href="{mod_url(P,i["product"])}">Related: {MOD[i["product"]]["name"]}</a></p></details>'
        sp = f' · {E(i["speaker"])}' if i.get("speaker") else ""
        items += f'<article class="card res" data-fmt="{i["fmt"]}" data-product="{i["product"]}" data-domain="{i["domain"]}"><span class="fmt">{SINGULAR[i["fmt"]]}</span><h3>{E(i["title"])}</h3><p class="meta">{E(i["date"])}{sp}</p>{det}<div class="actions" style="margin-top:14px">{act}</div></article>'
    body = f'''{crumbs(P, [("Home", P), ("Interact", "")])}
<section class="phero split"><div class="wrap"><div><span class="eyebrow">Interact</span><h1>Watch, read and join</h1><p class="lead">Choose a content type first. Recordings play here with captions and a transcript — no product knowledge needed.</p></div>
<div><h2 class="sr-only">Featured recording</h2>{player_html("featPlayer", "signal", sub="Featured recording · silent code-drawn demo · captions on")}</div></div></section>
<section class="sec-soft" style="padding-top:48px" aria-labeledby="libH"><div class="wrap">
<h2 id="libH">Library</h2>
<div class="filters" id="fmtChips" role="group" aria-label="Filter by content type">{chips}</div>
<div class="selects"><label>Product<select id="fProduct">{popt}</select></label><label>Domain<select id="fDomain">{dopt}</select></label><button class="btn sm ghost reset" type="button" style="align-self:end">Clear all</button></div>
<p class="count" id="resCount" role="status" aria-live="polite"></p>
<div class="res-list" id="resList">{items}</div>
<div class="empty" id="resEmpty" hidden><p><strong>No items match these filters.</strong></p><button class="btn sm reset" type="button">Reset filters</button></div>
<p style="font-size:.88rem;color:var(--muted);margin-top:20px">Listings are illustrative sample content for this concept; figures quoted are as published by RxLogix. At launch the CMS publishes approved items and hides expired events.</p>
</div></section>
{cta_band(P)}'''
    page("interact/index.html", "Interact — webinars, case studies, events, podcasts | RxLogix (Concept)", "Find a webinar, case study, event or podcast. Filter by format, product and domain.", body)
    reg("Interact", "interact/", "Interact", "Webinars, case studies, events, podcasts", "interact webinars webinar recording case studies events podcasts news insights publications")
    reg("Webinars", "interact/?format=webinar", "Interact", "Upcoming and recorded webinars", "webinar recording watch session signal detection")

def build_company():
    P = "../"
    body = f'''{crumbs(P, [("Home", P), ("Company", "")])}
<section class="phero"><div class="wrap"><div class="inner"><span class="eyebrow">About RxLogix</span><h1>Patient safety is the mission.</h1><p class="lead">RxLogix builds pharmacovigilance technology to improve public health and patient safety worldwide — explaining complex problems in everyday language.</p></div></div></section>
<section class="sec-soft" aria-labeledby="facH"><div class="wrap"><h2 id="facH" class="sr-only">Key facts</h2><div class="grid g4">
<div class="metric"><div class="n">105+</div><div class="u">clients</div><p>46 enterprise deployments</p></div>
<div class="metric"><div class="n">8 of 10</div><div class="u">top pharma</div><p>trust RxLogix</p></div>
<div class="metric"><div class="n">20+</div><div class="u">applications</div><p>on one platform</p></div>
<div class="metric"><div class="n">4–6 mo</div><div class="u">deployments</div><p>vs 12–24 for legacy</p></div>
</div><p style="font-size:.88rem;color:var(--muted);margin-top:16px">Facts as published on <a href="https://rxlogix.com/company/" rel="noopener">rxlogix.com/company</a>.</p></div></section>
<section aria-labeledby="valH"><div class="wrap"><div class="sec-head"><div><span class="eyebrow">Values</span><h2 id="valH">What guides the team</h2></div></div><div class="grid g4">
<div class="card"><h3>Legacy</h3><p>Drive value for clients to be partners forever.</p></div><div class="card"><h3>Expertise</h3><p>Deep domain strength that yields client benefits.</p></div><div class="card"><h3>Innovation</h3><p>Advanced products and professional services.</p></div><div class="card"><h3>Commitment</h3><p>Relentless commitment to doing the right thing.</p></div></div>
<details class="more-panel"><summary>Operating principles</summary><div><p>Excellence · Own the outcome · Challenge to improve · Listen with intent · Integrity without expectation · Respect at every level · Learn relentlessly · One team, one purpose.</p></div></details></div></section>
<section class="sec-soft" id="leadership" aria-labeledby="ldH"><div class="wrap two"><div><span class="eyebrow">Leadership</span><h2 id="ldH">The people behind the platform</h2><p class="lead">Approved names, roles, portraits and short biographies are published here from RxLogix copy.</p></div><div class="card"><p>This concept does not invent people. Profile cards open a biography dialog and return focus on close once approved content is supplied.</p></div></div></section>
<section id="locations" aria-labeledby="locH"><div class="wrap two"><div><span class="eyebrow">Locations</span><h2 id="locH">Global presence</h2><p class="lead">Offices grouped by region with addresses confirmed by Operations. Teams support customers across the Americas, Europe and Asia-Pacific, including safety in Japan.</p></div><div class="card"><div class="filters" style="margin:0"><span class="chip">Americas</span><span class="chip">Europe</span><span class="chip">Asia-Pacific</span></div><p style="margin-top:12px">Regional filter shows only matching offices once addresses are approved.</p></div></div></section>
<section class="sec-tint" id="careers" aria-labeledby="crH"><div class="wrap two"><div><span class="eyebrow">Careers</span><h2 id="crH">Innovators and builders welcome</h2><p class="lead">Open roles by location and team link straight to the recruitment system.</p><a class="btn" href="https://rxlogix.com/careers/" rel="noopener">See open roles on rxlogix.com</a></div>
<div id="partners"><span class="eyebrow">Partners</span><h2>Partner with RxLogix</h2><p class="lead">CROs, FSPs and implementation consultants: inquiries go to the partner team, not the demo queue.</p><a class="btn ghost" href="{P}contact/#partners">Partner inquiry</a></div></div></section>
{cta_band(P)}'''
    page("company/index.html", "Company — About RxLogix (Concept)", "Mission, values, leadership, locations, careers and partners.", body)
    reg("Company", "company/", "Company", "About, leadership, locations, careers, partners", "company about careers jobs leadership locations partners")

def demo_form(P, lang="en"):
    ja = lang == "ja"
    L = (lambda en, jp: jp if ja else en)
    T = dict(name=L("Enter your full name.","氏名を入力してください。"), email=L("Enter your work email.","勤務先メールを入力してください。"), emailBad=L("Enter an email like name@company.com.","name@company.com の形式で入力してください。"), emailWork=L("Use your work email, not a personal one.","個人用ではなく勤務先のメールを使用してください。"), org=L("Enter your organization.","組織名を入力してください。"), country=L("Select your country.","国を選択してください。"), product=L("Select a product of interest.","関心のある製品を選択してください。"), summary=L("Please fix {n} field(s) highlighted below.","{n}件の項目を修正してください。"), sending=L("Sending…","送信中…"), retry=L("Retry","再試行"), failed=L("We could not save your request. Nothing was submitted. Please select Retry.","送信できませんでした。再試行してください。"))
    countries = ["United States", "Japan", "India", "United Kingdom", "Germany", "France", "Switzerland", "Canada", "Other"]
    copt = f'<option value="">{L("Select…","選択…")}</option>' + "".join(f'<option>{c}</option>' for c in countries)
    popt = f'<option value="">{L("Select…","選択…")}</option>'
    for g, gname, task in GROUPS:
        popt += f'<optgroup label="{E(task)}">' + "".join(f'<option value="{m["slug"]}">{m["name"]}</option>' for m in MODULES if m["group"] == g) + '</optgroup>'
    popt += f'<option value="pvone-ai">PVOne.AI</option><option value="not-sure">{L("Not sure yet","未定")}</option>'
    dopt = f'<option value="">{L("Any / not sure","指定なし")}</option>' + "".join(f'<option value="{d["slug"]}">{d["name"]}</option>' for d in DOMAINS)
    homeP = P if not ja else P + "ja/"
    return f'''<script type="application/json" id="formText">{json.dumps(T, ensure_ascii=False)}</script>
<form class="demo" id="demoForm" novalidate>
<div class="err-summary" id="errSummary" role="alert" tabindex="-1" hidden></div>
<div class="row2"><div class="field"><label for="name">{L("Full name","氏名")}</label><input id="name" name="name" autocomplete="name" aria-describedby="name-err" required><span class="err" id="name-err"></span></div>
<div class="field"><label for="email">{L("Work email","勤務先メール")}</label><input id="email" name="email" type="email" autocomplete="email" aria-describedby="email-err" required><span class="err" id="email-err"></span></div></div>
<div class="row2"><div class="field"><label for="org">{L("Organization","組織名")}</label><input id="org" name="org" autocomplete="organization" aria-describedby="org-err" required><span class="err" id="org-err"></span></div>
<div class="field"><label for="country">{L("Country","国")}</label><select id="country" name="country" autocomplete="country-name" aria-describedby="country-err" required>{copt}</select><span class="err" id="country-err"></span></div></div>
<div class="row2"><div class="field"><label for="product">{L("Product interest","関心のある製品")}</label><select id="product" name="product" aria-describedby="product-err" required>{popt}</select><span class="err" id="product-err"></span></div>
<div class="field"><label for="domain">{L("Domain","ドメイン")} <span class="opt">({L("optional","任意")})</span></label><select id="domain" name="domain">{dopt}</select></div></div>
<input type="hidden" name="source">
<label class="check"><input type="checkbox" name="consent" id="consent"> <span>{L("Send me occasional RxLogix news and events (optional — you can submit without it).","RxLogixのニュースを受け取る（任意）。")}</span></label>
<button class="btn" type="submit" style="width:100%">{L("Request my demo","デモを依頼する")}</button>
<p style="font-size:.85rem;color:var(--muted);margin:14px 0 0">{L("By submitting you agree to our","送信により")} <a href="{P}privacy/">{L("privacy notice","プライバシー通知")}</a>{L(". No file uploads or clinical details, please.","に同意したものとみなされます。")}</p>
</form>
<div class="success" id="demoSuccess" hidden tabindex="-1" role="status"><span class="tag hu">{icon("check")} {L("Request received","受付完了")}</span><h2>{L("Thank you — your demo request is saved.","ありがとうございます。デモ依頼を受け付けました。")}</h2><p>{L("Your reference","受付番号")}: <span class="ref" id="refNo"></span></p><p>{L("Product","製品")}: <strong id="refProduct"></strong></p><p><strong>{L("Next step","次のステップ")}:</strong> {L("a safety-technology specialist will email you within one business day to schedule a 30-minute session. (Concept: no data left your browser.)","1営業日以内に担当者からご連絡します。（コンセプトのため、データはブラウザ外に送信されません）")}</p><a class="btn ghost" href="{homeP}">{L("Return to home","ホームへ戻る")}</a></div>'''

def build_demo():
    P = "../"
    body = f'''{crumbs(P, [("Home", P), ("Request a Demo", "")])}
<section class="phero" style="padding-bottom:24px"><div class="wrap"><div class="inner"><span class="eyebrow">Request a Demo</span><h1>See RxLogix with your own workflow</h1><p class="lead">Five quick fields. We preselect the product you were viewing; you can change it.</p></div></div></section>
<section style="padding-top:0"><div class="wrap form-wrap"><div>{demo_form(P)}</div>
<aside><div class="card" style="margin-bottom:16px"><h3>What happens next</h3><ol style="margin:0;padding-left:1.2em;color:var(--muted)"><li>You get a reference number now.</li><li>A specialist emails within one business day.</li><li>A 30-minute demo, tailored to your products.</li></ol></div>
<div class="safety-note"><strong>Reporting a side effect?</strong> Do not use this form. Go to <a href="{P}safety-reporting/">safety reporting</a> so a trained team receives it.</div>
<p style="font-size:.85rem;color:var(--muted);margin-top:16px">Concept form: validation and confirmation run in your browser. No data is sent anywhere. At launch, requests are stored before confirmation and routed to Salesforce by territory.</p></aside></div></section>'''
    page("request-a-demo/index.html", "Request a Demo | RxLogix (Concept)", "Request a tailored RxLogix platform demo.", body)
    reg("Request a Demo", "request-a-demo/", "Demo", "Book a tailored demo", "demo request book contact sales")

def simple(path, title, eyebrow, h1, lead, inner, cat, keys):
    P = prefix(path)
    body = f'''{crumbs(P, [("Home", P), (title, "")])}
<section class="phero"><div class="wrap"><div class="inner"><span class="eyebrow">{eyebrow}</span><h1>{h1}</h1><p class="lead">{lead}</p></div></div></section>
<section class="sec-soft" style="padding-top:48px"><div class="wrap">{inner.replace("{P}", P)}</div></section>'''
    page(path, f"{title} | RxLogix (Concept)", lead, body)
    reg(title, path.replace("index.html", ""), cat, lead, keys)

def build_utils():
    simple("contact/index.html", "Contact", "Contact", "How can we help?", "Pick the right destination so your message reaches the right team first time.",
      '<div class="grid g3"><div class="card"><h3>Sales &amp; demos</h3><p>Pricing, RFIs and RFPs.</p><p style="margin-top:12px"><a class="btn sm" href="{P}request-a-demo/?from=contact">Request a Demo</a></p></div>'
      '<div class="card"><h3>Product information</h3><p>General questions about products.</p><p style="margin-top:12px"><a href="mailto:info@rxlogix.com">info@rxlogix.com</a></p></div>'
      '<div class="card"><h3>Customer support</h3><p>Existing customers use the support help desk.</p><p style="margin-top:12px"><a href="https://rxlogix.com/cloud-operations/support-help-desk/" rel="noopener">Support &amp; help desk</a></p></div>'
      '<div class="card"><h3>Careers</h3><p>Jobs and applications.</p><p style="margin-top:12px"><a href="mailto:careers@rxlogix.com">careers@rxlogix.com</a></p></div>'
      '<div class="card" id="partners"><h3>Partners</h3><p>CRO, FSP and implementation partners.</p><p style="margin-top:12px"><a href="mailto:sales@rxlogix.com?subject=Partner%20inquiry">Partner inquiry</a></p></div>'
      '<div class="card" style="border-color:#F5D48A;background:#FFF8E6"><h3>Report a side effect</h3><p style="color:#4A3500">Safety reports bypass marketing forms.</p><p style="margin-top:12px"><a class="btn sm dark" href="{P}safety-reporting/">Safety reporting</a></p></div></div>'
      '<p style="font-size:.88rem;color:var(--muted);margin-top:16px">Email addresses as published on rxlogix.com.</p>', "Company", "contact sales support careers partners email")
    simple("safety-reporting/index.html", "Safety reporting", "Safety reporting", "Reporting a side effect or product problem", "This website is not monitored for adverse events. Please report directly so trained safety staff receive it.",
      '<div class="two"><div class="card"><h3>Patients and healthcare professionals</h3><p>Contact the company that markets the medicine or device (see its label or leaflet), or your national authority — for example FDA MedWatch in the US, the Yellow Card scheme in the UK, or PMDA in Japan.</p></div>'
      '<div class="card"><h3>Misdirected reports</h3><p>If a safety report reaches RxLogix by mistake, it is passed to trained staff with the receipt time recorded and kept out of marketing systems and analytics.</p></div></div>', "Utilities", "safety adverse event report side effect")
    simple("privacy/index.html", "Privacy", "Privacy", "Privacy and cookie choices", "This concept site sets no optional cookies and runs no trackers. Your demo form entries never leave your browser.",
      '<div class="two"><div class="card"><h3>Cookie choices</h3><p>Accept, reject or withdraw consent at any time. Optional tracking would wait for approval and stop after withdrawal.</p><p style="margin-top:14px"><button class="btn sm" type="button" data-open-prefs>Open cookie choices</button></p></div>'
      '<div class="card"><h3>RxLogix privacy policy</h3><p>The official policy lives on rxlogix.com.</p><p style="margin-top:14px"><a href="https://rxlogix.com/rxlogix-privacy-policy/" rel="noopener">Read the RxLogix privacy policy</a></p></div></div>', "Utilities", "privacy cookies consent gdpr")
    simple("trust/index.html", "Trust Center", "Trust Center", "Security, validation and compliance", "How the platform is hosted, validated and reviewed. Only current certifications appear, with scope and dates.",
      '<div class="grid g3"><div class="card"><h3>Validation</h3><p>Validated for GxP, HIPAA, FDA and EMA; aligned with 21 CFR Part 11 (as stated on rxlogix.com).</p></div>'
      '<div class="card"><h3>Hosting</h3><p>Cloud-native, modular platform supporting hybrid and cloud environments, with hosting, managed services and inspection support.</p><p style="margin-top:10px"><a href="https://rxlogix.com/cloud-operations/" rel="noopener">Cloud operations</a></p></div>'
      '<div class="card"><h3>Integrations &amp; migration</h3><p>Open APIs for Argus, ArisGlobal, Veeva, Salesforce and Medidata; data migration services.</p></div>'
      '<div class="card"><h3>Audit trail</h3><p>Version control, audit logging and explainable-AI documentation.</p></div>'
      '<div class="card"><h3>Regulatory use</h3><p>FDA operational 4+ years; EMA live Dec 2025 (as published on rxlogix.com/company). No endorsement implied.</p></div>'
      '<div class="card"><h3>Restricted documents</h3><p>Security questionnaires and validation packs are shared after a reviewed request; there is no public download link.</p><p style="margin-top:10px"><a href="{P}contact/">Request access</a></p></div></div>', "Utilities", "trust security validation compliance gxp hipaa certification")
    # search
    P = "../"
    body = f'''{crumbs(P, [("Home", P), ("Search", "")])}
<section class="phero"><div class="wrap"><div class="inner"><span class="eyebrow">Search</span><h1>Search the site</h1><p class="lead">Try a task, a product or an abbreviation — for example “aggregate reporting”, “PVR” or “PVCM”.</p>
<form class="searchbox" id="searchForm" role="search" data-contact="{P}contact/"><label for="q" class="sr-only">Search</label><input id="q" name="q" type="search" placeholder="Search products, domains, topics" autocomplete="off"><button class="btn" type="submit">{icon("search")}Search</button></form>
<div id="searchOut" aria-live="polite"></div></div></div></section>
<script type="application/json" id="searchIndex">__INDEX__</script>'''
    page("search/index.html", "Search | RxLogix (Concept)", "Search products, domains and topics.", body)

def build_404():
    P = BASE404
    body = f'''<section class="phero"><div class="wrap"><div class="inner"><span class="eyebrow">Error 404</span><h1>We couldn’t find that page.</h1><p class="lead">The link may be old or mistyped. These will get you back on track.</p>
<div class="cta-row"><a class="btn" href="{P}search/">{icon("search")}Search the site</a><a class="btn ghost" href="{P}">Go to home</a><a class="btn ghost" href="{P}contact/">Contact us</a></div></div></div></section>'''
    page("404.html", "Page not found | RxLogix (Concept)", "Page not found.", body, P=P)

def build_ja():
    P = "../"
    core = [("pv-case-management", "症例を管理する", "あらゆる有害事象を受付からレビュー・提出まで一つのワークフローで。"), ("pv-reports", "報告書を作成する", "集積報告とアドホック報告を数日ではなく数分で。"), ("pv-signal", "シグナルを検出する", "散在するデータから検証済みのシグナルへ、より速く。")]
    minis = [mini_case(), mini_reports(), mini_signal()]
    corec = "".join(f'<a class="card prod-card" href="{mod_url(P,s)}" hreflang="en">{mi}<span class="task-tag">{t}</span><h3>{MOD[s]["name"]}</h3><p>{b}</p></a>' for (s, t, b), mi in zip(core, minis))
    djp = ["ヒト医薬品", "動物用医薬品", "医療機器", "化粧品安全性", "製品安全・苦情", "メディカルアフェアーズ", "医療情報問い合わせ", "投薬過誤"]
    doms = "".join(f'<a class="dom" href="{dom_url(P,d["slug"])}" hreflang="en"><span class="ico">{icon(d["icon"])}</span>{j}</a>' for d, j in zip(DOMAINS, djp))
    body = f'''
<section class="hero"><div class="wrap">
<div><span class="eyebrow">統合型ドラッグセーフティ・プラットフォーム</span>
<h1>医薬品を発見するのは、あなた。<span class="o">安全性を支えるのは、私たち。</span></h1>
<p class="lead">症例管理、安全性報告、シグナル検出を、ひとつの統制されたデータ基盤で。AIを活用したファーマコビジランス・プラットフォームです。</p>
<div class="cta-row"><a class="btn" href="{P}platform/" hreflang="en">プラットフォームを見る</a><button class="btn ghost" type="button" data-open-film="brand">{icon("play")}フィルムを見る</button></div>
<div class="tasks"><span>目的から探す：</span><a class="chip" href="{P}platform/" hreflang="en">{icon("search")}製品を探す</a><a class="chip" href="{P}interact/?format=webinar" hreflang="en">{icon("play")}録画を再生</a><a class="chip" href="{P}ja/request-a-demo/">{icon("demo")}デモを依頼</a></div>
</div><div class="hero-art">{hero_svg()}</div></div></section>
<section style="padding-top:8px" aria-labeledby="eqH"><div class="wrap"><h2 id="eqH" class="sr-only">プラットフォームの方程式</h2><div class="equation">
<a class="eq-item" href="{P}platform/#core" hreflang="en"><span class="eq-num">3</span><span class="eq-label">コア製品</span><span class="eq-hint">症例・報告・シグナル</span></a><span class="eq-op" aria-hidden="true">×</span>
<a class="eq-item" href="{P}platform/" hreflang="en"><span class="eq-num">14</span><span class="eq-label">連携モジュール</span><span class="eq-hint">全モジュール一覧</span></a><span class="eq-op" aria-hidden="true">×</span>
<a class="eq-item" href="{P}solutions/" hreflang="en"><span class="eq-num">8</span><span class="eq-label">ドメイン</span><span class="eq-hint">ヒト医薬品から医療機器まで</span></a><span class="eq-op" aria-hidden="true">×</span>
<a class="eq-item" href="{P}pvone-ai/" hreflang="en"><span class="eq-num">1</span><span class="eq-label">インテリジェンス層</span><span class="eq-hint">全製品をつなぐ PVOne.AI</span></a></div></div></section>
<section class="sec-soft" aria-labeledby="coreH"><div class="wrap"><div class="sec-head"><div><span class="eyebrow">タスクから始める</span><h2 id="coreH">3つのコア製品</h2></div><p>必要な業務を選ぶだけ。各製品へ直接移動できます。</p></div><div class="grid g3">{corec}</div></div></section>
<section aria-labeledby="domH"><div class="wrap"><div class="sec-head"><div><span class="eyebrow">ソリューション</span><h2 id="domH">8つの安全性ドメイン</h2></div><p>各ドメインに推奨の出発点となる製品があります。</p></div><div class="dom-grid">{doms}</div></div></section>
<section class="sec-tint" aria-labeledby="aiH"><div class="wrap two"><div><span class="eyebrow">PVOne.AI</span><h2 id="aiH">AIが提案し、レビュアーが判断する。</h2><p class="lead">統制されたAIが下書きを作成し、資格を持つ担当者がすべての判断を行い、記録します。</p><a class="more" href="{P}pvone-ai/#governance" hreflang="en">PVOne.AIで例を見る</a></div>
<div class="ai-ex"><div class="sugg"><span class="tag ai">{icon("spark")} AIの提案</span><p style="margin:0;color:var(--ink)"><strong>重篤性：</strong>入院</p><div class="conf" aria-hidden="true"><span style="width:92%"></span></div><small style="color:#1E3A8A;font-weight:700">信頼度 0.92（サンプル）</small></div><div class="decis"><span class="tag hu">{icon("check")} レビュアーの判断</span><p style="margin:0;color:var(--ink)"><strong>重篤性：</strong>生命を脅かす</p><small style="color:var(--ok);font-weight:700">レビュアーが修正・監査証跡に記録</small></div></div></div></section>
<section aria-labeledby="valH"><div class="wrap"><div class="sec-head"><div><span class="eyebrow">ビジネス価値</span><h2 id="valH">公開されている成果</h2></div><p>数値は RxLogix が rxlogix.com で公表しているものです。</p></div><div class="grid g4">
<div class="metric"><div class="n">60–80%</div><div class="u">手作業の削減</div><a href="https://rxlogix.com/" rel="noopener">出典：rxlogix.com</a></div>
<div class="metric"><div class="n">80%</div><div class="u">報告の高速化</div><a href="https://rxlogix.com/" rel="noopener">出典：rxlogix.com</a></div>
<div class="metric"><div class="n">30–50%</div><div class="u">運用コスト削減</div><a href="https://rxlogix.com/" rel="noopener">出典：rxlogix.com</a></div>
<div class="metric"><div class="n">4–6か月</div><div class="u">標準的な導入期間</div><a href="https://rxlogix.com/company/" rel="noopener">出典：rxlogix.com/company</a></div></div></div></section>
<section><div class="wrap"><div class="cta-band"><div><h2>ひとつのプラットフォームで、ドラッグセーフティを。</h2><p>貴社の製品と業務に合わせたデモをご案内します。</p></div><div class="cta-row"><a class="btn" href="{P}ja/request-a-demo/">デモを依頼</a></div></div></div></section>'''
    page("ja/index.html", "RxLogix — 医薬品の安全性を支えるプラットフォーム（コンセプト）", "症例管理、安全性報告、シグナル検出、PVOne.AI。コンセプトサイト。", body, lang="ja", alt="../")
    # ja demo
    P2 = "../../"
    body2 = f'''<nav class="crumbs wrap" aria-label="パンくず"><ol><li><a href="{P2}ja/">ホーム</a></li><li><span aria-current="page">デモを依頼</span></li></ol></nav>
<section class="phero" style="padding-bottom:24px"><div class="wrap"><div class="inner"><span class="eyebrow">デモを依頼</span><h1>貴社のワークフローで RxLogix を体験</h1><p class="lead">5つの項目を入力するだけ。日本からのご依頼は日本チームが対応します。</p></div></div></section>
<section style="padding-top:0"><div class="wrap form-wrap"><div>{demo_form(P2, "ja")}</div><aside><div class="safety-note"><strong>副作用の報告ですか？</strong> このフォームは使用せず、<a href="{P2}safety-reporting/" hreflang="en">安全性報告</a>のページをご覧ください。</div></aside></div></section>'''
    page("ja/request-a-demo/index.html", "デモを依頼 | RxLogix（コンセプト）", "RxLogix のデモを依頼。", body2, lang="ja", alt="../../request-a-demo/")

def main():
    if os.path.exists(OUT): shutil.rmtree(OUT)
    os.makedirs(OUT)
    shutil.copytree("assets", os.path.join(OUT, "assets"))
    build_home(); build_platform()
    for m in MODULES: build_module(m)
    build_solutions()
    for d in DOMAINS: build_domain(d)
    build_pvone(); build_interact(); build_company(); build_demo(); build_utils(); build_404(); build_ja()
    # search index (relative to /search/)
    idx = [dict(t=p["t"], u="../" + p["u"], c=p["c"], d=p["d"], k=p["k"]) for p in PAGES]
    sp = os.path.join(OUT, "search/index.html")
    s = open(sp).read().replace("__INDEX__", json.dumps(idx).replace("</", "<\\/"))
    open(sp, "w").write(s)
    # sitemap + robots + nojekyll
    urls = sorted(set(p["u"].split("?")[0] for p in PAGES)) + ["ja/", "ja/request-a-demo/", "search/"]
    open(os.path.join(OUT, "sitemap.xml"), "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{LIVE}{u}</loc></url>" for u in urls) + "</urlset>")
    open(os.path.join(OUT, ".nojekyll"), "w").write("")
    open(os.path.join(OUT, "README.md"), "w").write("# RxLogix concept site\n\nHand-coded static HTML/CSS/JS concept built by Ali Digital Services for a Freelancer contest. Not affiliated with or endorsed by RxLogix. Product names and published figures from rxlogix.com and the contest brief; examples use synthetic data. No AI-generated images: all visuals are CSS/SVG drawn in code.\n\nLive: " + LIVE + "\n")
    n = sum(len(f) for _, _, f in os.walk(OUT))
    print("built", n, "files")

if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    main()
