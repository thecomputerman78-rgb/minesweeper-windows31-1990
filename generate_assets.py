#!/usr/bin/env python3
"""Generate ORIGINAL retro-style assets. No Microsoft sprites/sounds used.
Drawn from scratch with PIL; sounds synthesized with stdlib wave/math."""
import math, os, struct, wave
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
os.makedirs(OUT, exist_ok=True)
S = 48  # tile px (drawn big, game scales via canvas anyway)
GRAY, LIGHT, DARK, MID = (192,192,192), (255,255,255), (128,128,128), (160,160,160)
NUM_COLORS = {1:(0,0,255),2:(0,128,0),3:(255,0,0),4:(0,0,128),
              5:(128,0,0),6:(0,128,128),7:(0,0,0),8:(128,128,128)}

def font(size):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              "C:\\Windows\\Fonts\\arialbd.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def raised(d, box, fill=GRAY, w=4):
    x0,y0,x1,y1 = box
    d.rectangle(box, fill=fill)
    d.line([(x0,y1),(x0,y0),(x1,y0)], fill=LIGHT, width=w)
    d.line([(x0,y1),(x1,y1),(x1,y0)], fill=DARK, width=w)

def save(img, name): img.save(os.path.join(OUT, name))

# tiles
img = Image.new("RGB",(S,S)); raised(ImageDraw.Draw(img),(0,0,S-1,S-1)); save(img,"tile_hidden.png")
img = Image.new("RGB",(S,S),GRAY); d=ImageDraw.Draw(img)
d.rectangle((0,0,S-1,S-1), outline=DARK, width=2); save(img,"tile_revealed.png")
for n,c in NUM_COLORS.items():
    img = Image.new("RGB",(S,S),GRAY); d=ImageDraw.Draw(img)
    d.rectangle((0,0,S-1,S-1), outline=DARK, width=2)
    d.text((S/2,S/2), str(n), fill=c, font=font(30), anchor="mm")
    save(img, f"number_{n}.png")

def flag_img():
    img = Image.new("RGB",(S,S)); d=ImageDraw.Draw(img); raised(d,(0,0,S-1,S-1))
    d.polygon([(14,10),(14,26),(34,18)], fill=(255,0,0))
    d.line([(14,10),(14,38)], fill=(0,0,0), width=4)
    d.rectangle((8,38,22,42), fill=(0,0,0)); return img
save(flag_img(), "flag.png")

def mine_img(bg=GRAY, raised_tile=False):
    img = Image.new("RGB",(S,S),bg); d=ImageDraw.Draw(img)
    if raised_tile: raised(d,(0,0,S-1,S-1))
    else: d.rectangle((0,0,S-1,S-1), outline=DARK, width=2)
    cx=cy=S//2
    for a in range(0,360,45):
        r=math.radians(a)
        d.line([(cx,cy),(cx+17*math.cos(r),cy+17*math.sin(r))], fill=(0,0,0), width=5)
    d.ellipse((cx-11,cy-11,cx+11,cy+11), fill=(0,0,0))
    d.ellipse((cx-6,cy-7,cx-1,cy-2), fill=(255,255,255)); return img
save(mine_img(), "mine.png")
save(mine_img(bg=(255,0,0)), "mine_exploded.png")
img = mine_img(raised_tile=True); d=ImageDraw.Draw(img)
d.line([(4,4),(S-5,S-5)], fill=(255,0,0), width=5)
d.line([(S-5,4),(4,S-5)], fill=(255,0,0), width=5); save(img,"mine_wrong_flag.png")
img = Image.new("RGB",(S,S)); d=ImageDraw.Draw(img); raised(d,(0,0,S-1,S-1))
d.text((S/2,S/2), "?", fill=(0,0,0), font=font(30), anchor="mm"); save(img,"question.png")

def face(kind):
    img = Image.new("RGB",(72,72)); d=ImageDraw.Draw(img); raised(d,(0,0,71,71), w=5)
    d.ellipse((12,10,60,62), fill=(255,255,0), outline=(0,0,0), width=3)
    if kind=="cool":
        d.rectangle((16,26,34,36), fill=(0,0,0)); d.rectangle((38,26,56,36), fill=(0,0,0))
        d.line([(16,28),(36,28)], fill=(0,0,0), width=3)
    elif kind=="dead":
        for cx in (26,46):
            d.line([(cx-5,24),(cx+5,34)], fill=(0,0,0), width=3)
            d.line([(cx+5,24),(cx-5,34)], fill=(0,0,0), width=3)
    elif kind=="ooh":
        d.ellipse((22,24,30,34), fill=(0,0,0)); d.ellipse((42,24,50,34), fill=(0,0,0))
        d.ellipse((31,42,41,54), outline=(0,0,0), width=3)
    else:
        d.ellipse((22,24,30,34), fill=(0,0,0)); d.ellipse((42,24,50,34), fill=(0,0,0))
    if kind in ("smile","cool"):
        d.arc((22,34,50,58), start=15, end=165, fill=(0,0,0), width=3)
    elif kind=="dead":
        d.arc((22,44,50,66), start=195, end=345, fill=(0,0,0), width=3)
    return img
for k in ("smile","ooh","dead","cool"): save(face(k), f"face_{k}.png")

# --- synthesized WAVs (original) ---
def wav(name, samples, rate=22050):
    with wave.open(os.path.join(OUT,name),"wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate)
        w.writeframes(b"".join(struct.pack("<h", max(-32767,min(32767,int(s*30000)))) for s in samples))

def tone(freq, dur, rate=22050, vol=0.6, decay=True):
    return [vol*math.sin(2*math.pi*freq*i/rate)*(1-i/(rate*dur) if decay else 1)
            for i in range(int(rate*dur))]

wav("click.wav", tone(1200,0.05,vol=0.35))
wav("flag.wav", tone(700,0.07)+tone(1050,0.07))
wav("win.wav", sum((tone(f,0.16) for f in (523,659,784,1047)), []))
import random
random.seed(1990)
boom=[]
for i in range(int(22050*0.7)):
    t=i/22050
    boom.append((random.uniform(-1,1)*0.8+0.6*math.sin(2*math.pi*55*t))*math.exp(-4*t))
wav("explode.wav", boom)
print("assets written to", OUT, sorted(os.listdir(OUT)))
