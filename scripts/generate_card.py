#!/usr/bin/env python3
"""Build a "Microsoft Learn Certification Wrapped" image (credentials only) from a data.json file.

Usage: python3 generate_card.py data.json output.png
Needs: pip install pillow numpy
"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageChops

BG = (14, 22, 40); PANEL = (24, 36, 62); TEXT = (240, 244, 250); MUTED = (150, 165, 190)
W = 1200

FONT_DIRS = ["/usr/share/fonts/opentype/inter", "/usr/share/fonts/truetype/inter",
             os.path.expanduser("~/.fonts"), "/Library/Fonts", "C:/Windows/Fonts"]
WEIGHTS = {"Regular": "arial.ttf", "SemiBold": "arialbd.ttf", "Bold": "arialbd.ttf", "ExtraBold": "arialbd.ttf"}

def font(weight, size):
    for d in FONT_DIRS:
        p = os.path.join(d, f"Inter-{weight}.otf")
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    for name in (WEIGHTS[weight], "DejaVuSans-Bold.ttf" if weight != "Regular" else "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()

def fmt_minutes(m):
    if not m:
        return "no study time listed"
    return f"{m // 60} h {m % 60:02d} min" if m >= 60 else f"{m} min"

def main(data_path, out_path):
    data = json.load(open(data_path, encoding="utf-8"))
    cats = data["categories"]
    year = data.get("year", 2026)
    footer = data.get("footer", "")
    title = data.get("title", "Microsoft Learn Certification Wrapped")

    for c in cats:
        c["minutes"] = sum(i.get("minutes") or 0 for i in c["items"])
        c["count"] = len(c["items"])
        # certifications first, then longest study time first
        c["items"].sort(key=lambda i: (i["type"] != "cert", -(i.get("minutes") or 0)))

    n_cred = sum(c["count"] for c in cats)
    n_cert = sum(1 for c in cats for i in c["items"] if i["type"] == "cert")
    n_skill = n_cred - n_cert
    hours = round(sum(c["minutes"] for c in cats) / 60)

    by_hours = sorted(cats, key=lambda c: -c["minutes"])
    by_count = sorted(cats, key=lambda c: -c["count"])

    list_h = sum(60 + len(c["items"]) * 34 + 16 for c in by_hours)
    chart_h = 66 + len(cats) * 42 + 24
    H = 50 + 230 + 30 + chart_h + 24 + list_h + 90
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)

    # Banner: Microsoft blue gradient with a four-colour strip
    hw, hh = W - 120, 230
    stops = [(0, (16, 62, 140)), (0.55, (0, 120, 212)), (1, (42, 170, 240))]
    g = np.zeros((hh, hw, 3), dtype=np.uint8)
    for x in range(hw):
        t = x / (hw - 1)
        for (a, ca), (b, cb) in zip(stops, stops[1:]):
            if a <= t <= b:
                u = (t - a) / (b - a)
                g[:, x] = [int(ca[i] + (cb[i] - ca[i]) * u) for i in range(3)]
                break
    mask = Image.new("L", (hw, hh), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, hw - 1, hh - 1), 28, fill=255)
    im.paste(Image.fromarray(g), (60, 50), mask)
    strip = Image.new("RGB", (hw, hh)); sd = ImageDraw.Draw(strip)
    for k, col in enumerate([(242, 80, 34), (127, 186, 0), (0, 164, 239), (255, 185, 0)]):
        sd.rectangle((k * hw // 4, hh - 10, (k + 1) * hw // 4, hh), fill=col)
    sm = Image.new("L", (hw, hh), 0); sm.paste(Image.new("L", (hw, 10), 255), (0, hh - 10))
    im.paste(strip, (60, 50), ImageChops.multiply(sm, mask))
    d.text((92, 72), f"MY {year}", font=font("ExtraBold", 28), fill="white")
    tsize = 70
    while tsize > 40 and d.textlength(title, font=font("ExtraBold", tsize)) > W - 160:
        tsize -= 2
    d.text((90, 110 + (70 - tsize) // 2), title, font=font("ExtraBold", tsize), fill="white")
    tag = f"{n_cred} credentials  \u00b7  {n_cert} certifications  \u00b7  {n_skill} Applied Skills  \u00b7  {hours} hours of study"
    d.text((92, 198), tag, font=font("SemiBold", 28), fill="white")

    # Two bar charts
    def chart(x, y, w, title, rows, fmt):
        d.rounded_rectangle((x, y, x + w, y + chart_h), 18, fill=PANEL)
        d.text((x + 24, y + 18), title, font=font("SemiBold", 22), fill=TEXT)
        mx = max(v for _, _, v in rows) or 1
        for i, (name, col, v) in enumerate(rows):
            yy = y + 66 + i * 42
            d.text((x + 24, yy + 4), name, font=font("Regular", 18), fill=MUTED)
            bw = int((w - 48 - 190 - 70) * v / mx) if v else 0
            d.rounded_rectangle((x + 190, yy, x + 190 + max(bw, 4), yy + 28), 6, fill=tuple(col))
            d.text((x + 190 + max(bw, 4) + 10, yy + 3), fmt(v), font=font("SemiBold", 18), fill=TEXT)
    cy = 310
    chart(60, cy, 525, "Credentials per category", [(c["name"], c["color"], c["count"]) for c in by_count], str)
    chart(615, cy, 525, "Study hours per category", [(c["name"], c["color"], c["minutes"] / 60) for c in by_hours],
          lambda v: f"{v:.1f} h" if v else "n/a")

    # Category list, most study time first
    y = cy + chart_h + 24
    for c in by_hours:
        col = tuple(c["color"]); h = 60 + len(c["items"]) * 34
        d.rounded_rectangle((60, y, 1140, y + h), 16, fill=PANEL)
        d.rectangle((60, y + 14, 66, y + h - 14), fill=col)
        d.text((86, y + 14), c["name"], font=font("Bold", 24), fill=col)
        for i, it in enumerate(c["items"]):
            yy = y + 54 + i * 34
            if it["type"] == "cert":
                d.ellipse((89, yy + 7, 103, yy + 21), outline=col, width=3)
            else:
                d.ellipse((90, yy + 8, 102, yy + 20), fill=col)
            d.text((116, yy), it["title"], font=font("Regular", 21), fill=TEXT)
            s = fmt_minutes(it.get("minutes"))
            d.text((1115 - d.textlength(s, font=font("Regular", 19)), yy + 1), s, font=font("Regular", 19), fill=MUTED)
        y += h + 16

    d.text((60, H - 52), footer, font=font("Regular", 22), fill=MUTED)
    leg = "Filled dot: Applied Skill   Ring: certification"
    d.text((W - 60 - d.textlength(leg, font=font("Regular", 18)), H - 48), leg, font=font("Regular", 18), fill=MUTED)
    im.save(out_path)
    print(f"Saved {out_path} ({W}x{H}): {n_cred} credentials, {n_cert} certs, {n_skill} skills, {hours} h")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Usage: python3 generate_card.py data.json output.png")
    main(*sys.argv[1:])
