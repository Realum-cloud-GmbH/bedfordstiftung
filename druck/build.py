#!/usr/bin/env python3
"""
Stiftungsprofil (2 Seiten A4) aus den Inhalten der Website erzeugen.

Liest alle Texte aus stiftung/index.html (keine eigenen Inhalte), baut daraus
druck/stiftungsprofil.html und lässt Chrome daraus das PDF drucken:
    downloads/Bedford-Stiftung-auf-einen-Blick.pdf

Dieselbe Druckvorlage dient (mit ?vorschau) als Bildschirm-Vorschau auf /druckversion/.

Aufruf (im Ordner bedfordstiftung-website):
    python3 druck/build.py
"""
import html
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "stiftung" / "index.html"
OUT_HTML = ROOT / "druck" / "stiftungsprofil.html"
OUT_PDF = ROOT / "downloads" / "Bedford-Stiftung-auf-einen-Blick.pdf"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

src = SRC.read_text(encoding="utf-8")


def one(pattern, text=src):
    m = re.search(pattern, text, re.S)
    if not m:
        sys.exit(f"Nicht gefunden in stiftung/index.html: {pattern}")
    return m.group(1).strip()


def clean(fragment):
    """Tags entfernen, Leerraum glätten — Entities bleiben erhalten."""
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", fragment)).strip()


# ---------- Inhalte aus der Website ----------
statement = clean(one(r'<p class="hero-statement">(.*?)</p>'))
statement_note = clean(one(r'<p class="hero-note[^"]*">(.*?)</p>'))

tiles = []
for li in re.findall(r'<li class="tile">(.*?)</li>', src, re.S):
    icon = one(r'src="/assets/icons/([^"]+)"', li)
    tiles.append((icon, clean(one(r"<h3>(.*?)</h3>", li)), clean(one(r"<p>(.*?)</p>", li))))

quote = clean(one(r'<blockquote class="quote">\s*<p>(.*?)</p>'))
stand = clean(one(r'<p class="eyebrow">(Stand:.*?)</p>'))


def cards(section_id):
    block = one(r'aria-labelledby="%s">(.*?)</section>' % section_id)
    out = []
    for li in re.findall(r'<li class="card">(.*?)</li>', block, re.S):
        badge = re.search(r'<span class="badge">(.*?)</span>', li)
        out.append((
            clean(one(r'<span class="card-number"[^>]*>(.*?)</span>', li)),
            one(r'src="/assets/icons/([^"]+)"', li),
            clean(one(r"<h3>(.*?)</h3>", li)),
            clean(one(r"<p>(.*?)</p>", li)),
            clean(badge.group(1)) if badge else "",
        ))
    return out


principles = cards("prinzipien-titel")
exclusions = cards("ausschluss-titel")
exclusions_lead = clean(one(r'aria-labelledby="ausschluss-titel">.*?<p class="muted">(.*?)</p>'))

stat_title = clean(one(r'<h3 class="stat-title">(.*?)</h3>'))
stat_text = clean(one(r'<p class="stat-text">(.*?)</p>'))
stat_note = clean(one(r'<p class="stat-note">(.*?)</p>'))

about_title = clean(one(r'<h2 id="ueber-uns-titel"[^>]*>(.*?)</h2>'))
about = [clean(p) for p in re.findall(r"<p>(.*?)</p>", one(r'<div class="prose">(.*?)</div>'), re.S)]
facts = re.findall(r"<div><dt>(.*?)</dt><dd>(.*?)</dd></div>", src)
projects_title = clean(one(r'<h2 id="projekte-titel"[^>]*>(.*?)</h2>'))
projects = re.findall(
    r'<span class="project-number"[^>]*>(\d+)</span>.*?<span class="project-name">(.*?)</span>', src, re.S)

impressum = (ROOT / "impressum" / "index.html").read_text(encoding="utf-8")
email = clean(one(r"E-Mail: (.*?)</p>", impressum))

# ---------- HTML ----------
tiles_html = "\n".join(
    f'''      <div class="area">
        <div class="area-head"><span class="dot"><img src="../assets/icons/{icon}" alt=""></span><h3>{title}</h3></div>
        <p>{text}</p>
      </div>''' for icon, title, text in tiles)


def card_list(items):
    rows = []
    for num, icon, title, text, badge in items:
        badge_html = f' <span class="badge">{badge}</span>' if badge else ""
        rows.append(f'''        <li>
          <span class="num">{num}</span>
          <div><h3>{title}{badge_html}</h3><p>{text}</p></div>
        </li>''')
    return "\n".join(rows)


about_html = "\n".join(f"        <p>{p}</p>" for p in about)
facts_html = "\n".join(f"        <div><dt>{dt}</dt><dd>{dd}</dd></div>" for dt, dd in facts)
projects_html = "\n".join(f'        <li><span class="pnum">{n}</span>{name}</li>' for n, name in projects)

page = f'''<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<title>Die Bedford Stiftung auf einen Blick</title>
<style>
  /* Druckfassung nach Markenhandbuch: hell, Icon-Kreise rund und flach in #FF9900, kein Lava-Verlauf */
  @font-face {{ font-family: "Libre Franklin"; font-weight: 600 700; src: url("../assets/fonts/libre-franklin.woff2") format("woff2"); }}
  @font-face {{ font-family: "Source Sans 3"; font-weight: 400 600; src: url("../assets/fonts/source-sans-3.woff2") format("woff2"); }}
  @font-face {{ font-family: "Source Serif 4"; font-style: italic; src: url("../assets/fonts/source-serif-4-italic.woff2") format("woff2"); }}

  @page {{
    size: A4;
    margin: 14mm 16mm 16mm;
    @bottom-left {{ content: "Bedford Stiftung · Heger Tor Wall 26 · 49078 Osnabrück · {email}"; font: 7.5pt "Source Sans 3", sans-serif; color: #737373; }}
    @bottom-right {{ content: "Seite " counter(page) " von " counter(pages); font: 7.5pt "Source Sans 3", sans-serif; color: #737373; }}
  }}

  :root {{ --ink: #404040; --muted: #737373; --card: #E6E6E6; --line: #D9D9D9; --accent: #FF9900; }}
  * {{ box-sizing: border-box; }}
  html {{ -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
  body {{ margin: 0; color: var(--ink); font: 9.5pt/1.4 "Source Sans 3", Arial, sans-serif; }}
  h1, h2, h3 {{ font-family: "Libre Franklin", Arial, sans-serif; margin: 0; color: var(--ink); }}
  h2 {{ font-size: 12.5pt; line-height: 1.25; margin: 0 0 2.5mm; }}
  h3 {{ font-size: 9.5pt; line-height: 1.3; font-weight: 600; }}
  p {{ margin: 0; }}
  .page {{ break-after: page; }}
  .page:last-child {{ break-after: auto; }}
  section {{ margin-top: 4.5mm; }}

  /* Kopf: Logo groß und mittig */
  .masthead {{ text-align: center; padding-top: 2mm; }}
  .masthead img {{ width: 62mm; height: auto; }}
  .doc-title {{ margin-top: 3mm; font: 600 8pt/1 "Source Sans 3", sans-serif; letter-spacing: .14em; text-transform: uppercase; color: var(--muted); }}

  .purpose {{ margin-top: 5mm; background: #404040; color: #fff; border-radius: 6mm; padding: 5mm 8mm; }}
  .purpose h1 {{ color: var(--accent); font-size: 17pt; line-height: 1.2; }}
  .purpose .statement {{ margin-top: 2.5mm; font-size: 11.5pt; line-height: 1.45; }}
  .purpose .note {{ margin-top: 2.5mm; font-size: 7.5pt; color: #B5B5B5; }}

  .areas {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 3mm; }}
  .area {{ background: var(--card); border-radius: 3mm; padding: 3.5mm; }}
  .area-head {{ display: flex; align-items: center; gap: 2mm; }}
  .area p {{ margin-top: 1mm; font-size: 8.5pt; line-height: 1.35; }}
  .dot {{ flex: none; display: grid; place-items: center; width: 9mm; height: 9mm; border-radius: 50%; background: var(--accent); }}
  .dot img {{ width: 5.6mm; height: 5.6mm; }}

  .about {{ display: grid; grid-template-columns: 1fr 44mm; gap: 6mm; align-items: start; }}
  .about p + p {{ margin-top: 1.6mm; }}
  .facts {{ margin: 0; display: grid; gap: 2mm; }}
  .facts div {{ background: #404040; color: #fff; border-radius: 3mm; padding: 2mm 3mm; }}
  .facts dt {{ font-size: 7.5pt; color: #B5B5B5; }}
  .facts dd {{ margin: 0; font-weight: 600; font-size: 9pt; }}

  .projects {{ margin: 0; padding: 0; list-style: none; columns: 4; column-gap: 4mm; font-size: 8pt; line-height: 1.25; }}
  .projects li {{ break-inside: avoid; display: flex; padding: 0.9mm 0; border-bottom: 0.2mm solid var(--line); }}
  .pnum {{ flex: none; width: 5.5mm; font-family: "Libre Franklin", sans-serif; font-weight: 700; color: var(--accent); }}

  /* Seite 2 */
  .quote {{ margin: 0 0 4mm; padding-left: 4mm; border-left: 0.6mm solid var(--line); font: italic 10.5pt/1.45 "Source Serif 4", Georgia, serif; }}
  .rules {{ margin: 0; padding: 0; list-style: none; display: grid; grid-template-columns: 1fr 1fr; gap: 2.6mm 6mm; }}
  .rules li {{ display: grid; grid-template-columns: 8mm 1fr; gap: 1mm; padding-top: 2mm; border-top: 0.2mm solid var(--line); }}
  .rules .num {{ font: 700 12pt/1.1 "Libre Franklin", sans-serif; color: var(--accent); }}
  .rules p {{ margin-top: 0.6mm; font-size: 8.5pt; line-height: 1.35; }}
  .badge {{ display: inline-block; margin-left: 1.5mm; padding: 0.2mm 1.2mm; border: 0.2mm solid var(--muted); border-radius: 1mm; font: 600 6.5pt/1.4 "Source Sans 3", sans-serif; letter-spacing: .04em; text-transform: uppercase; vertical-align: 1px; }}
  .lead {{ margin: -1mm 0 3mm; color: var(--muted); font-size: 8.5pt; }}

  .band {{ margin-top: 5mm; background: #404040; color: #fff; border-radius: 4mm; padding: 4mm 6mm; }}
  .band h2 {{ color: var(--accent); margin-bottom: 1.2mm; font-size: 12pt; }}
  .band .note {{ margin-top: 1mm; color: #B5B5B5; font-size: 8.5pt; }}

  .contact {{ margin-top: 6mm; padding-top: 3mm; border-top: 0.2mm solid var(--line); display: flex; justify-content: space-between; gap: 6mm; font-size: 8.5pt; color: var(--muted); }}
  .contact strong {{ color: var(--ink); }}

  /* Bildschirm-Vorschau: jede Seite als A4-Bogen; --z skaliert auf schmalen Bildschirmen (nur Bildschirm, nie im Druck) */
  .sheet-footer {{ display: none; }}
  @media screen {{
    html {{ background: transparent; }}
    body {{ zoom: var(--z, 1); padding: 4mm 0; }}
    .page {{ position: relative; width: 210mm; min-height: 297mm; margin: 0 auto 8mm; padding: 14mm 16mm 16mm; background: #fff; box-shadow: 0 1mm 5mm rgba(0, 0, 0, .18); }}
    .page:last-child {{ margin-bottom: 4mm; }}
    .sheet-footer {{ display: flex; justify-content: space-between; position: absolute; left: 16mm; right: 16mm; bottom: 7mm; font-size: 7.5pt; color: var(--muted); }}
  }}
</style>
</head>
<body>

<div class="page">
  <header class="masthead">
    <img src="../assets/logo/bedford-stiftung-logo-neu.svg" alt="Bedford Stiftung">
    <p class="doc-title">Auf einen Blick</p>
  </header>

  <div class="purpose">
    <h1>Wofür wir da sind</h1>
    <p class="statement">{statement}</p>
    <p class="note">{statement_note}</p>
  </div>

  <section>
    <h2>Unsere vier Förderbereiche</h2>
    <div class="areas">
{tiles_html}
    </div>
  </section>

  <section>
    <h2>{about_title}</h2>
    <div class="about">
      <div>
{about_html}
      </div>
      <dl class="facts">
{facts_html}
      </dl>
    </div>
  </section>

  <section>
    <h2>{projects_title}</h2>
    <ol class="projects">
{projects_html}
    </ol>
  </section>
  <div class="sheet-footer"><span>Bedford Stiftung · Heger Tor Wall 26 · 49078 Osnabrück · {email}</span><span>Seite 1 von 2</span></div>
</div>

<div class="page">
  <section style="margin-top:0">
    <h2>Förderrichtlinien</h2>
    <blockquote class="quote">{quote}</blockquote>
    <ul class="rules">
{card_list(principles)}
    </ul>
  </section>

  <div class="band">
    <h2>{stat_title}</h2>
    <p>{stat_text}</p>
    <p class="note">{stat_note}</p>
  </div>

  <section>
    <h2>Ausschlusskriterien</h2>
    <p class="lead">{exclusions_lead}</p>
    <ul class="rules">
{card_list(exclusions)}
    </ul>
  </section>

  <div class="contact">
    <div><strong>Bedford Stiftung</strong><br>Heger Tor Wall 26 · 49078 Osnabrück<br>E-Mail: {email}</div>
    <div style="text-align:right">bedfordstiftung.de<br>Förderrichtlinien — {stand}</div>
  </div>
  <div class="sheet-footer"><span>Bedford Stiftung · Heger Tor Wall 26 · 49078 Osnabrück · {email}</span><span>Seite 2 von 2</span></div>
</div>

<script>
  // Nur in der Vorschau (?vorschau): Bögen auf die verfügbare Breite verkleinern
  if (location.search.includes("vorschau")) {{
    const fit = () => {{
      const sheet = 210 * 96 / 25.4 + 16;
      document.documentElement.style.setProperty("--z", Math.min(1, document.documentElement.clientWidth / sheet).toFixed(3));
    }};
    fit();
    addEventListener("resize", fit);
  }}
</script>
</body>
</html>
'''

OUT_HTML.write_text(page, encoding="utf-8")
OUT_PDF.parent.mkdir(exist_ok=True)
subprocess.run([
    CHROME, "--headless", "--disable-gpu", "--no-pdf-header-footer",
    f"--print-to-pdf={OUT_PDF}", OUT_HTML.as_uri(),
], check=True, capture_output=True)
print(f"{len(tiles)} Förderbereiche, {len(principles)} Prinzipien, {len(exclusions)} Ausschlusskriterien, {len(projects)} Projekte")
print(f"PDF: {OUT_PDF} ({OUT_PDF.stat().st_size // 1024} KB)")
