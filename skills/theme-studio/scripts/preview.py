"""Specimen page: one or more themes rendered on the same real screens.

The page uses the theme's own base.css components, so what you see is
what an agent will build with.
"""
import html
from pathlib import Path

import build
import theme as theme_mod
from ts import slug

SKILL = Path(__file__).resolve().parent.parent

CHROME_CSS = """
:root { --c-bg: #f4f4f5; --c-fg: #18181b; --c-muted: #52525b; --c-line: #d4d4d8; --c-chip: #ffffff; --c-on: #18181b; --c-on-fg: #fafafa; }
@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) { --c-bg: #09090b; --c-fg: #f4f4f5; --c-muted: #a1a1aa; --c-line: #3f3f46; --c-chip: #18181b; --c-on: #f4f4f5; --c-on-fg: #09090b; }
}
:root[data-theme="dark"] { --c-bg: #09090b; --c-fg: #f4f4f5; --c-muted: #a1a1aa; --c-line: #3f3f46; --c-chip: #18181b; --c-on: #f4f4f5; --c-on-fg: #09090b; }
html, body { margin: 0; background: var(--c-bg); color: var(--c-fg); }
body { font: 14px/1.4 ui-sans-serif, system-ui, -apple-system, sans-serif; }
.chrome { position: sticky; top: 0; z-index: 10; display: flex; flex-wrap: wrap; gap: 8px; align-items: center;
  padding: 10px 16px; background: var(--c-bg); border-bottom: 1px solid var(--c-line); }
.chrome b { margin-right: 8px; }
.chrome .grp { display: flex; gap: 4px; flex-wrap: wrap; }
.chrome button { font: inherit; padding: 6px 12px; border-radius: 999px; border: 1px solid var(--c-line);
  background: var(--c-chip); color: var(--c-fg); cursor: pointer; }
.chrome button[aria-pressed="true"] { background: var(--c-on); color: var(--c-on-fg); border-color: var(--c-on); }
.chrome .sep { flex: 1; }
.frames { display: grid; gap: 1px; background: var(--c-line); }
body.compare .frames { grid-template-columns: repeat(auto-fit, minmax(min(100%, 640px), 1fr)); }
.ts-frame[hidden] { display: none; }

/* specimen layout, all from theme tokens */
.ts-frame { background: var(--bg); color: var(--text); font-family: var(--font-sans);
  font-size: var(--fs-base); line-height: var(--lh-base); min-width: 0; }
.sp { max-width: 1120px; margin: 0 auto; padding: var(--space-12) var(--space-8); display: grid; gap: var(--space-16); }
.sp > section { display: grid; gap: var(--space-5); min-width: 0; }
.sp-eyebrow { font-size: var(--fs-xs); letter-spacing: 0.08em; text-transform: uppercase; color: var(--text-subtle); font-weight: 500; }
.sp-lead { font-size: var(--fs-lg); line-height: var(--lh-lg); color: var(--text-muted); max-width: 60ch; }
.sp-row { display: flex; flex-wrap: wrap; gap: var(--space-3); align-items: center; }
.sp-grid { display: grid; gap: var(--space-4); grid-template-columns: repeat(auto-fill, minmax(min(100%, 200px), 1fr)); }
.sp-type { display: grid; gap: var(--space-3); }
.sp-type div { display: grid; grid-template-columns: 96px 1fr; gap: var(--space-4); align-items: baseline; min-width: 0; }
.sp-type small { font-family: var(--font-mono); font-size: var(--fs-xs); }
.sp-type p { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.sp-prose { max-width: 62ch; display: grid; gap: var(--space-4); color: var(--text); }
.swatches { display: grid; gap: var(--space-2); grid-template-columns: repeat(auto-fill, minmax(min(100%, 168px), 1fr)); }
.swatch { border: var(--border-width) solid var(--border-subtle); border-radius: var(--radius-md); overflow: hidden; background: var(--surface); }
.swatch i { display: block; height: 48px; border-bottom: var(--border-width) solid var(--border-subtle); }
.swatch div { padding: var(--space-2) var(--space-3); display: grid; gap: 2px; font-size: var(--fs-xs); }
.swatch b { font-weight: 500; color: var(--text); font-size: var(--fs-sm); }
.swatch code { color: var(--text-muted); }
.sp-form { display: grid; gap: var(--space-4); max-width: 480px; }
.sp-check { display: flex; gap: var(--space-2); align-items: center; font-size: var(--fs-sm); }
.sp-check input { accent-color: var(--accent); width: 16px; height: 16px; margin: 0; }
.sp-scroll { overflow-x: auto; }
.stat { display: grid; gap: var(--space-1); }
.stat .v { font-family: var(--font-display); font-size: var(--fs-2xl); line-height: var(--lh-2xl); font-weight: var(--fw-heading); letter-spacing: var(--tracking-heading); }
.stat .l { font-size: var(--fs-sm); color: var(--text-muted); }
.chart { width: 100%; height: 160px; display: block; }
.list { display: grid; }
.list > div { display: flex; justify-content: space-between; align-items: center; gap: var(--space-3);
  padding: var(--space-3) 0; border-bottom: var(--border-width) solid var(--border-subtle); font-size: var(--fs-sm); }
.list > div:last-child { border-bottom: 0; }
.phone { width: 375px; max-width: 100%; height: 720px; border-radius: 44px; border: 10px solid var(--text);
  background: var(--bg); overflow: hidden; display: flex; flex-direction: column; box-shadow: var(--elev-lg); }
.phone-status { display: flex; justify-content: space-between; padding: var(--space-3) var(--space-6) 0; font-size: var(--fs-xs); font-weight: 600; }
.phone-body { flex: 1; overflow: hidden; padding: var(--space-4); display: grid; align-content: start; gap: var(--space-4); }
.phone-group { background: var(--surface); border-radius: var(--radius-lg); border: var(--border-width) solid var(--border-subtle); }
.phone-group > div { display: flex; justify-content: space-between; align-items: center; padding: var(--space-3) var(--space-4);
  border-bottom: var(--border-width) solid var(--border-subtle); font-size: var(--fs-base); }
.phone-group > div:last-child { border-bottom: 0; }
.phone-group span { color: var(--text-muted); font-size: var(--fs-sm); }
.phone-tabs { display: flex; justify-content: space-around; padding: var(--space-2) 0 var(--space-6);
  border-top: var(--border-width) solid var(--border-subtle); background: var(--surface); font-size: var(--fs-xs); color: var(--text-subtle); }
.phone-tabs .on { color: var(--accent-text); font-weight: 600; }
@media (max-width: 640px) { .sp { padding: var(--space-8) var(--space-4); gap: var(--space-12); } .sp-type div { grid-template-columns: 64px 1fr; } }
"""

SCRIPT = """
(function () {
  var store = { get: function (k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
                set: function (k, v) { try { localStorage.setItem(k, v); } catch (e) {} } };
  var frames = Array.prototype.slice.call(document.querySelectorAll('.ts-frame'));
  function press(sel, on) { document.querySelectorAll(sel).forEach(function (b) { b.setAttribute('aria-pressed', on(b) ? 'true' : 'false'); }); }
  function setMode(m) {
    frames.forEach(function (f) { f.setAttribute('data-mode', m); });
    document.documentElement.setAttribute('data-theme', m);
    press('[data-action="mode"]', function (b) { return b.dataset.value === m; });
    store.set('ts-mode', m);
  }
  function show(id) {
    var compare = document.body.classList.contains('compare');
    frames.forEach(function (f) { f.hidden = !compare && f.dataset.ts !== id; });
    press('[data-action="show"]', function (b) { return compare || b.dataset.value === id; });
    store.set('ts-show', id);
  }
  document.addEventListener('click', function (e) {
    var b = e.target.closest('[data-action]');
    if (!b) return;
    if (b.dataset.action === 'mode') setMode(b.dataset.value);
    if (b.dataset.action === 'show') { document.body.classList.remove('compare'); press('[data-action="compare"]', function () { return false; }); show(b.dataset.value); }
    if (b.dataset.action === 'compare') {
      var on = document.body.classList.toggle('compare');
      press('[data-action="compare"]', function () { return on; });
      show(store.get('ts-show') || frames[0].dataset.ts);
    }
  });
  var dark = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches;
  var fixed = document.body.dataset.defaultMode;
  setMode(store.get('ts-mode') || (fixed && fixed !== 'system' ? fixed : (dark ? 'dark' : 'light')));
  var wanted = store.get('ts-show');
  show(frames.some(function (f) { return f.dataset.ts === wanted; }) ? wanted : frames[0].dataset.ts);
})();
"""

SAMPLE = "Good defaults are quiet. You notice them only when they are missing."


def _e(s):
    return html.escape(str(s))


def _swatches(tk):
    out = []
    for role, light in tk["color"]["light"].items():
        dark = tk["color"]["dark"][role]
        out.append(f'<div class="swatch"><i style="background:var(--{role})"></i><div><b>{role}</b>'
                   f'<code class="hex">{light}</code><code class="hex">{dark}</code>'
                   f'<span class="hint">{_e(build.ROLE_USE.get(role, ""))}</span></div></div>')
    return "\n".join(out)


def _type(tk):
    rows = []
    for k in reversed(list(tk["type"])):
        v = tk["type"][k]
        face = "var(--font-display)" if k in ("lg", "xl", "2xl", "3xl", "4xl") else "var(--font-sans)"
        weight = "var(--fw-heading)" if face.endswith("display)") else "400"
        rows.append(f'<div><small>{k} · {v["size"]}</small><p style="font-size:var(--fs-{k});line-height:var(--lh-{k});'
                    f'font-family:{face};font-weight:{weight}">{SAMPLE}</p></div>')
    return "\n".join(rows)


def specimen(tk, sid):
    names = tk["font"]["names"]
    mood = "".join(f'<span class="badge">{_e(m)}</span>' for m in tk["mood"])
    rows = [("Billing redesign", "badge-success", "Live", "Ana", "2 h ago", "12,480.00"),
            ("Onboarding v2", "badge-accent", "Review", "Marco", "Yesterday", "8,210.50"),
            ("Search index", "badge-warning", "Blocked", "Lea", "3 d ago", "1,904.00"),
            ("Legacy export", "badge-danger", "Failing", "Tom", "5 d ago", "320.75"),
            ("Help centre", "", "Draft", "Sara", "1 w ago", "0.00")]
    table = "\n".join(f'<tr><td>{p}</td><td><span class="badge {c}">{s}</span></td><td>{o}</td>'
                      f'<td>{u}</td><td class="num">{a}</td></tr>' for p, c, s, o, u, a in rows)
    bars = "".join(f'<rect x="{i * 26 + 4}" y="{150 - h}" width="16" height="{h}" rx="3" '
                   f'style="fill:var({"--accent" if i == 9 else "--accent-subtle-hover"})"/>'
                   for i, h in enumerate([40, 62, 55, 80, 72, 96, 88, 110, 104, 132, 120, 126]))
    return f'''
<section class="ts-frame" data-ts="{sid}" data-mode="light">
<div class="sp">
  <header style="display:grid;gap:var(--space-4)">
    <p class="sp-eyebrow">Theme</p>
    <h1 style="font-size:var(--fs-4xl);line-height:var(--lh-4xl)">{_e(tk["name"])}</h1>
    <p class="sp-lead">{_e(tk["description"])}</p>
    <div class="sp-row">{mood}</div>
    <p class="hint">{_e(names["display"])} / {_e(names["sans"])} / {_e(names["mono"])}</p>
  </header>

  <section data-section="type">
    <h2>Type</h2>
    <div class="sp-type">{_type(tk)}</div>
    <div class="sp-prose">
      <h3>A heading that wraps on two lines, balanced</h3>
      <p>Body text sits at a comfortable measure. It carries a <a href="#">link</a>, some
      <code>inline_code()</code>, and <strong>a strong phrase</strong>. Secondary detail
      goes in <span style="color:var(--text-muted)">muted text</span>; the least important
      in <span style="color:var(--text-subtle)">subtle text</span>.</p>
      <p>Numbers align in tables: 1,204.50 and 98.10.</p>
    </div>
  </section>

  <section data-section="colour">
    <h2>Colour</h2>
    <p class="hint">Light value, then dark. Every text pair is checked for contrast.</p>
    <div class="swatches">{_swatches(tk)}</div>
  </section>

  <section data-section="buttons">
    <h2>Buttons and status</h2>
    <div class="sp-row">
      <button class="btn btn-primary">Save changes</button>
      <button class="btn btn-secondary">Cancel</button>
      <button class="btn btn-ghost">More</button>
      <button class="btn btn-danger">Delete</button>
      <button class="btn btn-primary" disabled>Disabled</button>
    </div>
    <div class="sp-row">
      <span class="badge">Draft</span><span class="badge badge-accent">New</span>
      <span class="badge badge-success">Paid</span><span class="badge badge-warning">Due soon</span>
      <span class="badge badge-danger">Overdue</span>
    </div>
    <div class="sp-grid">
      <div class="alert">Your changes sync in the background.</div>
      <div class="alert alert-success">Payment received.</div>
      <div class="alert alert-warning">Card expires this month.</div>
      <div class="alert alert-danger">Export failed. Try again.</div>
    </div>
  </section>

  <section data-section="form">
    <h2>Form</h2>
    <form class="card sp-form" onsubmit="return false">
      <div class="field"><label class="label">Full name</label><input class="input" value="Ada Lovelace"></div>
      <div class="field"><label class="label">Email</label><input class="input" value="ada@" aria-invalid="true">
        <span class="hint" style="color:var(--danger-text)">Enter a full address, like name@example.com.</span></div>
      <div class="field"><label class="label">Plan</label><select class="input"><option>Team, 5 seats</option><option>Solo</option></select></div>
      <div class="field"><label class="label">Notes</label><textarea class="input" rows="3" placeholder="Anything we should know?"></textarea>
        <span class="hint">Optional. Up to 500 characters.</span></div>
      <label class="sp-check"><input type="checkbox" checked> Email me a receipt</label>
      <div class="sp-row" style="justify-content:flex-end"><button class="btn btn-ghost" type="button">Back</button>
        <button class="btn btn-primary">Continue</button></div>
    </form>
  </section>

  <section data-section="table">
    <h2>Table</h2>
    <div class="card sp-scroll" style="padding:0">
      <table class="table"><thead><tr><th>Project</th><th>Status</th><th>Owner</th><th>Updated</th>
      <th class="num">Amount</th></tr></thead><tbody>{table}</tbody></table>
    </div>
  </section>

  <section data-section="cards">
    <h2>Cards</h2>
    <div class="sp-grid">
      <article class="card" style="display:grid;gap:var(--space-3)">
        <span class="badge badge-accent" style="justify-self:start">Guide</span>
        <h4>Ship smaller changes</h4>
        <p style="color:var(--text-muted);font-size:var(--fs-sm)">Small pull requests get reviewed faster and break less.</p>
        <p class="hint">6 min read</p>
      </article>
      <div class="card card-raised list">
        <div><span>Notifications</span><span class="badge badge-success">On</span></div>
        <div><span>Weekly digest</span><span class="badge">Off</span></div>
        <div><span>Two-step login</span><a href="#">Set up</a></div>
      </div>
      <div class="card" style="display:grid;gap:var(--space-3);justify-items:center;text-align:center;border-style:dashed">
        <h4>No reports yet</h4>
        <p style="color:var(--text-muted);font-size:var(--fs-sm)">Reports appear here after your first sync.</p>
        <button class="btn btn-secondary">Run a sync</button>
      </div>
    </div>
  </section>

  <section data-section="dashboard">
    <h2>Dashboard</h2>
    <div class="sp-grid">
      <div class="card stat"><span class="l">Revenue</span><span class="v">€48,210</span><span class="badge badge-success" style="justify-self:start">+12.4%</span></div>
      <div class="card stat"><span class="l">Active users</span><span class="v">3,904</span><span class="badge badge-success" style="justify-self:start">+3.1%</span></div>
      <div class="card stat"><span class="l">Churn</span><span class="v">2.8%</span><span class="badge badge-danger" style="justify-self:start">+0.4 pt</span></div>
      <div class="card stat"><span class="l">Open tickets</span><span class="v">17</span><span class="badge" style="justify-self:start">−5</span></div>
    </div>
    <div class="card" style="display:grid;gap:var(--space-4)">
      <div class="sp-row" style="justify-content:space-between"><h4>Signups, last 12 weeks</h4><span class="hint">Week 41 highlighted</span></div>
      <svg class="chart" viewBox="0 0 316 150" preserveAspectRatio="none" role="img" aria-label="Bar chart of weekly signups">{bars}</svg>
    </div>
  </section>

  <section data-section="phone">
    <h2>Phone</h2>
    <div class="phone">
      <div class="phone-status"><span>9:41</span><span>100%</span></div>
      <div class="phone-body">
        <h1>Today</h1>
        <input class="input" placeholder="Search">
        <div class="card stat"><span class="l">Steps</span><span class="v">8,412</span><span class="hint">84% of your goal</span></div>
        <div class="phone-group">
          <div>Sleep<span>7 h 12 min</span></div>
          <div>Heart rate<span>58 bpm</span></div>
          <div>Workouts<span>2 this week</span></div>
        </div>
        <button class="btn btn-primary" style="width:100%">Log activity</button>
      </div>
      <nav class="phone-tabs"><span class="on">Today</span><span>Trends</span><span>Log</span><span>Profile</span></nav>
    </div>
  </section>
</div>
</section>'''


def write(project, others, out=None):
    project = Path(project)
    sources = []
    own = project / "design" / "theme.json"
    if own.exists():
        sources.append(own)
    sources += [p for p in others if p not in sources]
    if not sources:
        raise theme_mod.ThemeError("Nothing to preview. Run `ts.py new` first, or pass --vs with a preset name.")
    base = (SKILL / "templates" / "base.css").read_text()
    css, frames, chips, fonts = [], [], [], []
    title, mode = "Theme preview", "system"
    for path in sources:
        tk = build.tokens(theme_mod.load(path))
        sid = slug(tk["name"]) if path != own else slug(tk["name"]) or "project"
        if any(f'data-ts="{sid}"' in f for f in frames):
            sid += "-2"
        if path == own:
            title, mode = f"{tk['name']} theme", tk["mode"]
        css.append(build.scoped_css(tk, sid))
        frames.append(specimen(tk, sid))
        label = tk["name"] + (" (project)" if path == own else "")
        chips.append(f'<button data-action="show" data-value="{sid}">{_e(label)}</button>')
        if tk["font"]["url"]:
            fonts.append(f'<link rel="stylesheet" href="{_e(tk["font"]["url"])}">')
    compare = '<button data-action="compare">Compare</button>' if len(sources) > 1 else ""
    page = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{_e(title)}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
{"".join(dict.fromkeys(fonts))}
<style>{CHROME_CSS}</style>
<style>{"".join(css)}</style>
<style>{base.replace("body {", ".ts-frame {", 1)}</style>
</head>
<body data-default-mode="{mode}">
<header class="chrome">
  <b>Theme preview</b>
  <div class="grp">{"".join(chips)}{compare}</div>
  <span class="sep"></span>
  <div class="grp"><button data-action="mode" data-value="light">Light</button><button data-action="mode" data-value="dark">Dark</button></div>
</header>
<main class="frames">{"".join(frames)}</main>
<script>{SCRIPT}</script>
</body>
</html>
'''
    if out is None:
        out = (project / "design" / "preview.html") if (project / "design").is_dir() else project / "theme-preview.html"
    out = Path(out)
    out.write_text(page)
    return out
