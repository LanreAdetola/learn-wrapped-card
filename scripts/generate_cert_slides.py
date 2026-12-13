#!/usr/bin/env python3
"""LinkedIn-friendly Certification Wrapped: two 1080x1350 (4:5) images with large text.
Slide 1: headline numbers, study hours per category, certifications earned.
Slide 2: every credential by category.

Usage: python3 generate_cert_slides.py data.json slide1.png slide2.png
(data.json is the same file generate_card.py uses.)
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from generate_card import font, BG, PANEL, TEXT, MUTED
from PIL import Image, ImageDraw, ImageChops
import numpy as np
W,H=1080,1350
def fm(m): return "no time listed" if not m else (f"{m//60} h {m%60:02d} min" if m>=60 else f"{m} min")
def banner(im,d,year,title,sub):
    hw,hh=W-80,250
    stops=[(0,(16,62,140)),(0.55,(0,120,212)),(1,(42,170,240))]
    g=np.zeros((hh,hw,3),dtype=np.uint8)
    for x in range(hw):
        t=x/(hw-1)
        for (a,ca),(b,cb) in zip(stops,stops[1:]):
            if a<=t<=b:
                u=(t-a)/(b-a); g[:,x]=[int(ca[i]+(cb[i]-ca[i])*u) for i in range(3)]; break
    mask=Image.new("L",(hw,hh),0); ImageDraw.Draw(mask).rounded_rectangle((0,0,hw-1,hh-1),30,fill=255)
    im.paste(Image.fromarray(g),(40,40),mask)
    st=Image.new("RGB",(hw,hh)); sd=ImageDraw.Draw(st)
    for k,c in enumerate([(242,80,34),(127,186,0),(0,164,239),(255,185,0)]): sd.rectangle((k*hw//4,hh-12,(k+1)*hw//4,hh),fill=c)
    sm=Image.new("L",(hw,hh),0); sm.paste(Image.new("L",(hw,12),255),(0,hh-12))
    im.paste(st,(40,40),ImageChops.multiply(sm,mask))
    d.text((76,66),f"MY {year}",font=font("ExtraBold",34),fill="white")
    d.text((74,112),title[0],font=font("ExtraBold",64),fill="white")
    d.text((74,182),title[1],font=font("ExtraBold",64),fill="white")
def main(src,out1,out2):
    data=json.load(open(src, encoding="utf-8")); cats=data["categories"]; year=data["year"]
    for c in cats:
        c["min"]=sum(i.get("minutes") or 0 for i in c["items"]); c["n"]=len(c["items"])
        c["items"].sort(key=lambda i:(i["type"]!="cert",-(i.get("minutes") or 0)))
    n=sum(c["n"] for c in cats); certs=sum(1 for c in cats for i in c["items"] if i["type"]=="cert")
    skills=n-certs; hrs=round(sum(c["min"] for c in cats)/60)
    cats=sorted(cats,key=lambda c:-c["min"])
    # ---- slide 1
    im=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(im)
    banner(im,d,year,("Microsoft Learn","Certification Wrapped"),"")
    y=320; tw=(W-80-3*16)//4
    for i,(v,l) in enumerate([(str(n),"credentials"),(str(certs),"certs"),(str(skills),"Applied Skills"),(str(hrs),"study hours")]):
        x=40+i*(tw+16); d.rounded_rectangle((x,y,x+tw,y+170),22,fill=PANEL)
        d.text((x+22,y+14),v,font=font("ExtraBold",84),fill=TEXT); d.text((x+22,y+124),l,font=font("SemiBold",25),fill=MUTED)
    y=520; d.text((40,y),"Study hours by category",font=font("Bold",38),fill=TEXT); y+=64
    mx=max(c["min"] for c in cats); rh=88
    for c in cats:
        col=tuple(c["color"]); d.text((40,y+6),c["name"],font=font("SemiBold",32),fill=col)
        d.text((40,y+46),f"{c['n']} credential{'s' if c['n']>1 else ''}",font=font("Regular",24),fill=MUTED)
        bx=290; bw=int((W-40-bx-190)*c["min"]/mx)
        d.rounded_rectangle((bx,y+8,bx+max(bw,8),y+64),12,fill=col)
        s=f"{c['min']/60:.1f} h"; d.text((bx+max(bw,8)+16,y+16),s,font=font("ExtraBold",36),fill=TEXT); y+=rh
    y+=10; d.rounded_rectangle((40,y,W-40,y+150),22,fill=PANEL)
    d.text((70,y+16),"Certifications earned",font=font("SemiBold",26),fill=MUTED)
    cl=[i["title"] for c in cats for i in c["items"] if i["type"]=="cert"]
    for k,t in enumerate(cl): d.text((70,y+56+k*44),"○  "+t,font=font("Bold",32),fill=TEXT)
    d.text((40,H-46),"Hours are the listed learning-path durations, not time spent.",font=font("Regular",22),fill=MUTED)
    im.save(out1)
    # ---- slide 2
    im=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(im)
    d.text((40,36),f"My {year} credentials",font=font("ExtraBold",52),fill=TEXT)
    d.text((40,100),"Filled dot: Applied Skill     Ring: certification",font=font("Regular",24),fill=MUTED)
    y=150
    for c in cats:
        col=tuple(c["color"]); d.rounded_rectangle((40,y,W-40,y+52+len(c["items"])*46+8),20,fill=PANEL)
        d.rectangle((40,y+14,48,y+38+len(c["items"])*46),fill=col)
        d.text((70,y+10),c["name"],font=font("Bold",32),fill=col)
        h=f"{c['min']/60:.1f} h"; d.text((W-70-d.textlength(h,font=font("Bold",30)),y+12),h,font=font("Bold",30),fill=col)
        for k,it in enumerate(c["items"]):
            yy=y+56+k*46
            if it["type"]=="cert": d.ellipse((72,yy+10,92,yy+30),outline=col,width=4)
            else: d.ellipse((74,yy+12,90,yy+28),fill=col)
            d.text((108,yy+2),it["title"],font=font("Regular",28),fill=TEXT)
            s=fm(it.get("minutes")); d.text((W-70-d.textlength(s,font=font("Regular",25)),yy+5),s,font=font("Regular",25),fill=MUTED)
        y+=52+len(c["items"])*46+8+14
    print("slide2 bottom",y)
    im.save(out2)
if __name__=="__main__": main(*sys.argv[1:])
