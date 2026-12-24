#!/usr/bin/env python3
"""Code-driven motion-design template for avatar voiceover videos.

Inputs : source/audio16k.json (whisper word timestamps), beats.json (what to show, keyed to spoken words)
Output : hf/index.html for the chosen aspect ratio ("land" 1920x1080 or "port" 1080x1920)

Next video = new avatar.mp4 + transcript + beats.json, then `python3 gen.py land|port` and render.
"""
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).parent
DUR = 76.09  # ffprobe length of the avatar file; nothing may run past it
ASPECT = sys.argv[1] if len(sys.argv) > 1 else "land"

# ---------- words ----------
raw = json.loads((ROOT / "source/audio16k.json").read_text())
words = []
for seg in raw["segments"]:
    for w in seg["words"]:
        t = w["word"].strip()
        # whisper splits "10-year", "2.8%", "15 %" into fragments: glue them back on
        if words and re.match(r"^[-.%]", t):
            words[-1]["text"] += t
            words[-1]["end"] = w["end"]
        else:
            words.append({"text": t, "start": w["start"], "end": w["end"]})


def at(phrase, after=0.0):
    """Start time of the first spoken word matching `phrase` (first word of it) after `after`."""
    key = re.sub(r"[^a-z0-9%.]", "", phrase.split()[0].lower())
    for w in words:
        if w["start"] >= after and re.sub(r"[^a-z0-9%.]", "", w["text"].lower()).startswith(key):
            return w["start"]
    raise KeyError(phrase)


# ---------- caption groups: 3-5 words, break on sentence end / pause ----------
groups, cur = [], []
for i, w in enumerate(words):
    cur.append(w)
    nxt = words[i + 1] if i + 1 < len(words) else None
    end_sent = w["text"][-1] in ".?!,"
    pause = nxt and nxt["start"] - w["end"] >= 0.15
    if len(cur) >= 4 or (end_sent and len(cur) >= 2) or pause or nxt is None:
        groups.append(cur)
        cur = []
EMPH = {"boring,", "comebacks", "crisis?", "over.", "10-year", "2.8%.", "exploding.", "15%", "record", "profits",
        "twist.", "deposits", "margins.", "battle", "cheapest", "stable", "war.", "earning", "big.", "backbone"}

# ---------- layout per aspect ----------
if ASPECT == "land":
    W, H = 1920, 1080
    VID = dict(x=0, y=0, s=1080)
    PANEL = dict(x=1080, y=0, w=840, h=1080)
    CAP = dict(x=0, w=1080, bottom=70, size=58, maxw=960)
    SCALE = 1.25
else:
    W, H = 1080, 1920
    VID = dict(x=0, y=0, s=1080)
    PANEL = dict(x=0, y=1080, w=1080, h=840)
    CAP = dict(x=0, w=1080, bottom=1920 - 1080 + 60, size=62, maxw=960)
    SCALE = 1.4

beats = json.loads((ROOT / "beats.json").read_text())


def esc(s):
    return html.escape(s)


ICONS = {  # simple line icons, 24-unit viewBox
    "home": '<path d="M3 11l9-7 9 7v9a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z"/>',
    "car": '<path d="M5 16h14M3 13l2-6h14l2 6v5h-3v-2H6v2H3z"/><circle cx="7.5" cy="13.5" r="1"/><circle cx="16.5" cy="13.5" r="1"/>',
    "biz": '<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M9 7V5a1 1 0 0 1 1-1h4a1 1 0 0 1 1 1v2M3 13h18"/>',
    "up": '<path d="M12 20V5M5 12l7-7 7 7"/>',
    "down": '<path d="M12 4v15M5 12l7 7 7-7"/>',
    "bank": '<path d="M3 10l9-6 9 6M5 10v8M9.5 10v8M14.5 10v8M19 10v8M3 21h18"/>',
    "shield": '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="M8.5 12l2.5 2.5 4.5-5"/>',
}


def icon(name, size=64):
    return (f'<svg viewBox="0 0 24 24" width="{size}" height="{size}" fill="none" stroke="currentColor" '
            f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</svg>')


# ---------- build beat markup + timeline ----------
markup, js, sfx = [], [], []
for bi, b in enumerate(beats):
    start = at(b["at"], b.get("after", 0)) - 0.25
    end = min(at(b["until"], start) - 0.3 if "until" in b else DUR, DUR)
    bid = f"b{bi}"
    accent = {"good": "var(--good)", "twist": "var(--warn)", "verdict": "var(--blue)"}[b["tone"]]
    items = []
    for ii, it in enumerate(b["items"]):
        iid = f"{bid}i{ii}"
        t = at(it["at"], start) - 0.12 if "at" in it else start + 0.15 + ii * 0.12
        kind = it["kind"]
        if kind == "kicker":
            h = f'<div id="{iid}" class="kicker">{esc(it["text"])}</div>'
        elif kind == "title":
            h = f'<div id="{iid}" class="title">{it["text"]}</div>'
        elif kind == "stat":
            h = (f'<div id="{iid}" class="stat"><span class="num" data-to="{it["value"]}" '
                 f'data-dec="{it.get("dec", 0)}">0</span><span class="unit">{esc(it.get("unit", ""))}</span></div>')
        elif kind == "label":
            h = f'<div id="{iid}" class="label">{esc(it["text"])}</div>'
        elif kind == "chip":
            h = (f'<div id="{iid}" class="chip">{icon(it.get("icon", "bank"), 40)}<span>{esc(it["text"])}</span></div>')
        elif kind == "icons":
            cells = "".join(
                f'<div id="{iid}c{k}" class="icell">{icon(c["icon"], 72)}<span>{esc(c["text"])}</span></div>'
                for k, c in enumerate(it["cells"]))
            h = f'<div id="{iid}" class="icons">{cells}</div>'
            for k, c in enumerate(it["cells"]):
                ct = at(c["at"], start) - 0.1
                js.append(f'tl.fromTo("#{iid}c{k}",{{opacity:0,y:30,scale:.8}},{{opacity:1,y:0,scale:1,duration:.45,ease:"back.out(1.8)"}},{ct:.2f});')
                sfx.append(ct)
        elif kind == "chart":  # falling NPA line
            pts = it["points"]
            mx = max(pts)
            path = " ".join(f"{'M' if k == 0 else 'L'}{k * 600 / (len(pts) - 1):.0f},{220 - p / mx * 200:.0f}"
                            for k, p in enumerate(pts))
            h = (f'<svg id="{iid}" class="chart" viewBox="-10 -10 620 250" width="600" height="240">'
                 f'<path class="grid" d="M0,220 H600"/>'
                 f'<path id="{iid}p" d="{path}" fill="none" stroke="{accent}" stroke-width="6" stroke-linecap="round" '
                 f'stroke-linejoin="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/>'
                 f'<circle id="{iid}d" cx="600" cy="{220 - pts[-1] / mx * 200:.0f}" r="10" fill="{accent}"/></svg>')
            js.append(f'tl.fromTo("#{iid}p",{{attr:{{"stroke-dashoffset":1}}}},{{attr:{{"stroke-dashoffset":0}},duration:2.2,ease:"power2.inOut"}},{t + .1:.2f});')
            js.append(f'tl.fromTo("#{iid}d",{{scale:0,transformOrigin:"50% 50%"}},{{scale:1,duration:.4,ease:"back.out(3)"}},{t + 2.2:.2f});')
        elif kind == "versus":
            h = (f'<div id="{iid}" class="versus">'
                 f'<div id="{iid}a" class="vs good">{icon("up", 70)}<b>{esc(it["a"])}</b></div>'
                 f'<div id="{iid}b" class="vs bad">{icon("down", 70)}<b>{esc(it["b"])}</b></div></div>')
            tb = at(it["b_at"], start) - 0.1
            js.append(f'tl.fromTo("#{iid}a",{{opacity:0,x:-40}},{{opacity:1,x:0,duration:.5,ease:"power3.out"}},{t:.2f});')
            js.append(f'tl.fromTo("#{iid}b",{{opacity:0,x:40}},{{opacity:1,x:0,duration:.5,ease:"power3.out"}},{tb:.2f});')
            sfx.append(tb)
        elif kind == "squeeze":
            h = (f'<div id="{iid}" class="squeeze"><div class="sq-label">{esc(it["text"])}</div>'
                 f'<div class="sq-track"><div id="{iid}f" class="sq-fill"></div></div></div>')
            js.append(f'tl.fromTo("#{iid}f",{{scaleX:1}},{{scaleX:.55,duration:1.6,ease:"power2.inOut"}},{t + .3:.2f});')
        elif kind == "arrow":
            h = (f'<div id="{iid}" class="arrow"><span id="{iid}a" class="from">{esc(it["from"])}</span>'
                 f'<span class="arr">→</span><span id="{iid}b" class="to">{esc(it["to"])}</span></div>')
            tb = at(it["to_at"], start) - 0.1
            js.append(f'tl.fromTo("#{iid}b",{{opacity:0,scale:.7}},{{opacity:1,scale:1,duration:.5,ease:"back.out(2)"}},{tb:.2f});')
        if kind not in ("icons",):
            js.append(f'tl.fromTo("#{iid}",{{opacity:0,y:36}},{{opacity:1,y:0,duration:.55,ease:"power3.out"}},{t:.2f});')
        if kind == "stat":
            js.append(f'(function(){{var e=document.querySelector("#{iid} .num"),o={{v:0}};'
                      f'tl.fromTo(o,{{v:0}},{{v:{it["value"]},duration:1.2,ease:"power2.out",'
                      f'onUpdate:function(){{e.textContent=o.v.toFixed({it.get("dec", 0)})}}}},{t:.2f});}})();')
        if kind in ("chip", "stat", "title"):
            sfx.append(t)
        items.append(h)
    markup.append(
        f'<div id="{bid}" class="beat clip" data-start="{start:.2f}" data-duration="{end - start:.2f}" '
        f'data-track-index="2" style="--accent:{accent}"><div id="{bid}in" class="beat-in">{"".join(items)}</div></div>')
    js.append(f'tl.fromTo("#{bid}in",{{opacity:1}},{{opacity:0,y:-24,duration:.35,ease:"power2.in"}},{end - .4:.2f});')
    js.append(f'tl.fromTo("#bar",{{scaleX:{start / DUR:.4f}}},{{scaleX:{min(end + .3, DUR) / DUR:.4f},duration:{end + .3 - start:.2f},ease:"none"}},{start:.2f});')
    # punch-in on the avatar at every beat change
    js.append(f'tl.to("#vwrap",{{scale:{1.06 if bi % 2 else 1.0},duration:.7,ease:"power2.inOut"}},{start:.2f});')

# captions
cap_html = []
for gi, g in enumerate(groups):
    gs, ge = max(g[0]["start"] - 0.05, 0.15), min(g[-1]["end"] + 0.12, DUR)
    if gi + 1 < len(groups):
        ge = min(ge, groups[gi + 1][0]["start"] - 0.05)
    spans = "".join(
        f'<span id="c{gi}w{k}" class="w{" em" if w["text"] in EMPH else ""}">{esc(w["text"])}</span> '
        for k, w in enumerate(g))
    cap_html.append(f'<div id="c{gi}" class="cap clip" data-start="{gs:.2f}" data-duration="{ge - gs:.2f}" '
                    f'data-track-index="3"><div class="cap-in">{spans}</div></div>')
    for k, w in enumerate(g):
        js.append(f'tl.fromTo("#c{gi}w{k}",{{opacity:.45}},{{opacity:1,duration:.08}},{max(w["start"], gs):.2f});')

# chapter whooshes
whoosh = []
for bi, b in enumerate(beats):
    if b.get("chapter"):
        t = max(at(b["at"], b.get("after", 0)) - 0.55, 0.05)
        whoosh.append(f'<audio id="wh{bi}" class="clip" src="assets/whoosh.wav" data-start="{t:.2f}" '
                      f'data-duration="0.6" data-volume="0.35" data-track-index="6"></audio>')
ticks = "".join(
    f'<audio id="tk{k}" class="clip" src="assets/tick.wav" data-start="{t:.2f}" data-duration="0.12" '
    f'data-volume="0.18" data-track-index="7"></audio>' for k, t in enumerate(sorted(set(round(x, 2) for x in sfx))))

S = SCALE
page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width={W}, height={H}" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>
:root {{ --ground:#000000; --panel:#000000; --ink:#FFFFFF; --mute:#AFAFAF; --good:#06C167; --warn:#FFC043; --blue:#276EF1; --font:'Inter'; }}
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ width:{W}px; height:{H}px; overflow:hidden; background:var(--ground); }}
#root {{ position:relative; width:100%; height:100%; font-family:var(--font); color:var(--ink); }}
#bg {{ position:absolute; inset:0; background:#000; }}
#vbox {{ position:absolute; left:{VID['x']}px; top:{VID['y']}px; width:{VID['s']}px; height:{VID['s']}px; overflow:hidden; }}
#vwrap {{ position:absolute; inset:0; transform-origin:50% 35%; }}
#avatar {{ position:absolute; left:0; top:0; width:{VID['s']}px; height:{VID['s']}px; object-fit:cover; }}
#vfade {{ position:absolute; inset:0; pointer-events:none;
  background:{"linear-gradient(90deg, transparent 78%, var(--ground) 100%), linear-gradient(180deg, transparent 62%, rgba(0,0,0,.85) 100%)" if ASPECT == 'land' else "linear-gradient(180deg, transparent 58%, rgba(0,0,0,.6) 82%, var(--ground) 100%)"}; }}
#panel {{ position:absolute; left:{PANEL['x']}px; top:{PANEL['y']}px; width:{PANEL['w']}px; height:{PANEL['h']}px; }}
#brand {{ position:absolute; left:{int(64 * S)}px; top:{int(56 * S) if ASPECT == 'land' else 24}px; font-weight:700; font-size:{int(20 * S)}px; letter-spacing:0; color:var(--mute); }}
#brand b {{ color:var(--ink); }}
#bartrack {{ position:absolute; left:{int(64 * S)}px; right:{int(64 * S)}px; bottom:{int(56 * S) if ASPECT == 'land' else 40}px; height:4px; background:rgba(255,255,255,.08); border-radius:2px; }}
#bar {{ position:absolute; inset:0; background:var(--ink); transform-origin:0 50%; border-radius:2px; }}
.beat {{ position:absolute; left:{PANEL['x']}px; top:{PANEL['y']}px; width:{PANEL['w']}px; height:{PANEL['h']}px; }}
.beat-in {{ position:absolute; left:{int(64 * S)}px; right:{int(64 * S)}px; top:0; bottom:0; display:flex; flex-direction:column; justify-content:center; gap:{int(22 * S)}px; }}
.kicker {{ font-weight:700; font-size:{int(22 * S)}px; letter-spacing:0; color:var(--accent); }}
.title {{ font-weight:900; font-size:{int(76 * S)}px; line-height:1.0; letter-spacing:-.03em; }}
.title em {{ font-style:normal; color:var(--accent); }}
.stat {{ display:flex; align-items:baseline; gap:8px; font-weight:900; color:var(--accent); }}
.stat .num {{ font-size:{int(190 * S)}px; line-height:.9; letter-spacing:-.05em; font-variant-numeric:tabular-nums; }}
.stat .unit {{ font-size:{int(90 * S)}px; }}
.label {{ font-weight:400; font-size:{int(30 * S)}px; color:var(--mute); line-height:1.3; }}
.chip {{ display:flex; align-items:center; gap:18px; padding:{int(18 * S)}px {int(26 * S)}px; border-radius:12px; background:#1A1A1A; font-weight:700; font-size:{int(36 * S)}px; }}
.chip svg {{ color:var(--accent); flex:none; }}
.icons {{ display:flex; gap:{int(22 * S)}px; }}
.icell {{ flex:1; display:flex; flex-direction:column; align-items:center; gap:12px; padding:{int(26 * S)}px 0; border-radius:12px; background:#1A1A1A; color:var(--accent); }}
.icell span {{ color:var(--ink); font-weight:700; font-size:{int(28 * S)}px; }}
.chart .grid {{ stroke:rgba(255,255,255,.15); stroke-width:2; }}
.versus {{ display:flex; gap:{int(22 * S)}px; }}
.vs {{ flex:1; display:flex; flex-direction:column; align-items:flex-start; gap:10px; padding:{int(28 * S)}px; border-radius:12px; background:#1A1A1A; }}
.vs b {{ font-size:{int(40 * S)}px; font-weight:900; }}
.vs.good {{ color:var(--good); }} .vs.bad {{ color:#FF6B6B; }}
.squeeze .sq-label {{ font-weight:700; font-size:{int(28 * S)}px; color:var(--mute); margin-bottom:12px; }}
.sq-track {{ height:{int(26 * S)}px; border-radius:13px; background:#262626; overflow:hidden; }}
.sq-fill {{ height:100%; background:var(--accent); transform-origin:0 50%; }}
.arrow {{ display:flex; flex-wrap:wrap; align-items:center; gap:18px; font-weight:900; font-size:{int(58 * S)}px; letter-spacing:-.02em; }}
.arrow .from {{ color:var(--mute); text-decoration:line-through; text-decoration-thickness:4px; }}
.arrow .arr {{ color:var(--mute); }}
.arrow .to {{ color:var(--accent); }}
.cap {{ position:absolute; left:{CAP['x']}px; width:{CAP['w']}px; bottom:{CAP['bottom']}px; text-align:center; overflow:visible; }}
.cap-in {{ display:inline-block; max-width:{CAP['maxw']}px; padding:8px 20px; border-radius:8px; background:rgba(0,0,0,.72);
  font-weight:900; font-size:{CAP['size']}px; line-height:1.15; letter-spacing:-.01em; }}
.cap .em {{ color:var(--warn); }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="{W}" data-height="{H}">
  <div id="bg"></div>
  <div id="vbox"><div id="vwrap">
    <video id="avatar" class="clip" src="assets/avatar.mp4" data-start="0" data-duration="{DUR}" data-track-index="0" data-has-audio="true" playsinline></video>
  </div><div id="vfade"></div></div>
  <div id="panel" data-layout-ignore>
    <div id="brand"><b>India's Banks</b> · Sector brief</div>
    <div id="bartrack"><div id="bar"></div></div>
  </div>
  {''.join(markup)}
  {''.join(cap_html)}
  <audio id="music" class="clip" src="assets/music.m4a" data-start="0" data-duration="{DUR}" data-volume="0.55" data-track-index="5"></audio>
  {''.join(whoosh)}
  {ticks}
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
tl.set({{}}, {{}}, {DUR});
window.__timelines["main"] = tl;
tl.seek(0);
</script>
</body>
</html>
"""
OUT = ROOT / ("hf" if ASPECT == "land" else "hf-port"); (OUT / "index.html").write_text(page)
print(f"wrote hf/index.html ({ASPECT} {W}x{H}), {len(beats)} beats, {len(groups)} caption groups")
