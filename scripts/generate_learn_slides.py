#!/usr/bin/env python3
"""LinkedIn-friendly Learn Wrapped (all learning): two 1080x1350 (4:5) images with large text.
Slide 1: modules, paths, hours, study days, hours by category, busiest month.
Slide 2: modules per month and the five longest modules.

Usage: python3 generate_learn_slides.py learn-data.json slide1.png slide2.png
(learn-data.json is the same file generate_learn_card.py uses; "theme" should be one of the six categories.)
"""
import sys, os, json, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from generate_cert_slides import font, BG, PANEL, TEXT, MUTED, W, H, banner, fm
from PIL import Image, ImageDraw
MON = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
DEFAULT = {"Developer":(120,200,140),"AI":(80,190,255),"Business ops":(255,150,120),"Infra":(190,150,255),"Security":(255,110,140),"Data":(255,190,70)}
FALLBACK = [(100,220,210),(150,165,190),(255,185,0),(0,164,239)]

def build(data_path, o1, o2):
    data = json.load(open(data_path, encoding="utf-8"))
    year = data.get("year", 2026); mods = data["modules"]; nlp = data.get("learning_paths", 0)
    certs, skills = data.get("certs", 0), data.get("skills", 0)
    th = collections.Counter(); mo = collections.Counter(); days = set(); tot = 0; ps = 0
    for m in mods:
        th[m["theme"]] += m["minutes"]; tot += m["minutes"]; mo[int(m["date"][5:7]) - 1] += 1; days.add(m["date"]); ps += bool(m.get("passed"))
    themes = sorted(th.items(), key=lambda kv: -kv[1]); best = max(mo, key=lambda k: mo[k])
    COL = {}; extra = iter(FALLBACK)
    for n, _ in themes: COL[n] = tuple((data.get("theme_colors") or {}).get(n) or DEFAULT.get(n) or next(extra, (150,165,190)))
    top = sorted(mods, key=lambda m: -m["minutes"])[:5]; pr = round(100 * ps / len(mods))
    im=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(im)
    banner(im,d,year,("Microsoft Learn","Wrapped"),"")
    d.text((76,196),"",font=font("Regular",10),fill="white")
    y=320; tw=(W-80-60)//4
    for i,(v,l) in enumerate([(str(len(mods)),"modules"),(str(nlp),"paths"),(str(round(tot/60)),"hours"),(str(len(days)),"days")]):
        x=40+i*(tw+20); d.rounded_rectangle((x,y,x+tw,y+160),22,fill=PANEL)
        d.text((x+22,y+14),v,font=font("ExtraBold",72),fill=TEXT); d.text((x+22,y+112),l,font=font("SemiBold",28),fill=MUTED)
    y=510; d.text((40,y),"Listed study hours by category",font=font("Bold",38),fill=TEXT); y+=64
    mx=max(m for _,m in themes)
    for n,m in themes:
        col=COL[n]; d.text((40,y+14),n,font=font("SemiBold",32),fill=col)
        bx=290; bw=int((W-40-bx-190)*m/mx); d.rounded_rectangle((bx,y+8,bx+max(bw,8),y+64),12,fill=col)
        d.text((bx+max(bw,8)+16,y+16),f"{m/60:.1f} h",font=font("ExtraBold",36),fill=TEXT); y+=80
    y+=12; d.rounded_rectangle((40,y,W-40,y+170),22,fill=PANEL)
    d.text((70,y+18),f"Busiest month: {MON[best]}  ({mo[best]} modules)",font=font("Bold",34),fill=TEXT)
    d.text((70,y+68),f"{pr}% of modules with a passed assessment",font=font("Regular",30),fill=MUTED)
    d.text((70,y+112),f"{certs} certifications and {skills} Applied Skills came out of it",font=font("Regular",30),fill=MUTED)
    d.text((40,H-46),"Hours are Microsoft's listed module durations, not time spent.",font=font("Regular",22),fill=MUTED)
    im.save(o1)
    im=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(im)
    d.text((40,36),f"Modules per month, {year}",font=font("ExtraBold",52),fill=TEXT)
    y=120; mxm=max(mo.values()); rh=56
    for i in range(12):
        c=(255,185,0) if i==best else (0,164,239)
        d.text((40,y+8),MON[i],font=font("SemiBold",30),fill=MUTED)
        bw=int((W-40-150-110)*mo[i]/mxm); d.rounded_rectangle((150,y+4,150+max(bw,6),y+44),10,fill=c)
        d.text((150+max(bw,6)+14,y+6),str(mo[i]),font=font("ExtraBold",32),fill=TEXT); y+=rh
    y+=20; RH=82; d.rounded_rectangle((40,y,W-40,y+64+5*RH),22,fill=PANEL); d.text((70,y+14),"Longest single modules",font=font("Bold",34),fill=TEXT)
    f26=font("Regular",26)
    for k,m_ in enumerate(top):
        mi=m_["minutes"]; cat=m_["theme"]; title=m_["title"]
        yy=y+68+k*RH; col=COL[cat]; d.ellipse((72,yy+8,92,yy+28),fill=col)
        mw=W-70-108-20; words=title.split(); lines=[""]
        for w_ in words:
            if d.textlength((lines[-1]+" "+w_).strip(),font=f26)<=mw: lines[-1]=(lines[-1]+" "+w_).strip()
            else: lines.append(w_)
        lines=lines[:2]
        for j,l in enumerate(lines): d.text((108,yy+j*30-(0 if len(lines)>1 else 0)),l,font=f26,fill=TEXT)
        s_=fm(int(mi)); d.text((W-70-d.textlength(s_,font=font("Bold",26)),yy+(0 if len(lines)<2 else 0)),"",font=f26,fill=col)
        d.text((108,yy+len(lines)*30),s_,font=font("SemiBold",24),fill=col)
    im.save(o2); print(f"Saved {o1} and {o2}: {len(mods)} modules, {round(tot/60)} h")
if __name__ == "__main__":
    if len(sys.argv) != 4: sys.exit("Usage: python3 generate_learn_slides.py learn-data.json slide1.png slide2.png")
    build(*sys.argv[1:])
