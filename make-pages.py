"""Build the state pages, the index and the printable log sheet from data/states.json.

Run: python make-pages.py   (writes states/*.html, log-sheet.html, sitemap.xml)
Every figure comes from data/states.json, which records the official source for each state.
"""
import json, html, re, datetime, pathlib

ROOT = pathlib.Path(__file__).parent
BASE = "https://mediavanity-dev.github.io/supervised-driving-log-support/"
APP_ID = "6838824316"
data = json.loads((ROOT / "data" / "states.json").read_text(encoding="utf-8"))
checked = datetime.date.fromisoformat(data["checked"])
CHECKED = f"{checked.day} {checked:%B %Y}"
e = html.escape


def slug(name):
    return re.sub(r"[^a-z]+", "-", name.lower()).strip("-")


def head(title, desc, path, css="../style.css"):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="apple-itunes-app" content="app-id={APP_ID}">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{BASE}{path}">
<link rel="stylesheet" href="{css}">
</head>
<body>
<main>
"""


FOOT_DISCLAIMER = ("This page is a summary for convenience, not legal advice. It is not affiliated with, endorsed by "
                   "or approved by any state or licensing agency. Rules change: check your state's current "
                   "requirements with your licensing agency before you rely on them.")

APP_BOX = f"""<div class="app-box">
<p><b>Keeping track of the hours.</b> Supervised Driving Log for iPhone records each drive's day and night minutes
and keeps the totals, so the numbers are ready when you fill in your state's form. The supervising adult runs it
before and after each drive; the driver never touches the phone. It is a personal notebook, not an official log.</p>
<p class="store-badge"><a href="https://apps.apple.com/app/id{APP_ID}"><img src="https://toolbox.marketingtools.apple.com/api/v2/badges/download-on-the-app-store/black/en-us" alt="Download on the App Store" height="46" style="height:46px;width:auto"></a></p>
<p>Prefer paper? <a href="../log-sheet.html">Print a free blank log sheet</a>.</p>
</div>
"""


def night_line(s):
    if s.get("nightText"):
        return s["nightText"][0].upper() + s["nightText"][1:] + "."
    if s.get("night"):
        return f"At least {s['night']} of the hours at night."
    return "The source below lists no separate number of night hours."


def answer(s):
    a = f"{s['hours']} hours of supervised practice driving"
    if s.get("night") and not s.get("nightText"):
        a += f", at least {s['night']} of them at night"
    elif s.get("nightText"):
        a += f" ({s['nightText']})"
    return a + "."


def nice(iso):
    d = datetime.date.fromisoformat(iso)
    return f"{d.day} {d:%B %Y}"


def state_page(s):
    name = s["name"]
    CHECKED = nice(s.get("checked", data["checked"]))
    title = f"How many supervised driving hours does {name} require?"
    desc = f"{name}: {answer(s)} Checked against the official source on {CHECKED}."
    rows = [("Practice hours", f"{s['hours']} hours"), ("Night", night_line(s))]
    if s.get("hold"):
        rows.append(("Time on the permit", s["hold"]))
    if s.get("alt"):
        rows.append(("Other routes", s["alt"]))
    if s.get("certify"):
        rows.append(("Who signs off", s["certify"]))
    dl = "\n".join(f"<dt>{e(k)}</dt><dd>{e(v)}</dd>" for k, v in rows)
    change = f'<p class="note"><b>Coming change.</b> {e(s["change"])}</p>\n' if s.get("change") else ""
    srcs = "\n".join(f'<li><a href="{e(x["url"])}">{e(x["label"])}</a></li>' for x in s["sources"])
    return head(title, desc, f"states/{slug(name)}.html") + f"""<p class="eyebrow"><a href="index.html">Supervised driving hours by state</a></p>
<h1>{e(title)}</h1>
<p class="answer">{e(name)} asks for <b>{e(answer(s))}</b></p>
<dl class="facts">
{dl}
</dl>
{change}<h2>Where this comes from</h2>
<ul class="sources">
{srcs}
</ul>
<p class="date">Checked against these official sources on {CHECKED}. We re-check them every month.</p>
<p>Requirements can depend on age, driver education and the date the permit was issued. Read the source above or ask
your licensing agency if anything is unclear, and only certify hours that were actually driven.</p>
{APP_BOX}<p class="foot">{e(FOOT_DISCLAIMER)}<br><a href="../index.html">Support</a> · <a href="../privacy.html">Privacy</a></p>
</main>
</body>
</html>
"""


def index_page():
    title = "Supervised driving hours by state"
    desc = ("How many supervised practice hours each US state asks a teen driver to log before the next license "
            "stage, with night hours, each checked against the state's own source.")
    trs = []
    for s in data["states"]:
        if s["status"] == "ok":
            night = str(s["night"]) if s.get("night") else "–"
            trs.append(f'<tr><td><a href="{slug(s["name"])}.html">{e(s["name"])}</a></td>'
                       f'<td>{s["hours"]}</td><td>{night}</td></tr>')
        else:
            src = s["sources"][0]
            trs.append(f'<tr><td>{e(s["name"])}</td><td colspan="2">Not confirmed yet: '
                       f'<a href="{e(src["url"])}">see the state\'s page</a></td></tr>')
    return head(title, desc, "states/") + f"""<p class="eyebrow">Supervised Driving Log · teen permit hours</p>
<h1>{title}</h1>
<p>The number of supervised practice hours a teen driver must log before the next license stage, and how many of
them must be at night. Each state's page says where the figure comes from, how long the permit must be held and
who signs the hours off. A dash means the state's source lists no separate night number.</p>
<table class="states">
<thead><tr><th>State</th><th>Hours</th><th>Night</th></tr></thead>
<tbody>
{chr(10).join(trs)}
</tbody>
</table>
<p class="date">Each state's page shows the date its figures were last checked against the state's own page, law or form. We re-check them every month and
only list a figure we could read at the official source.</p>
{APP_BOX}<p class="foot">{e(FOOT_DISCLAIMER)}<br><a href="../index.html">Support</a> · <a href="../privacy.html">Privacy</a></p>
</main>
</body>
</html>
"""


def log_sheet():
    rows = "\n".join("<tr>" + "<td></td>" * 7 + "</tr>" for _ in range(22))
    return head("Free printable supervised driving log sheet",
                "A blank supervised driving log to print: date, start and end times, total and night minutes, "
                "conditions and supervisor initials.", "log-sheet.html", css="style.css") + f"""<div class="noprint">
<p class="eyebrow"><a href="states/index.html">Supervised driving hours by state</a></p>
<h1>Printable supervised driving log</h1>
<p>A blank sheet for writing down each practice drive. Print as many as you need. Some states require their own
form for the final sign-off; this sheet is for your own record and to help you fill that form in.</p>
<p><button onclick="window.print()">Print this sheet</button></p>
</div>
<section class="sheet">
<h2>Supervised driving log</h2>
<p class="fields">Driver: ______________________ &nbsp; Permit number: ______________ &nbsp; Sheet ___ of ___</p>
<table class="log">
<thead><tr><th>Date</th><th>Start</th><th>End</th><th>Total minutes</th><th>Night minutes</th><th>Conditions / notes</th><th>Supervisor initials</th></tr></thead>
<tbody>
{rows}
</tbody>
<tfoot><tr><td colspan="3">Totals this sheet</td><td></td><td></td><td colspan="2"></td></tr></tfoot>
</table>
<p class="small">Only record driving that actually happened. This is not an official form and is not affiliated with
any state or licensing agency; check your state's current requirements with your licensing agency.
From mediavanity-dev.github.io/supervised-driving-log-support</p>
</section>
<div class="noprint">{APP_BOX.replace('../log-sheet.html', 'log-sheet.html')}<p class="foot"><a href="index.html">Support</a> · <a href="privacy.html">Privacy</a></p></div>
</main>
</body>
</html>
"""


(ROOT / "states").mkdir(exist_ok=True)
for s in data["states"]:
    if s["status"] == "ok":
        (ROOT / "states" / f"{slug(s['name'])}.html").write_text(state_page(s), encoding="utf-8")
(ROOT / "states" / "index.html").write_text(index_page(), encoding="utf-8")
(ROOT / "log-sheet.html").write_text(log_sheet(), encoding="utf-8")

today = data["checked"]
urls = [(u, today) for u in ["", "privacy.html", "log-sheet.html", "states/"]] + [
    (f"states/{slug(s['name'])}.html", s.get("checked", today)) for s in data["states"] if s["status"] == "ok"]
sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
sm += [f"  <url><loc>{BASE}{u}</loc><lastmod>{d}</lastmod></url>" for u, d in urls]
sm.append("</urlset>")
(ROOT / "sitemap.xml").write_text("\n".join(sm) + "\n", encoding="utf-8")
print("pages:", sum(s["status"] == "ok" for s in data["states"]), "+ index, log sheet; sitemap urls:", len(urls))
