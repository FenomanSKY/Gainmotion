# [Modified by Gemini - 2026-12-04] Packaged for Gainmotion Skill #05 (social-ui-edit)
"""Raster materials and reusable UI symbols. Display geometry and camera choreography live in scenes.py."""
import math
import cv2
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

from graphics import font, gl
from media import Clip, VIDEO_EXTENSIONS


def icon(name):
    size=96
    im=Image.new("RGBA",(size,size))
    d=ImageDraw.Draw(im)
    def line(points,width=6):
        d.line(points,fill="white",width=width,joint="curve")
    def ring(rect,width=6):
        d.ellipse(rect,outline="white",width=width)
    if name=="heart":
        points=[]
        for t in np.linspace(0,2*math.pi,130):
            points.append((48+2.48*16*math.sin(t)**3,43-2.45*(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))))
        d.polygon(points,fill="white")
    elif name in ("chat","updates"):
        d.rounded_rectangle((12,17,83,67),radius=21,outline="white",width=6)
        line([(25,65),(23,80),(43,68)],6)
        if name=="updates":
            for x in (31,47,63):d.ellipse((x-3,40,x+3,46),fill="white")
    elif name=="camera":
        d.rounded_rectangle((11,27,85,78),10,outline="white",width=6)
        line([(27,27),(34,17),(58,17),(66,27)])
        ring((35,39,62,66))
    elif name=="music":
        line([(34,63),(34,26),(75,16),(75,57)],7)
        line([(35,36),(75,26)],5)
        d.ellipse((14,59,37,75),fill="white");d.ellipse((55,53,77,69),fill="white")
    elif name=="send":
        line([(9,31),(85,13),(66,83),(45,59),(30,73),(32,50),(84,14)],5)
        line([(9,31),(32,50)],5)
    elif name=="bookmark":line([(25,12),(70,12),(70,83),(48,65),(25,83),(25,12)])
    elif name=="repeat":
        line([(14,48),(26,33),(26,59),(74,59),(82,53)])
        line([(82,45),(70,59),(70,32),(24,32),(16,40)])
    elif name=="mic":
        d.rounded_rectangle((34,8,61,60),14,outline="white",width=6)
        d.arc((22,25,74,71),0,180,fill="white",width=6)
        line([(48,69),(48,86)]);line([(35,85),(61,85)])
    elif name=="plus":line([(15,48),(81,48)]);line([(48,15),(48,81)])
    elif name=="x":line([(25,24),(71,70)]);line([(71,24),(25,70)])
    elif name=="back":line([(62,15),(29,48),(62,81)],9)
    elif name=="next":line([(32,18),(62,48),(32,78)],7)
    elif name=="more":
        for x in (17,48,79):d.ellipse((x-6,42,x+6,54),fill="white")
    elif name=="phone":line([(25,14),(14,24),(20,42),(33,59),(52,73),(70,80),(83,67),(65,53),(54,63),(41,54),(31,40),(40,30),(25,14)],7)
    elif name=="people":
        ring((28,10,56,39));ring((59,19,79,39),4)
        d.arc((12,43,68,94),180,360,fill="white",width=7)
        d.arc((54,47,87,78),225,360,fill="white",width=5)
    elif name=="tools":
        d.rounded_rectangle((12,31,84,79),9,outline="white",width=6)
        d.rounded_rectangle((33,17,62,36),7,outline="white",width=6)
        line([(15,49),(81,49)],4)
    elif name=="pen":line([(20,72),(25,55),(67,12),(82,26),(40,68),(20,72)],6)
    elif name=="cursor":
        d.polygon([(18,9),(74,54),(50,56),(64,83),(49,89),(36,61),(20,78)],fill="#141519",outline="white",width=4)
    else:
        raise ValueError(f"Unknown icon {name}")
    return im


def bubble(text, fill, ink, side, size, maxwidth):
    scale=3
    ft=font("ui",int(size*scale))
    bbox=ft.getbbox(text or " ")
    tx=min(1.,(maxwidth-32)*scale/max(1,bbox[2]-bbox[0]))
    label=Image.new("RGBA",(max(1,bbox[2]-bbox[0]+4),max(1,bbox[3]-bbox[1]+4)))
    ImageDraw.Draw(label).text((2-bbox[0],2-bbox[1]),text,font=ft,fill=ink)
    if tx<1:label=label.resize((max(1,round(label.width*tx)),max(1,round(label.height*tx))),Image.Resampling.LANCZOS)
    w=round(label.width+size*1.50*scale);h=round(size*1.93*scale)
    radius=int(h*.47);im=Image.new("RGBA",(w+20,h+12));d=ImageDraw.Draw(im)
    d.rounded_rectangle((7,1,w+8,h-1),radius,fill=fill)
    tail=[(w-39,h-26),(w+5,h-39),(w+5,h-23),(w+9,h-10),(w+18,h-3),(w+4,h-3),(w-14,h-7)]
    if side=="left":tail=[(im.width-x,y) for x,y in tail]
    d.polygon(tail,fill=fill)
    im.alpha_composite(label,((im.width-label.width)//2,(h-label.height)//2-1))
    return im


def compact_disc(label, credit):
    # Optical grooves, brushed aluminium, diffraction lobes and molded clear hub.
    n=1100
    y,x=np.mgrid[-1:1:complex(n),-1:1:complex(n)].astype(np.float32)
    r=np.hypot(x,y);a=np.arctan2(y,x)
    sheen=np.cos(a*2-.57)*.5+.5
    rainbow=(np.maximum(0,np.cos(2*a+1.42))**4)*(.26+.37*sheen)
    base=168+48*sheen+24*(1-r)+4*np.sin(650*r)+1.8*np.sin(1040*r)
    rgb=np.stack([base+rainbow*76*np.sin(2.5*a+6*r+q)+j for q,j in [(0,10),(2,3),(4,-7)]],axis=-1)
    for radius,thick,level in [(.992,.006,-72),(.976,.002,36),(.915,.0018,20),(.306,.007,-74),(.284,.006,28),(.247,.009,-77),(.232,.004,45),(.135,.006,-70),(.115,.005,25)]:
        rgb+=np.exp(-((r-radius)/thick)**2)[:,:,None]*level
    hub=r<.23
    rgb[hub]=np.stack([128+65*sheen,135+55*sheen,140+56*sheen],axis=-1)[hub]
    for radius,thick,level in [(.23,.009,-91),(.214,.008,36),(.164,.006,48),(.135,.008,-67)]:
        rgb+=np.exp(-((r-radius)/thick)**2)[:,:,None]*level
    im=Image.fromarray(np.uint8(np.clip(rgb,0,255))).convert("RGBA")
    d=ImageDraw.Draw(im)
    def type_at(x,y,txt,role,pt,fill):
        d.text((x,y),txt,font=font(role,pt),fill=fill,anchor="mm",
               stroke_width=2 if role=="marker" else 0,stroke_fill=fill)
    type_at(550,144,"COMPACT DISC","bold",24,"#37383B")
    type_at(556,199,"Recordable","italic",49,"#303034")
    type_at(230,532,"CD-R","serif",54,"#27272B")
    type_at(870,530,"700 MB","serif",44,"#252529")
    type_at(862,566,"80 MIN  /  52×","mono",17,"#29292B")
    d.line((100,577,330,577),fill="#6f6966",width=2)
    d.line((769,585,985,585),fill="#6f6966",width=2)
    words=label.upper().split()
    lines=[];current=""
    for word in words:
        test=(current+" "+word).strip()
        if current and len(test)>12:
            lines.append(current);current=word
        else:current=test
    if current:lines.append(current)
    for i,line in enumerate(lines[:3]):
        face=font("marker",128)
        box=face.getbbox(line,stroke_width=2)
        mark=Image.new("RGBA",(box[2]-box[0]+8,box[3]-box[1]+8))
        ImageDraw.Draw(mark).text((4-box[0],4-box[1]),line,font=face,fill="#17171B",stroke_width=2,stroke_fill="#17171B")
        mark.thumbnail((463,86 if len(lines)<3 else 69),Image.Resampling.LANCZOS)
        im.alpha_composite(mark,((n-mark.width)//2,744+i*(94 if len(lines)<3 else 75)))
    type_at(549,992,credit.upper(),"mono",16,"#414144")
    alpha=Image.fromarray(np.uint8(np.clip((1-r)*550,0,1)*255))
    im.putalpha(alpha)
    return im


def checker():
    y,x=np.indices((160,160))
    g=np.uint8(162+22*((x//20+y//20)%2))
    return Image.fromarray(g).convert("RGB")


class Art:
    def __init__(self,c,project):
        self.c=c;self.project=project
        self.focal={}
        self.clips = {}
        self.uploaded = {}
        self.elapsed = 0
        for ident,asset in project["photos"].items():
            self.focal[ident]=asset.get("focus",[.5,.35])
            if asset["path"].suffix.lower() in VIDEO_EXTENSIONS:
                path = asset["path"]
                if path not in self.clips:
                    self.clips[path] = Clip(path)
                for mode in ("photo", "blur"):
                    iw,ih=self.clips[path].size
                    size=(iw,ih) if mode=="photo" else (max(1,round(192*iw/max(iw,ih))),max(1,round(192*ih/max(iw,ih))))
                    tex = c.ctx.texture(size, 3)
                    tex.filter = gl.LINEAR, gl.LINEAR
                    tex.repeat_x = tex.repeat_y = False
                    c.assets[mode,ident] = (tex, *size)
                continue
            with Image.open(asset["path"]) as file:
                photo=ImageOps.exif_transpose(file).convert("RGB")
            photo.thumbnail((1900,2100),Image.Resampling.LANCZOS)
            c.add(("photo",ident),photo)
            # A defocused extension from the same negative is available for dark stages.
            blurred=photo.copy();blurred.thumbnail((220,240))
            radius=3.2 if project.get("choreography")=="manual" else 12
            c.add(("blur",ident),blurred.filter(ImageFilter.GaussianBlur(radius)))
            if asset.get("cutout"):
                with Image.open(asset["cutout"]) as src:
                    rgba=ImageOps.exif_transpose(src).convert("RGBA")
                    if rgba.size!=photo.size:
                        rgba=rgba.resize(photo.size,Image.Resampling.LANCZOS)
                    c.add(("cutout",ident),rgba)
        c.add("checker",checker())
        if project.get("choreography") == "manual":
            yy,xx=np.mgrid[-1:1:180j,-1:1:240j]
            glow=np.exp(-4*(xx**2+yy**2))
            for key,rgb in (("sky_glow",(134,202,245)),("lens_glow",(255,247,232))):
                layer=np.empty((180,240,4),np.uint8)
                layer[:,:,:3]=rgb
                layer[:,:,3]=np.uint8(225*glow)
                c.add(key,Image.fromarray(layer))
            light=1-.17*(xx**2+yy**2)/2
            c.add("desk_light",Image.fromarray(np.uint8(light[:,:,None]*np.array([237,233,226]))))
        if project.get("design") == "ref4-film":
            yy,xx=np.mgrid[-1:1:256j,-1:1:384j]
            for key,rgb in [("amber_haze",(255,163,74)),("indigo_haze",(78,55,150))]:
                arr=np.empty((*xx.shape,4),np.uint8)
                arr[:,:,:3]=rgb
                arr[:,:,3]=np.uint8(200*np.exp(-2.9*(xx*xx+yy*yy)))
                c.add(key,Image.fromarray(arr))
            lights=Image.new("RGBA",(768,576))
            draw=ImageDraw.Draw(lights)
            rng=np.random.default_rng(42)
            for i in range(28):
                x=rng.uniform(-40,620)
                y=rng.uniform(-40,610)
                r=rng.uniform(6,24)
                draw.ellipse((x-r,y-r,x+r,y+r),fill=(255,205,146,int(rng.uniform(26,95))))
            c.add("clock_bokeh",lights.filter(ImageFilter.GaussianBlur(4)))
        ramp=np.linspace(1,0,300)[None,:]*np.linspace(0,1,150)[:,None]
        shade=np.zeros((150,300,4),np.uint8)
        shade[:,:,3]=np.uint8(245*np.sqrt(ramp))
        c.add("caption_shade",Image.fromarray(shade))
        for name in ("heart","chat","camera","music","send","bookmark","repeat","mic","plus","x","back","next","more","phone","people","tools","pen","cursor","updates"):
            c.add(("icon",name),icon(name))

    def prepare(self,ident,mode="photo"):
        spec = self.project["photos"][ident]
        clip = self.clips.get(spec["path"])
        if clip is None or mode == "cutout":
            return
        indices = clip.indices(spec, self.elapsed)
        key = (mode, ident)
        if self.uploaded.get(key) != indices:
            frame = clip.sample(indices)
            if mode == "blur":
                frame = cv2.GaussianBlur(cv2.resize(frame, self.c.assets[key][1:], interpolation=cv2.INTER_AREA), (0,0), 3)
            self.c.assets[key][0].write(frame.tobytes(), alignment=1)
            self.uploaded[key] = indices

    def photo(self,ident,x,y,w,h,zoom=1,focus=None,mode="photo",**kw):
        self.prepare(ident,mode)
        key=(mode,ident);_,iw,ih=self.c.assets[key]
        grade=self.project["photos"][ident].get("warm_grade")
        if grade is not None:
            kw["warm_grade"]=grade
        factor=max(w/iw,h/ih)*zoom
        uw=w/(factor*iw);vh=h/(factor*ih)
        fx,fy=focus or self.focal[ident]
        # Focus is the desired source feature; clamp to photograph when crop permits.
        def origin(f,extent):
            return min(max(0.,f-extent/2),1.-extent) if extent<=1 else (1.-extent)/2
        self.c.draw(key,x,y,w,h,uv=(origin(fx,uw),origin(fy,vh),uw,vh),**kw)

    def icon(self,name,x,y,size,ink="white",**kw):
        self.c.draw(("icon",name),x,y,size,size,ink=ink,**kw)

    def bubble(self,txt,x,y,size,fill,ink,side="right",scale=1,maxwidth=420):
        key=("bubble",txt,size,fill,ink,side,maxwidth)
        if key not in self.c.assets:
            self.c.add(key,bubble(txt,fill,ink,side,size,maxwidth))
        _,w,h=self.c.assets[key]
        self.c.draw(key,x,y,w/3*scale,h/3*scale)
