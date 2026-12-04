# [Modified by Gemini - 2026-12-04] Parameterized photo label, badge, outro credit, and safe optional cutout/key guards for Gainmotion Skill #05 (social-ui-edit)
"""Frame-sampled Ref #4 choreography. Design geometry is 960 x 720."""
import math
from textwrap import wrap

from graphics import clamp, font, lerp, smooth
from manual import ManualScene
from scenes import BLACK, RED, WHITE


class ReferenceScene(ManualScene):
    def event(self, key):
        return self.p["motion_events"][self.s["motion"][key]]

    def motion(self, key, t, fallback=0):
        if key == "signature":
            return smooth(.28,1,self.motion("land",t))*.55 + .45*smooth(.29,.70,t-self.start)
        return self.curve_at(self.event(key),t)

    @staticmethod
    def curve_at(event,t):
        pos = max(0., min(event["end30"]-event["start30"], t*30-event["start30"]))
        lo = int(pos)
        curve = event["curve30"]
        return lerp(curve[lo], curve[min(lo+1,len(curve)-1)], pos-lo)

    def draw_sms(self,t,u,dt):
        c,a=self.c,self.a
        pan=self.motion("sms_pan",t)
        wide=self.motion("sms_reveal",t)
        c.camera(lerp(lerp(505,324,pan),480,wide),lerp(354+22*pan,360,wide),
                 lerp(1.09+.21*pan,1,wide),lerp(-.4,0,wide))
        self.plate("#EFECEE")
        c.box(480,71,1050,141,"#F4F0EF")
        c.box(480,142,1050,2,"#DDD7DB")
        c.box(87,66,99,48,"#DBD7DC",24)
        a.icon("back",62,65,27,BLACK)
        c.box(103,66,31,31,"#332D39",16)
        c.text("5",103,66,18,"bold",WHITE,"center")
        self.avatar_at(480,57,51)
        c.text(self.handle+" ›",480,107,23,"bold",BLACK,"center")
        with c.group(x=lerp(-73,0,pan),scale=lerp(.64,1,pan),pivot=(325,428)):
            c.box(329,433,439,259,"#A19DA6",24,alpha=.32)
            c.box(325,428,442,260,"#D4CFD4",24)
            a.photo(self.photo_id(0),325,428,429,249,r=19,focus=(.51,.37))
        for i,word in enumerate(self.words[:2]):
            times=self.s.get("bubble_times",[0,.1])
            age=t-(times[i] if i<len(times) else word["start"])
            if age>=0:
                k=smooth(0,.093,age)
                a.bubble(word["word"],770,262+76*i,33,"#26C35E",WHITE,scale=.73+.27*k)
        flare=math.sin(math.pi*pan)
        c.draw("sky_glow",lerp(910,280,pan),526,830,390,alpha=.83*flare)
        c.box(480,661,1050,119,"#F3EFF1")
        c.box(83,653,58,58,"#DFDADF",29)
        a.icon("plus",83,653,28,BLACK)
        c.box(523,653,763,61,"#DFDAE0",30)
        c.text("Text messages · SMS",179,653,23,"ui","#69656D")
        a.icon("mic",855,653,28,"#736C78")

    def draw_clock(self,t,u,dt):
        c,a=self.c,self.a
        minutes=self.s.get("minutes",["02","03","04","05"])
        second=len(minutes)==1
        hero=self.photo_id(0)
        push=smooth(0,1,u)
        c.camera(480+8*push,360-4*push,1.018+.041*push,-.80+.68*push)
        a.photo(hero,480,360,1230,895,mode="blur",zoom=2.6,focus=(.19,.21))
        c.box(480,360,1400,960,"#34203D",alpha=.40)
        c.draw("amber_haze",185+18*push,191,890,900,alpha=.85)
        c.draw("indigo_haze",160,631,980,640,alpha=.82)
        c.draw("clock_bokeh",425+16*push,350-8*push,1040,795,alpha=.75)
        bounds=(698,506,810,1080)
        a.photo(hero,*bounds,feather=.245,contrast=1.09)
        tick_idx=min(len(minutes)-1,sum(t*30>=i for i in (57,76,99)))
        for y,txt in [(185,self.s.get("hours","23")),(451, minutes[0] if second else minutes[tick_idx])]:
            c.text(txt,407,y+4,350,"clock","#4E394E","center",glass=True,alpha=.9)
            c.text(txt,403,y,350,"clock","#FFF3DA","center",glass=True)
        if ("cutout",hero) in c.assets:
            a.photo(hero,*bounds,mode="cutout",feather=.245,contrast=1.09)
        inset=3 if second else sum(t*30>=i for i in (57,76,99))
        px=166+7*push;py=333+12*push
        with c.group(angle=-5.5+3.8*push,pivot=(px,py)):
            c.box(px+5,py+8,252,166,"#201725",15,alpha=.63)
            c.box(px,py,252,166,"#F3DDBD",14)
            a.photo(self.photo_id(inset+1),px,py,244,158,r=11)
            c.box(px,py-78,202,1.7,WHITE,alpha=.75)
        c.box(186,570,320,166,"#140F1B",18,alpha=.73)
        c.box(64,514,49,22,"#D83D59",6)
        c.text("LIVE",64,514,14,"bold",WHITE,"center")
        c.text(self.live(t) or "On air",101,514,18,"bold","#FFF0D3",maxw=222)
        a.icon("music",52,548,18)
        c.text(self.title+" · "+self.artist,71,548,16,"ui",WHITE,maxw=255)
        self.avatar_at(56,586,25)
        c.text(self.s.get("comment","Hello @"+self.handle),79,586,17,"bold",WHITE,maxw=237)
        c.text(self.s.get("activity","Someone and 244 others commented"),42,623,14,"ui","#DDD3DF",maxw=284)

    def draw_disc(self,t,u,dt):
        c,a=self.c,self.a
        right=self.motion("lyrics",t);left=self.motion("artist",t);center=self.motion("circle",t)
        pan_lyrics=self.event("lyrics")["travel720_px"]*960/720
        pan_artist=self.event("artist")["travel720_px"]*960/720
        dx=(-pan_lyrics*right+pan_artist*left)*(1-center)
        zoom=.96+.23*right*(1-center)
        roll=(-1.8*right+3.1*left)*(1-center)
        cinema=bool(self.p.get("cinema_bars"))
        diameter=618
        if cinema:
            # Keep the whole disc within the 848px aperture while tracking both desk panels.
            travel=min(pan_lyrics,164)
            dx=(-travel*right+(travel+170)*left)*(1-center)
            zoom=.96+.07*right*(1-center)
            diameter=524
        disc_zoom=zoom
        exit_event=self.s.get("disc_exit_event")
        if cinema and t>=self.end and exit_event and exit_event in self.p.get("motion_events",{}):
            punch=self.curve_at(self.p["motion_events"][exit_event],t)
            disc_zoom*=1+.48*punch
        c.camera(480-dx,360,disc_zoom,roll)
        self.plate("#DFD6CA")
        c.draw("desk_light",480,360,1930,1140)
        c.draw("amber_haze",380,320,1350,800,alpha=.25)
        iris=self.motion("iris",t)
        spin=self.s.get("spin_deg_s",-118.97)
        angle=92+self.event("iris").get("rotation_deg",-278.0)*(iris-1)+spin*max(0,dt-self.s.get("transition_sec",0))
        c.box(484,365 if cinema else 367,diameter,diameter,"#725A55",diameter/2,alpha=.32)
        c.draw(self.disc,480,360,diameter,diameter,angle=angle)
        a.photo(self.photo_id(1),480,360,71,71,r=36,angle=angle,gray=.94)
        lyrics_x=-94*(1-center)-38*center
        artist_x=52*center
        lyrics_alpha=max(right*(1-left),center)
        if cinema:
            # The camera tracks the disc. The side panels ease independently into
            # readable positions at the aperture edges, including the circular reply.
            c.camera()
            lyrics_x=lerp(-112,-63,center)+20*(1-right)
            artist_x=lerp(33,10,center)-14*(1-left)
            disc_right=480+dx*zoom+diameter*zoom/2
            lyrics_alpha*=smooth(2,16,820+lyrics_x-disc_right)
        with c.group(x=lyrics_x,scale=1-.21*center,pivot=(818,360),alpha=lyrics_alpha):
            c.text("Lyrics",820,181,52,"bold",RED)
            c.box(916,223,186,1.5,"#79625A")
            self.lines_at(self.line.get("text",""),822,257,22,17,193,BLACK,"bold",27)
            self.lines_at(self.meta.get("meaning",""),822,410,14,25,183,"#574D50",spacing=17)
            c.text("01  /  "+self.title,822,527,12,"mono",RED,maxw=178)
        with c.group(x=artist_x,scale=1-.16*center,pivot=(24,360),alpha=left):
            c.text(self.s.get("photo_label","photo.jpg"),24,201,16,"mono",BLACK)
            c.box(106,295,171,161,"#4D4145",4)
            a.photo(self.photo_id(1),106,294,164,152,r=2)
            a.icon("cursor",166,342,35)
            c.text("23x23px",106,390,15,"mono",BLACK,"center")
            c.text("artist-",25,448,43,"bold",RED)
            c.text(self.handle,25,494,31,"bold",BLACK,maxw=204)
            self.lines_at(self.meta.get("bio",""),25,536,13,28,187,"#53484B",spacing=16)
        origin=self.s.get("media_origin",self.start+self.duration*.72)
        if left>.04 and center<.75 and not cinema:
            a.bubble(self.s.get("sent",self.title),300,385,22,"#315CC3",WHITE,scale=left)
        if cinema:
            with c.group(alpha=1-smooth(-.05,.035,t-origin)):
                a.bubble(self.s.get("sent",self.title),300,385,22,"#315CC3",WHITE,scale=left)
            c.camera(480-dx,360,disc_zoom,roll)
        visible=t>=origin
        if visible:
            diam=lerp(445,409,center) if cinema else lerp(525,478,center)
            reveal=smooth(0,.067,t-origin)
            c.box(480,360,diam+9,diam+9,"#CDBCA9",(diam+9)/2,alpha=reveal)
            a.photo(self.photo_id(0),480,360,diam,diam,r=diam/2,contrast=1.055,
                    zoom=lerp(1.58,1.02,center),alpha=reveal)
            a.bubble(self.s.get("reply",self.name),635 if cinema else 706,422,22,"#FAF3E9",BLACK,"left",scale=.72+.28*center)

    def draw_portrait(self,t,u,dt):
        self.a.photo(self.photo_id(0),480,360,960,720,zoom=1.028+.024*smooth(0,1,u),
                     contrast=1.065,vignette=.12)

    def status_card(self,index,u):
        t=self.start+u*self.duration
        travel=self.event("track")["travel720_px"]*960/720
        return 114+200*index-travel*self.motion("track",t),330,186,266

    def draw_status(self,t,u,dt):
        super().draw_status(t,u,dt)
        c=self.c
        for j,ident in enumerate(self.s.get("following_cards",[]),len(self.photos)+1):
            x,y,w,h=self.status_card(j,u)
            self.a.photo(ident,x,y,w,h,r=17)
            self.avatar_at(x-58,y-93,37,self.s.get("ring_color","#59B4F1"),ident)
        c.box(850,516,101,31,"#29393E",16)
        c.text("Explore",850,516,16,"bold","#E4ECEC","center")
        c.text(self.meta.get("status_time","11.50"),856,559,17,"bold","#8EC8FF","center")
        c.box(855,597,29,29,"#247DC1",15)
        c.text("5",855,597,16,"bold",WHITE,"center")
        c.box(696,645,32,17,"#419CD1",8)
        c.text("344",696,645,11,"bold","#101E2A","center")
        c.box(858,651,73,58,"#182126",9)
        self.avatar_at(858,649,25,"#65ADE4")
        c.text("You",858,687,14,"ui","#BECED5","center")

    def library_scale(self,t,k,default):
        first=self.motion("tile1",t);second=self.motion("tile2",t)
        growth=self.event("grid")["travel720_px"]/(480*.75)
        return .12+growth*k-.067*first-.03*second

    def draw_library(self,t,u,dt):
        if "reel_starts30" in self.s:
            self.draw_reel_library(t,dt)
            return
        super().draw_library(t,u,dt)
        c=self.c
        k=self.motion("grid",t)
        with c.group(scale=self.library_scale(t,k,1),pivot=(480,360)):
            for key,index in [("tile1",4),("tile2",7)]:
                p=self.motion(key,t)
                if 0<p<1:
                    x=320+(index%3)*160;y=222+(index//3)*135
                    light=.62*math.sin(math.pi*p)
                    c.box(x,y,158,132,"#FFF0C1",3,alpha=light*.35)
                    for dy in (-65,65):
                        c.box(x,y+dy,158,3,"#FFE8A3",alpha=light)
                    for dx in (-78,78):
                        c.box(x+dx,y,3,130,"#FFE8A3",alpha=light)

    def draw_reel_library(self,t,dt):
        c,a=self.c,self.a
        bg=self.s.get("backdrop",self.photo_id(0))
        mix=smooth(0,.15,dt)
        a.photo(bg,480,360,960,720)
        a.photo(bg,480,360,960,720,mode="blur",alpha=mix)
        c.box(480,360,960,720,"#151315",alpha=.76*mix)
        z=.12+self.event("grid")["travel720_px"]/360*self.motion("grid",t)
        with c.group(scale=z,pivot=(480,360),alpha=smooth(0,.07,dt)):
            c.text("Library",240,83,36,"bold",WHITE)
            c.text(self.meta.get("date",""),241,117,15,"ui","#E8E6E5")
            c.box(674,92,88,32,"#555256",16)
            c.text("Select",674,92,16,"ui",WHITE,"center")
            # One screen-space scissor for the grid's 3x3 viewport. GL row zero
            # maps to design y=0 in this readback compositor.
            w,h=c.targets[0].size
            y0=round((360+(143-360)*z)*h/720)
            y1=round((360+(620-360)*z)*h/720)
            c.ctx.scissor=(0,y0,w,max(1,y1-y0))
            try:
                up,down=(clamp((t*30-start)/6) for start in self.s["reel_starts30"])
                def ease_out_expo(p):
                    return (1-2**(-10*p))/(1-2**-10)
                offsets=(160*ease_out_expo(down),0,-160*ease_out_expo(up))
                for col,offset in enumerate(offsets):
                    for row in range(-1 if col==0 else 0,4 if col==2 else 3):
                        idx=10 if row==-1 else 9 if row==3 else row*3+col
                        a.photo(self.photo_id(idx),320+col*160,221.5+row*160+offset,157,157,r=2)
            finally:
                c.ctx.scissor=None
            # Keep line breaks and glyph positions fixed while the two measured
            # beat curves carry the paragraph through its staged word reveal.
            denom=max(1e-4,self.duration-.43)
            progress=(.80*clamp((dt-.18)/denom)+
                      .10*self.motion("tile1",t)+.10*self.motion("tile2",t))
            meaning=self.meta.get("meaning","")
            cursor=progress*(len(meaning.split())+1)
            ft=font("ui",30)
            for line_index,line in enumerate(wrap(meaning,64)):
                x=240
                for word in line.split():
                    c.text(word,x,642+19*line_index,15,"ui","#F5F3F0",alpha=clamp(cursor))
                    x+=ft.getlength(word+" ")/2
                    cursor-=1

    def draw_editorial(self,t,u,dt):
        c,a=self.c,self.a
        mono=bool(self.s.get("monochrome"))
        end=self.motion("closing",t) if mono else 0
        erase=self.motion("credit_exit",t) if mono else 0
        a.photo(self.photo_id(0),480,360,960,720,zoom=1.035+.047*smooth(0,1,u),
                gray=float(mono),contrast=1.12 if mono else 1.065,vignette=.41 if mono else .19,
                ink="#EBEBEB" if mono else WHITE)
        fx=755+28*math.sin(dt*1.33)
        c.draw("lens_glow",fx,169,336,284,alpha=.28 if mono else .24)
        c.draw("lens_glow",fx,169,62,58,alpha=.59)
        c.draw("lens_glow",410,444,28,25,alpha=.27)
        c.draw("caption_shade",303,605,620,242,alpha=.99)
        c.box(85,533,64,29,"#F1EBE3",3)
        badge=self.meta.get("badge") or (self.artist.split()[-1].upper()[:8] if self.artist else "MUSIC")
        c.text(badge,85,533,13,"bold","#2F2733","center",maxw=56)
        c.text(self.artist,52,578,24,"bold",WHITE)
        c.text(self.s.get("closing_title",self.title),50,618,46,"italic" if mono else "serif",WHITE)
        subtitle=self.meta.get("session_label","portrait session")
        c.text(self.name+"  ·  "+subtitle,52,672,16,"ui","#F2E9E3")
        if mono and end>0:
            credit=self.meta.get("outro_credit",f"{self.name.upper()}    /    {self.title.upper()}")
            c.text(credit,906,668,14,"mono","#F3EDE6","right",
                   maxw=408,alpha=.96*end*(1-.85*erase),wipe=max(.001,end*(1-erase)))
