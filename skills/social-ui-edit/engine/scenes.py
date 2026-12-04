# [Modified by Gemini - 2026-12-04] Packaged for Gainmotion Skill #05 (social-ui-edit)
"""Choreography for ten social/photo materials. Time is continuous, cue decisions are frame-locked."""
import math
from textwrap import wrap

from art import Art, compact_disc
from graphics import clamp, lerp, smooth, spring

PI=math.pi
sin,cos=math.sin,math.cos
BLACK="#191A1D"
WHITE="#FFFFFF"
RED="#BA2331"


class Scene:
    def __init__(self,canvas,art,project,spec):
        self.c=canvas;self.a=art;self.p=project;self.s=spec
        self.meta=project["identity"]
        self.title=project["title"];self.artist=project["artist"]
        self.handle=self.meta["handle"];self.name=self.meta["name"]
        self.avatar=self.meta.get("avatar",next(iter(project["photos"])))
        self.photos=spec.get("photos",list(project["photos"]))
        self.start=spec["start"];self.end=spec["end"];self.duration=self.end-self.start
        self.line=project["line_map"].get(spec.get("line"),{})
        if not self.line:
            self.line={"words":[w for w in project["words"] if self.start<=w["start"]<self.end]}
        self.words=self.line.get("words",[])
        self.disc=("disc",spec.get("label",""),self.handle)
        if spec["type"]=="disc" and self.disc not in canvas.assets:
            canvas.add(self.disc,compact_disc(spec.get("label",self.title),self.handle))
        self.paint=getattr(self,"draw_"+spec["type"])

    def photo_id(self,i):
        return self.photos[i%len(self.photos)]

    def live(self,t,skip=0):
        return " ".join(w["word"] for w in self.words[skip:] if w["start"]<=t+.000001)

    def plate(self,color):
        self.c.box(480,360,3400,3000,color)

    def cam(self,t,zoom=1,dx=0,dy=0,roll=0,energy=1):
        phase=t-self.start
        self.c.camera(480+dx+energy*9*sin(phase*2.7),360+dy+energy*7*sin(phase*2.1+.5),
                      zoom+energy*(.012*sin(phase*4.0)+.012*self.p["amplitude"](t)),
                      roll+energy*.87*sin(phase*2.72-.76))

    def avatar_at(self,x,y,size,ring=None,ident=None):
        if ring:self.c.box(x,y,size+5,size+5,ring,(size+5)/2)
        self.a.photo(ident or self.avatar,x,y,size,size,r=size/2)

    def lines_at(self,txt,x,y,size,limit,width,ink,role="ui",spacing=None):
        for i,row in enumerate(wrap(txt,width=limit,break_long_words=True)[:4]):
            self.c.text(row,x,y+i*(spacing or size*1.3),size,role,ink,maxw=width)

    def draw_sms(self,t,u,dt):
        c,a=self.c,self.a
        exit_p=smooth(.88,1,u)
        phase=smooth(.13,.73,u)
        # Move from the outgoing bubble to the attachment, then reveal the whole header.
        camx=lerp(722,477,phase)-93*sin(PI*smooth(.18,.81,u))
        camy=lerp(294,359,phase)+65*sin(PI*smooth(.17,.83,u))
        c.camera(camx,camy,lerp(2.06,.95,phase)+.019*sin(9*u),lerp(-3.8,0,phase)+1.3*sin(u*8))
        with c.group(-1290*exit_p,-390*exit_p,1-.16*exit_p,-19*exit_p,(480,360)):
            c.box(480,359,1012,770,WHITE,56)
            c.box(480,74,1008,141,"#F9F9FB",32)
            c.box(480,145,994,1.4,"#E7E7EC")
            c.box(84,65,99,47,"#EEEEF1",23)
            a.icon("back",62,65,26,"#18191C");c.box(95,65,29,29,"#232429",15)
            c.text("5",95,65,18,"bold",WHITE,"center")
            self.avatar_at(480,50,59)
            reveal_header=smooth(.43,.66,u)
            c.text(self.handle,478,106,22,"bold",align="center",maxw=240,alpha=reveal_header)
            a.icon("next",486+min(117,len(self.handle)*6.4),106,16,"#686970")
            c.box(480,183,224,29,"#F4F4F6",15)
            c.text(self.meta.get("sms_stamp","iMessage  ·  Today"),480,183,14,"ui","#75757D","center",maxw=206,alpha=reveal_header)
            for i,w in enumerate(self.words[:3]):
                age=t-w["start"]
                k=spring(age,19)
                # Leave a green bubble beneath the first typed word while the clip opens.
                if i==0 and age<0:
                    a.bubble("•••",754,261,34,"#34C759",WHITE)
                elif age>=0:
                    with c.group(scale=.72+.28*k,pivot=(865,275+i*68)):
                        a.bubble(w["word"].strip(","),754,261+i*68,34,"#34C759",WHITE)
            f=spring(max(0,u-.32),13)
            if f>.01:
                with c.group(scale=.56+.44*f,pivot=(97,552)):
                    a.bubble(" ",126,547,29,"#E5E5EA","#343439","left")
                    c.box(307,436,447,252,"#E5E5EA",28)
                    a.photo(self.photo_id(0),307,436,439,244,r=24,zoom=1.02+.05*u)
            c.box(480,652,989,118,"#FAFAFB",22)
            c.box(110,648,59,59,"#E8E8ED",30);a.icon("plus",110,648,27,"#33343B")
            c.box(521,648,728,58,"#E0E0E5",30)
            c.box(521,648,724,54,WHITE,28)
            c.text("Text messages · SMS",183,647,24,"ui","#8C8C93",alpha=reveal_header)
            a.icon("mic",844,648,30,"#797A81")
            c.box(480,705,145,6,"#25262A",3)

    def draw_clock(self,t,u,dt):
        c,a=self.c,self.a
        ident=self.photo_id(0);pip=self.photo_id(1)
        anticipation=smooth(.935,1,u)
        self.cam(t,1.035+.065*u+.078*anticipation,dx=-10+18*u,dy=-4,roll=-1.6+2.8*u-16*anticipation)
        # Extend the bokeh at the side of the photograph; subject and matte have identical UVs.
        a.prepare(ident)
        c.draw(("photo",ident),480,360,1370,980,uv=(.003,.002,.24,.20))
        c.box(480,360,1370,960,"#1D1534",alpha=.13)
        pw,ph=705,967;cx,cy=658,435
        a.photo(ident,cx,cy,pw,ph,feather=.15)
        count=sum(w["start"]<=t for w in self.words)
        if len(self.words)>=4:
            tick=min(3,max(0,count-1))
        else:tick=min(3,int(clamp(u)*4))
        beats=self.s.get("minutes",["02","03","04","05"])
        digit=str(beats[min(len(beats)-1,tick)])
        clock_x=388+10*sin(dt*1.8)
        for y,txt in [(185,self.s.get("hours","23")),(442,digit)]:
            # The bevel carries a second reflection displaced down and right.
            c.text(txt,clock_x+4,y+4,344,"clock","#858194","center",glass=True,alpha=.72)
            c.text(txt,clock_x,y,344,"clock",WHITE,"center",glass=True)
        if ("cutout",ident) in c.assets:
            a.photo(ident,cx,cy,pw,ph,mode="cutout",feather=.15)
        ang=-9+4.4*sin(dt*2.8); card_x=176+14*sin(dt*2.6); card_y=385+14*cos(dt*2.2)
        with c.group(angle=ang,pivot=(card_x,card_y)):
            c.box(card_x+4,card_y+7,232,169,"#171325",16,alpha=.38)
            c.box(card_x,card_y,232,169,"#F2F0F4",16)
            a.photo(pip,card_x,card_y,222,159,r=12)
        c.box(222,599,350,153,"#151421",21,alpha=.58)
        c.box(99,543,60,21,"#E94A62",6)
        c.text("LIVE",99,543,13,"bold",WHITE,"center")
        c.text(self.live(t) or self.name,137,544,19,"bold",WHITE,maxw=240)
        a.icon("music",72,577,17)
        c.text(self.handle+"  ·  "+self.title+" - "+self.artist,87,577,15,"ui",WHITE,maxw=292)
        self.avatar_at(79,611,29)
        c.text(self.s.get("comment","Hello @"+self.handle),103,611,17,"bold",WHITE,maxw=277)
        c.text(self.s.get("activity","Others commented"),64,644,15,"ui","#E5E1E9",maxw=320)

    def draw_disc(self,t,u,dt):
        c,a=self.c,self.a
        right=smooth(.19,.34,u)*(1-smooth(.41,.55,u))
        left=smooth(.43,.57,u)*(1-smooth(.72,.87,u))
        portr=smooth(.71,.83,u)
        entry=1-smooth(0,.17,u)
        self.cam(t,.86+.21*right+.16*left+.045*portr+.11*entry,
                 dx=309*right-337*left,dy=8*sin(u*6),roll=-3*right+2.7*left-6*entry)
        self.plate("#DBDDDC")
        # The label, hub rings and diffraction pattern are bonded to one rotating surface.
        angle=84-269*u+56*entry
        c.draw(self.disc,480,360,660,660,angle=angle)
        a.photo(self.photo_id(0),480,360,75,75,r=38,angle=angle*.5)
        if portr>.001:
            diam=lerp(77,533,portr)+28*smooth(.91,1,u)
            c.box(480,360,diam+8,diam+8,"#CCBCB0",(diam+8)/2)
            a.photo(self.photo_id(0),480,360,diam,diam,r=diam/2,zoom=1.04+.08*portr)
        with c.group(x=-45*portr,scale=1-.30*portr,pivot=(837,360),alpha=max(smooth(.33,.72,right),portr)):
            c.text("Lyrics",837,193,63,"bold",RED)
            c.box(967,245,259,2,"#555052")
            self.lines_at(self.line.get("text","") or " ".join(w["word"] for w in self.words),
                          840,279,28,18,250,BLACK,"bold",34)
            self.lines_at(self.meta.get("bio",""),842,463,15,34,238,"#484444")
            c.text("01   /   "+self.title,841,584,15,"mono",RED,maxw=245)
        # Desktop file and liner notes reside on the same physical plane as the disc.
        with c.group(x=76*portr,scale=1-.22*portr,pivot=(-55,360),alpha=max(smooth(.32,.71,left),portr)):
            c.box(40,300,198,222,"#343438",5)
            c.box(40,292,189,199,"#F5F3EF",4)
            c.text("photo.jpg", -44,209,14,"mono",BLACK)
            a.photo(self.photo_id(1),40,294,177,136,r=1)
            c.text("photo.jpg   23x23px",40,378,12,"mono",BLACK,"center")
            a.icon("cursor",108+14*sin(u*10),355+8*sin(u*5),53)
            c.text("artist-", -55,446,51,"bold",RED)
            c.text(self.handle,-55,492,44,"bold",BLACK,maxw=214)
            self.lines_at(self.meta.get("bio",""),-52,532,15,32,211,"#403D40")
        blue=self.s.get("sent",self.title);white=self.s.get("reply",self.name)
        sent_at=self.s.get("sent_at",.51);reply_at=self.s.get("reply_at",.735)
        if u>=sent_at:
            a.bubble(blue,243,369,24,"#2B7CF6",WHITE,scale=.72+.28*spring((u-sent_at)*self.duration,17),maxwidth=198)
        if u>=reply_at:
            a.bubble(white,683-163*left,434,25,"#EFEFF4",BLACK,"left",scale=.52+.48*spring((u-reply_at)*self.duration,17),maxwidth=218)
        c.camera()
        c.box(480,23,1100,50,"#101012");c.box(480,697,1100,50,"#101012")

    def draw_collage(self,t,u,dt):
        c,a=self.c,self.a
        reveal=smooth(.22,.49,u);release=smooth(.83,1,u)
        self.cam(t,1.045-.04*reveal+.075*release,dy=5*sin(7*u),roll=-1+2.2*sin(4*u))
        self.plate("#F1EFEC")
        for j in range(4):
            xi=111+j*245+(j-1.5)*44*release
            offset=(1-reveal)*(-1 if j%2 else 1)*152+21*sin(5*u+j)
            a.photo(self.photo_id(j+1),xi,354+offset,245-34*release,900,
                    zoom=1.05,angle=(j-1.5)*3.2*release)
        if u<.30:
            a.photo(self.photo_id(0),480,360,1050,805,zoom=1.08+.12*u)
        diam=lerp(1320,354,reveal)
        if u>=.30:
            cx=480+16*sin(4*u);cy=366-11*sin(5*u)
            c.box(cx+5,cy+8,diam+6,diam+6,"#1C1D21",diam/2,alpha=.35)
            a.photo(self.photo_id(1),cx,cy,diam,diam,r=diam/2,zoom=1.02+.06*u)
        if reveal>.01:
            with c.group(scale=.70+.30*reveal,pivot=(480,355)):
                text=self.live(t,self.s.get("skip_words",0)).lower()
                if text:
                    width=min(440,max(108,43+len(text)*18))
                    c.box(480,117,width,64,"#171A21",32,alpha=.87*reveal)
                    c.text(text,480,116,30,"ui",WHITE,"center",maxw=width-35,alpha=reveal)
                for j,icon in enumerate(("music","chat","camera")):
                    x=394+86*j
                    c.box(x,610,66,66,"#F5F5F7",33,alpha=.55*reveal)
                    c.box(x,610,63,63,"#161821",32,alpha=.88*reveal)
                    a.icon(icon,x,610,33,alpha=reveal)

    def draw_feed(self,t,u,dt):
        c,a=self.c,self.a
        self.cam(t,1.015+.016*sin(u*5),dy=3*sin(u*6),energy=.65)
        self.plate("#FAFAFA")
        self.avatar_at(104,76,55)
        c.text(self.handle,147,62,25,"bold",BLACK,maxw=470)
        a.icon("music",157,94,18,BLACK)
        c.text(self.title+"  •  "+self.artist,176,94,17,"ui","#44464A",maxw=560)
        a.icon("more",851,76,36,BLACK)
        split=smooth(.40,.68,u)
        size=448;gap=12;side=348
        w=lerp(size,side,split);h=lerp(size,409,split)
        turn=-45*(1-smooth(0,.27,u))+1.7*sin(u*4)
        cx=480-(side+gap)*split/2
        with c.group(angle=turn,pivot=(480,366)):
            if split>.001:
                # Both cards grow from a shared seam; no duplicate full-size photo behind it.
                second_w=max(1,side*split)
                x=cx+w/2+gap*split+second_w/2
                a.photo(self.photo_id(1),x,365,second_w,h,r=20,zoom=1.03+.08*(1-split))
            a.photo(self.photo_id(0),cx,365,w,h,r=21,zoom=1.02+.08*u)
        c.text(self.meta.get("signature",self.name),85,635,49,"script",BLACK,maxw=237,angle=-5)
        metrics=self.s.get("counts",["7.981","22","48","291"])
        for j,(icon,anchor) in enumerate(zip(("heart","chat","repeat","send"),(366,485,583,682))):
            a.icon(icon,anchor,635,31,"#FE304B" if j==0 else BLACK)
            c.text(str(metrics[j]),anchor+22,635,21,"bold",BLACK,maxw=77)
        a.icon("bookmark",854,635,33,BLACK)
        for j in range(2):
            c.box(472+j*13,605,7,7,"#298BFC" if j==int(split>.5) else "#CCCBCD",4)

    def draw_status(self,t,u,dt):
        c,a=self.c,self.a
        self.cam(t,1.002+.01*sin(u*4),dx=5*sin(3*u),energy=.5)
        self.plate("#0B141A")
        c.text("Updates",54,73,51,"bold",WHITE)
        a.icon("camera",829,72,35,WHITE);a.icon("more",892,72,32,WHITE)
        c.text("Status",56,163,27,"bold",WHITE)
        a.icon("pen",887,163,23,"#B8D2C7")
        entries=self.s.get("status_labels",[])
        count=len(self.photos)
        lane=139;advance=smooth(.35,.88,u)*max(0,lane*(count+1)-853)
        for j in range(count+1):
            lag=.045*j;z=spring(max(0,u-lag),9)
            x=116+lane*j-advance+(1-z)*(135+j*16)
            y=322+11*sin(u*6+j*.84)+(1-z)*(140+12*j)
            angle=(1-z)*(8+j*1.5)+2.6*sin(u*5+j*.8)
            yaw=43*(1-z)+7.5*sin(u*5+j*.8)
            with c.group(angle=angle,yaw=yaw,pivot=(x,y)):
                c.box(x,y,131,224,"#25343C",17)
                if j:
                    ident=self.photo_id(j-1)
                    a.photo(ident,x,y,127,220,r=15,zoom=1.06)
                    c.box(x,y+83,126,49,"#10191E",12,alpha=.69)
                    self.avatar_at(x-37,y-78,34,"#25D366",ident)
                    label=entries[(j-1)%len(entries)] if entries else self.name
                else:
                    self.avatar_at(x,y-26,60)
                    c.box(x+22,y,28,28,"#25D366",14)
                    a.icon("plus",x+22,y,17,"#0B141A")
                    label="Create Status"
                c.text(label,x,y+84,17,"bold",WHITE,"center",maxw=116,alpha=smooth(39,76,min(x,960-x)))
        c.box(480,598,1490,242,"#0B141A")
        c.box(480,477,862,1.5,"#28353D")
        c.text("Channel",54,505,27,"bold",WHITE)
        self.avatar_at(84,572,56)
        c.text(self.handle,128,552,22,"bold",WHITE,maxw=450)
        c.text(self.live(t) or self.title,129,586,20,"ui","#B7C6CB",maxw=660)
        c.text(self.meta.get("status_time","11.50"),902,550,16,"mono","#83BCA5","right")
        c.box(480,665,1020,87,"#101C23")
        for j,(label,icon) in enumerate(zip(("Updates","Calls","Communities","Chats","Tools"),("updates","phone","people","chat","tools"))):
            x=105+j*188;ink="#84E0AC" if j==0 else "#C4CFD3"
            if j==0:c.box(x,648,61,31,"#224D3F",16)
            a.icon(icon,x,648,30,ink);c.text(label,x,684,15,"bold" if j==0 else "ui",ink,"center")

    def draw_story(self,t,u,dt):
        c,a=self.c,self.a
        slide=smooth(.36,.65,u)
        self.cam(t,1.025,roll=1.4*sin(u*4),energy=.6)
        a.photo(self.photo_id(0),480,360,1210,916,mode="blur")
        for j in range(2):
            x=480+(j-slide)*981
            a.photo(self.photo_id(j),x,360,987,806,zoom=1.015+.09*(u if j==0 else 1-u),vignette=.18)
        c.camera()
        c.box(480,62,1010,123,"#13151C",alpha=.42)
        for j in range(4):
            x=36+j*225
            c.box(x+107,27,214,4,"#F4F4F5",2,alpha=.45)
            w=214*clamp(4*u-j)
            if w>.01:c.box(x+w/2,27,w,4,WHITE,2)
        self.avatar_at(67,78,53,"#F5F2F7")
        c.text(self.handle,111,66,24,"bold",WHITE,maxw=540)
        a.icon("music",120,96,17,WHITE)
        c.text(self.title+"  •  "+self.artist,139,96,18,"ui",WHITE,maxw=565)
        a.icon("more",843,76,31);a.icon("x",909,76,30)
        lyric=self.live(t)
        if lyric:
            w=min(814,max(163,len(lyric)*13+59))
            c.box(480,643,w,65,"#11131A",32,alpha=.78)
            c.text(lyric,480,642,26,"ui",WHITE,"center",maxw=w-39)
        c.box(480,708,126,4,WHITE,2,alpha=.7)

    def draw_library(self,t,u,dt):
        c,a=self.c,self.a
        self.cam(t,1.03,roll=.85*sin(5*u),energy=.5)
        a.photo(self.photo_id(3),480,360,1250,940,mode="blur",zoom=1.2)
        c.box(480,360,1390,1000,"#07090D",alpha=.78)
        pop=spring(u,9)
        if pop>1:pop=1+(pop-1)*.51
        with c.group(x=7*sin(5*u),y=27*(1-pop),scale=.19+.81*pop+.027*sin(4*u),
                     angle=-5*(1-pop)+1.1*sin(u*4),pivot=(480,351)):
            c.text("Library",227,68,38,"bold",WHITE)
            c.text(self.meta.get("date",""),229,102,17,"ui","#EEEFF2",maxw=355)
            c.box(682,77,96,38,"#D6D8E2",19,alpha=.27)
            c.text("Select",682,77,18,"bold",WHITE,"center")
            for j in range(9):
                col,row=j%3,j//3
                stagger=spring(max(0,u-.016*(row+col)),10)
                x=315+col*168+(col-1)*(1-stagger)*45
                y=203+row*144+(row-1)*(1-stagger)*44
                a.photo(self.photo_id(j),x,y,164,140,r=4,zoom=1.025+.065*sin(u*4+j)**2)
            self.lines_at(self.meta.get("meaning",""),228,573,17,61,503,"#F4F5F5",spacing=23)

    def draw_editorial(self,t,u,dt):
        c,a=self.c,self.a
        mono=bool(self.s.get("monochrome"))
        self.cam(t,1.05+.095*(1-u),dx=-9+14*sin(3*u),dy=6*sin(4*u),roll=1.8*sin(5*u))
        c.draw("checker",480,360,1350,1000,uv=(0,0,5,4))
        w=lerp(943,720,smooth(0,.86,u));x=501+15*sin(5*u)
        a.photo(self.photo_id(0),x,360,w,818,zoom=1.02,focus=self.s.get("focus",(.5,.31)),gray=float(mono),
                contrast=1.22 if mono else 1.06,ink=WHITE if mono else "#FFF1E6",vignette=.22)
        # Small editorial imprint echoes a printed caption in the reference.
        c.camera()
        c.draw("caption_shade",253,598,511,247,alpha=.89)
        c.box(102,526,36,27,"#F2F0EC",3)
        a.icon("music",102,526,19,"#29282A")
        c.text(self.artist,133,525,21,"bold",WHITE,maxw=277)
        c.text(self.title.lower(),84,568,34,"serif",WHITE,maxw=327)
        self.lines_at(self.meta.get("editorial",self.meta.get("bio","")),85,613,15,44,327,"#ECEBED",spacing=19)

    def draw_outro(self,t,u,dt):
        c=self.c
        self.plate("#000000")
        txt=self.meta.get("copyright",self.name)
        # A modest moving text glint and push provide motion even after the wipe clears.
        x=480+9*sin(4.1*u);y=362+4*sin(4.8*u)
        width=lerp(453,523,u)
        with c.group(scale=1+.06*u,angle=-.55+u*.85,pivot=(x,y)):
            wipe=lerp(-.12,1.08,smooth(0,.89,u))
            c.text(txt,x+1,y+1,27,"ui","#A7ABBA","center",maxw=width,alpha=.35,wipe=wipe)
            c.text(txt,x,y,27,"ui",WHITE,"center",maxw=width,wipe=wipe)
