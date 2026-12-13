#!/usr/bin/env python3
"""Build a "Microsoft Learn Wrapped" image covering ALL learning (modules and learning paths),
not only the ones that led to a credential.

Usage: python3 generate_learn_card.py learn-data.json output.png
Needs: pip install pillow numpy
"""
import sys, os, json, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from generate_card import font, BG, PANEL, TEXT, MUTED, W
from PIL import Image, ImageDraw, ImageChops
import numpy as np

PALETTE = [(80,190,255),(255,110,140),(255,150,120),(255,190,70),(190,150,255),(120,200,140),(100,220,210),(150,165,190)]
MON = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]

def fm(m):
    return f"{m // 60} h {m % 60:02d} min" if m >= 60 else f"{m} min"

def main(data_path, out_path):
    data = json.load(open(data_path, encoding="utf-8"))
    year = data.get("year", 2026)
    mods = data["modules"]
    nlp = data.get("learning_paths", 0)
    creds, certs, skills = data.get("credentials", 0), data.get("certs", 0), data.get("skills", 0)
    footer = data.get("footer", "Hours are Microsoft's listed module durations, not time spent.")

    th = collections.Counter(); mo = collections.Counter(); days = set(); tot = 0; passed = 0
    for m in mods:
        th[m["theme"]] += m["minutes"]; tot += m["minutes"]
        mo[int(m["date"][5:7]) - 1] += 1; days.add(m["date"]); passed += bool(m.get("passed"))
    themes = sorted(th.items(), key=lambda kv: -kv[1])
    col = {n: tuple((data.get("theme_colors") or {}).get(n) or PALETTE[i % len(PALETTE)]) for i, (n, _) in enumerate(themes)}
    top = sorted(mods, key=lambda m: -m["minutes"])[:5]
    best = max(mo, key=lambda k: mo[k])
    stats = [(str(len(mods)), "modules"), (str(nlp), "learning paths"), (str(round(tot / 60)), "hours listed"), (str(len(days)), "study days")]

    ch = max(66 + len(themes) * 42 + 24, 66 + 12 * 30 + 16)
    H = 50 + 230 + 30 + 120 + 24 + ch + 24 + (60 + 5 * 34) + 24 + 94 + 90
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    hw, hh = W - 120, 230
    stops = [(0, (16, 62, 140)), (0.55, (0, 120, 212)), (1, (42, 170, 240))]
    gr = np.zeros((hh, hw, 3), dtype=np.uint8)
    for x in range(hw):
        t = x / (hw - 1)
        for (a, ca), (b, cb) in zip(stops, stops[1:]):
            if a <= t <= b:
                u = (t - a) / (b - a); gr[:, x] = [int(ca[i] + (cb[i] - ca[i]) * u) for i in range(3)]; break
    mask = Image.new("L", (hw, hh), 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, hw - 1, hh - 1), 28, fill=255)
    im.paste(Image.fromarray(gr), (60, 50), mask)
    strip = Image.new("RGB", (hw, hh)); sd = ImageDraw.Draw(strip)
    for k, c in enumerate([(242, 80, 34), (127, 186, 0), (0, 164, 239), (255, 185, 0)]):
        sd.rectangle((k * hw // 4, hh - 10, (k + 1) * hw // 4, hh), fill=c)
    sm = Image.new("L", (hw, hh), 0); sm.paste(Image.new("L", (hw, 10), 255), (0, hh - 10))
    im.paste(strip, (60, 50), ImageChops.multiply(sm, mask))
    d.text((92, 72), f"MY {year}", font=font("ExtraBold", 28), fill="white")
    d.text((90, 110), "Microsoft Learn Wrapped", font=font("ExtraBold", 70), fill="white")
    d.text((92, 198), f"All the learning, not just the credentials  ·  {creds} credentials earned", font=font("SemiBold", 28), fill="white")

    y = 310; w = (W - 120 - 60) // 4
    for i, (v, l) in enumerate(stats):
        x = 60 + i * (w + 20); d.rounded_rectangle((x, y, x + w, y + 120), 18, fill=PANEL)
        d.text((x + 24, y + 16), v, font=font("ExtraBold", 52), fill=TEXT); d.text((x + 24, y + 82), l, font=font("Regular", 20), fill=MUTED)
    y += 144

    def panel(x, pw, title, rows, fmt, wide):
        d.rounded_rectangle((x, y, x + pw, y + ch), 18, fill=PANEL); d.text((x + 24, y + 18), title, font=font("SemiBold", 22), fill=TEXT)
        mx = max(v for _, _, v in rows) or 1
        step, lw, bh = (42, 250, 28) if wide else (30, 70, 20)
        for i, (n, c, v) in enumerate(rows):
            yy = y + 66 + i * step
            d.text((x + 24, yy + 4), n, font=font("Regular", 16 if wide else 17), fill=MUTED)
            bw = int((pw - 48 - lw - 70) * v / mx) if v else 0
            d.rounded_rectangle((x + 24 + lw, yy, x + 24 + lw + max(bw, 4), yy + bh), 6, fill=c)
            d.text((x + 24 + lw + max(bw, 4) + 10, yy + (3 if wide else 0)), fmt(v), font=font("SemiBold", 17), fill=TEXT)
    panel(60, 640, "Listed study hours by category", [(n, col[n], m / 60) for n, m in themes], lambda v: f"{v:.1f} h", True)
    panel(720, 420, "Modules completed per month", [(MON[i], (0, 164, 239) if i != best else (255, 185, 0), mo[i]) for i in range(12)], str, False)
    y += ch + 24

    d.rounded_rectangle((60, y, 1140, y + 60 + 5 * 34), 16, fill=PANEL); d.text((86, y + 14), "Longest single modules", font=font("Bold", 24), fill=TEXT)
    for i, m in enumerate(top):
        yy = y + 54 + i * 34; d.ellipse((90, yy + 8, 102, yy + 20), fill=col[m["theme"]])
        t = m["title"] if d.textlength(m["title"], font=font("Regular", 21)) < 830 else m["title"][:60] + "..."
        d.text((116, yy), t, font=font("Regular", 21), fill=TEXT); s = fm(m["minutes"])
        d.text((1115 - d.textlength(s, font=font("Regular", 19)), yy + 1), s, font=font("Regular", 19), fill=MUTED)
    y += 60 + 5 * 34 + 24
    d.rounded_rectangle((60, y, 1140, y + 94), 16, fill=PANEL)
    pr = round(100 * passed / len(mods))
    d.text((86, y + 14), f"Busiest month: {MON[best]} ({mo[best]} modules)  ·  {pr}% of modules with a passed assessment", font=font("SemiBold", 22), fill=TEXT)
    d.text((86, y + 52), f"{certs} certifications and {skills} Applied Skills came out of this, the rest was learning for its own sake.", font=font("Regular", 20), fill=MUTED)
    d.text((60, H - 52), footer, font=font("Regular", 20), fill=MUTED)
    im.save(out_path)
    print(f"Saved {out_path} ({W}x{H}): {len(mods)} modules, {nlp} paths, {round(tot/60)} h, {len(days)} days")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Usage: python3 generate_learn_card.py learn-data.json output.png")
    main(*sys.argv[1:])
