# [Modified by Gemini - 2026-12-04] Packaged for Gainmotion Skill #05 (social-ui-edit)
"""Manual preset choreography. Geometry is in design pixels and keyframes use local seconds."""
from graphics import clamp, ease_in_out, expo, lerp, smooth
from scenes import BLACK, RED, WHITE, Scene


class ManualScene(Scene):
    def motion(self, key, t, fallback):
        return fallback

    def draw_sms(self, t, u, dt):
        c, a = self.c, self.a
        pan = self.motion("sms_pan",t,ease_in_out((dt-.46)/.16, 3))
        reveal = self.motion("sms_reveal",t,expo((dt-.93)/.15))
        c.camera(lerp(lerp(552,338,pan),480,reveal), lerp(442,360,reveal), lerp(1.55,1,reveal))
        self.plate("#EBEBEE")
        c.box(480,64,968,122,"#F4F4F6")
        c.box(480,125,968,1.5,"#D3D3D9")
        a.icon("back",52,56,30,"#4F586D")
        self.avatar_at(480,43,53)
        c.text(self.handle,480,92,18,"bold",BLACK,"center")
        c.text(self.meta.get("sms_stamp","iMessage"),480,156,16,"ui","#72737A","center")
        c.box(348,422,414,254,"#D4D5D9",22)
        a.photo(self.photo_id(0),348,422,404,244,r=18)
        for i,word in enumerate(self.words[:2]):
            times = self.s.get("bubble_times", [])
            at = times[i] if i < len(times) else word["start"]-self.start
            if dt >= at:
                k = expo((dt-at)/.095)
                a.bubble(word["word"].strip(","),800,265+i*74,32,"#21BD55",WHITE,scale=.74+.26*k)
        glow = smooth(.46,.60,dt)*(1-smooth(.68,.95,dt))
        c.draw("sky_glow",858,550,650,360,alpha=.60*glow)
        c.box(480,651,962,114,"#F1F1F4")
        c.box(68,653,56,56,"#DEDFE4",28)
        a.icon("plus",68,653,27,"#35363B")
        c.box(518,653,802,57,"#DCDDE2",29)
        c.text("Text messages · SMS",lerp(276,150,pan),652,23,"ui","#72747D")
        a.icon("mic",881,652,27,"#747680")

    def draw_clock(self, t, u, dt):
        c, a = self.c, self.a
        hero = self.photo_id(0)
        c.camera(480,360,1+.045*smooth(0,1,u))
        a.photo(hero,480,360,966,726,mode="blur",zoom=1.65,focus=(.02,.39))
        c.box(480,360,970,730,"#222224",alpha=.24)
        bounds = (674,394,679,895)
        a.photo(hero,*bounds,feather=.14)
        minutes = self.s.get("minutes",["02","03","04","05"])
        tick = min(len(minutes)-1,max(0,sum(w["start"]<=t for w in self.words)-1))
        for y,txt in [(180,self.s.get("hours","23")),(451,str(minutes[tick]))]:
            c.text(txt,421,y+3,347,"clock","#8B8B88","center",glass=True,alpha=.83)
            c.text(txt,418,y,347,"clock",WHITE,"center",glass=True)
        if ("cutout",hero) in c.assets:
            a.photo(hero,*bounds,mode="cutout",feather=.14)
        c.box(174,374,249,166,"#332F32",15,alpha=.5)
        c.box(170,369,249,166,"#E3DFDB",15)
        a.photo(self.photo_id(1),170,369,241,158,r=11)
        c.draw("caption_shade",216,604,477,232,alpha=.75)
        c.box(70,554,48,21,"#CC374C",5)
        c.text("LIVE",70,554,12,"bold",WHITE,"center")
        c.text(self.live(t) or self.name,106,554,19,"bold",WHITE,maxw=277)
        a.icon("music",55,596,18)
        c.text(self.title+"  •  "+self.artist,72,596,16,"ui",WHITE,maxw=291)
        self.avatar_at(59,637,26)
        c.text(self.handle,81,635,17,"bold",WHITE,maxw=230)

    def draw_disc(self, t, u, dt):
        c, a = self.c, self.a
        right_at, left_at, live_at = self.s.get("desk_cues",[.87,1.57,2.28])
        right = expo((dt-right_at)/.23)
        left = expo((dt-left_at)/.28)
        settle = ease_in_out((dt-(live_at-.30))/.30,3)
        dx = (-276*right + 531*left)*(1-settle)
        zoom = 1 + .15*right*(1-settle)
        c.camera(480-dx,360,zoom)
        self.plate("#E2DED6")
        c.draw("desk_light",480,360,1800,1000)
        angle = -29 + 49*dt
        c.draw(self.disc,480,360,625,625,angle=angle)
        with c.group(x=-66*settle,scale=1-.21*settle,pivot=(848,360),alpha=max(right*(1-left),settle)):
            c.text("Lyrics",848,208,48,"bold",RED)
            c.box(947,248,189,2,"#66615F")
            self.lines_at(self.line.get("text",""),850,281,24,17,193,BLACK,"bold",30)
            self.lines_at(self.meta.get("bio",""),850,467,15,24,191,"#555051")
            c.text("01 / "+self.title,850,584,13,"mono",RED,maxw=187)
        with c.group(x=19*settle,scale=1-.21*settle,pivot=(7,360),alpha=left):
            c.text("portrait.jpg",7,227,15,"mono",BLACK)
            c.box(78,311,149,138,"#494340",4)
            a.photo(self.photo_id(1),78,311,140,129,r=2)
            c.text("23×23px",78,398,15,"mono",BLACK,"center")
            a.icon("cursor",140,369,36)
            c.text("artist-",8,451,39,"bold",RED)
            c.text(self.handle,8,491,32,"bold",BLACK,maxw=187)
            self.lines_at(self.meta.get("bio",""),9,531,14,24,177,"#4D4948")
        if left > .01 and dt < live_at:
            a.bubble(self.s.get("sent","wanna be"),260,370,22,"#2B73D7",WHITE,scale=left)
        if dt >= live_at:
            k = expo((dt-live_at)/.14)
            diam = lerp(105,478,k)
            c.box(480,360,diam+6,diam+6,"#C9BFB7",(diam+6)/2)
            a.photo(self.photo_id(0),480,360,diam,diam,r=diam/2)
            a.bubble(self.s.get("reply","be, yeah"),733,454,22,"#F5F3F2",BLACK,"left",scale=.78+.22*k)

    def draw_portrait(self, t, u, dt):
        self.a.photo(self.photo_id(0),480,360,960,720)

    def draw_collage(self, t, u, dt):
        c, a = self.c, self.a
        k = self.motion("strips",t,expo((dt-.045)/.225))
        strips = self.motion("strips",t,ease_in_out((dt-.065)/.20,3))
        self.plate("#F1F0EE")
        drift = 8*smooth(.25,.84,dt)
        for i in range(4):
            x = (i+.5)*244-8-drift + (i-1.5)*(1-strips)*90
            a.photo(self.photo_id(i+1),x,360,244,720,alpha=strips)
        w,h = lerp(960,342,k),lerp(720,342,k)
        radius=min(w,h)*.5*expo(dt/.095)
        a.photo(self.photo_id(0),480,360,w,h,r=radius)
        ui=smooth(.10,.26,dt)
        if ui > 0:
            lyric = self.s.get("pill",self.live(t,self.s.get("skip_words",0)).lower())
            if lyric:
                width = min(465,max(143,48+len(lyric)*17))
                c.box(480,106,width,56,"#19191B",28,alpha=.94*ui)
                c.text(lyric,480,105,28,"ui",WHITE,"center",maxw=width-32,alpha=ui)
            for j,icon in enumerate(("music","chat","camera")):
                x=389+91*j
                c.box(x,626,57,57,"#19191C",29,alpha=.93*ui)
                a.icon(icon,x,626,31,alpha=ui)

    def draw_feed(self, t, u, dt):
        c, a = self.c, self.a
        self.plate("#F2F1EF")
        self.avatar_at(100,71,50)
        c.text(self.handle,141,57,23,"bold",BLACK)
        a.icon("music",152,86,17,BLACK)
        c.text(self.title+"  •  "+self.artist,169,86,16,"ui","#44454B")
        a.icon("more",865,72,32,BLACK)
        phase=clamp((dt-self.s.get("swipe_at",.73))/.20)
        k=self.motion("carousel",t,.30*expo(phase)+.70*smooth(0,1,phase))
        w,h = lerp(452,373,k),lerp(452,426,k)
        x = 480-self.s.get("carousel_travel",191)*k
        angle = -self.s.get("land_angle",12)*(1-self.motion("land",t,expo(dt/.33)))
        with c.group(angle=angle,pivot=(480,359),yaw=self.s.get("land_yaw",0)*(1-self.motion("land",t,1))):
            if k > 0:
                second=lerp(932,671,k)
                aperture=lerp(706,858,k)
                visible=clamp((aperture-second+w/2)/w)
                a.photo(self.photo_id(1),second,359,w,h,r=18,wipe=visible,wipe_softness=.003)
            a.photo(self.photo_id(0),x,359,w,h,r=18)
        c.text(self.meta.get("signature",self.name),74,638,49,"script",BLACK,maxw=235,
               wipe=self.motion("signature",t,expo((dt-.06)/.52)))
        for icon,x,value in zip(("heart","chat","repeat","send"),(367,487,586,695),
                                self.s.get("counts",["7.981","22","48","291"])):
            a.icon(icon,x,636,29,"#EE354F" if icon=="heart" else BLACK)
            c.text(str(value),x+21,636,20,"bold",BLACK,maxw=75)
        a.icon("bookmark",869,636,29,BLACK)
        for i in range(2):
            c.box(475+12*i,601,7,7,"#3987CA" if i==int(k>.5) else "#BDBBBC",4)

    def status_card(self, index, u):
        # A single horizontal track from Create Status to the fourth portrait.
        return 131+204*index-208*smooth(0,1,u),328,190,264

    def draw_status(self, t, u, dt):
        c,a = self.c,self.a
        self.plate("#11191D")
        c.text("Updates",49,67,47,"bold",WHITE)
        a.icon("camera",831,66,31)
        a.icon("more",895,67,31)
        c.text("Status",48,151,25,"bold",WHITE)
        a.icon("pen",891,149,22,"#C3D2CE")
        labels = self.s.get("status_labels",[])
        for j in range(len(self.photos)+1):
            x,y,w,h = self.status_card(j,u)
            c.box(x,y,w,h,"#293235",17)
            if j == 0:
                self.avatar_at(x,y-17,66)
                c.box(x+26,y+8,30,30,"#64D9A1",15)
                a.icon("plus",x+26,y+8,16,BLACK)
                name="Create Status"
            else:
                ident=self.photo_id(j-1)
                a.photo(ident,x,y,w,h,r=17)
                self.avatar_at(x-58,y-93,37,self.s.get("ring_color","#70D7AB"),ident)
                c.box(x,y+101,w-4,49,"#111719",13,alpha=.59)
                name=labels[(j-1)%len(labels)] if labels else self.name
            c.text(name,x,y+100,17,"bold",WHITE,"center",maxw=w-15)
        c.box(480,485,873,1,"#3A4346")
        c.text("Channel",50,512,26,"bold",WHITE)
        self.avatar_at(74,580,46)
        c.text(self.handle,116,565,21,"bold",WHITE)
        c.text(self.live(t) or self.title,116,599,18,"ui","#C3C9C9",maxw=668)
        c.box(480,668,960,80,"#182126")
        for j,(label,icon) in enumerate(zip(("Updates","Calls","Communities","Chats","Tools"),
                                            ("updates","phone","people","chat","tools"))):
            x=102+j*189
            ink="#83E4B5" if j==0 else "#BDC8CA"
            a.icon(icon,x,650,27,ink)
            c.text(label,x,686,14,"ui",ink,"center")

    def draw_story(self, t, u, dt):
        c,a=self.c,self.a
        k=self.motion("swipe",t,expo((dt-self.s.get("swipe_at",.78))/.17))
        drift=8*smooth(.15,.76,dt)*(1-k)
        for i in range(2):
            a.photo(self.photo_id(i),480+960*(i-k)-drift,360,960,720,
                    zoom=1+.018*smooth(.15,.75,dt) if i==0 else 1)
        self.story_ui(t,u,1)

    def story_ui(self, t, u, opacity):
        c,a=self.c,self.a
        with c.group(alpha=opacity):
            c.box(480,52,964,104,"#10151B",alpha=.42)
            for j in range(2):
                x=22+j*461
                c.box(x+225,19,450,4,"#EBE9E8",2,alpha=.48)
                w=450*clamp(2*u-j)
                c.box(x+w/2,19,w,4,WHITE,2)
            self.avatar_at(58,65,48)
            c.text(self.handle,96,55,20,"bold",WHITE)
            c.text("♫  "+self.title+"  •  "+self.artist,96,81,16,"ui",WHITE)
            a.icon("more",849,63,26)
            a.icon("x",912,63,26)
            lyric=self.live(t)
            if lyric:
                w=min(820,max(146,len(lyric)*12+47))
                c.box(480,654,w,50,"#16171A",25,alpha=.72)
                c.text(lyric,480,653,23,"ui",WHITE,"center",maxw=w-35)

    def draw_library(self, t, u, dt):
        c,a=self.c,self.a
        bg=self.s.get("backdrop",self.photo_id(0))
        mix=smooth(0,.15,dt)
        a.photo(bg,480,360,960,720)
        a.photo(bg,480,360,960,720,mode="blur",alpha=mix)
        c.box(480,360,960,720,"#181514",alpha=.76*mix)
        k=self.motion("grid",t,expo((dt-.03)/.43))
        z=lerp(.14,1,k)+.05*smooth(.46,self.duration,dt)
        z=self.library_scale(t,k,z)
        with c.group(scale=z,pivot=(480,360),alpha=smooth(0,.07,dt)):
            c.box(480,352,522,605,"#181719",18,alpha=.67)
            c.text("Library",244,91,36,"bold",WHITE)
            c.text(self.meta.get("date",""),245,125,15,"ui","#E1DFDE")
            c.box(669,99,88,32,"#5C5A5C",16)
            c.text("Select",669,99,16,"ui",WHITE,"center")
            for j in range(9):
                x,y=320+(j%3)*160,222+(j//3)*135
                a.photo(self.photo_id(j),x,y,157,132,r=3)
            self.lines_at(self.meta.get("meaning",""),244,586,14,65,472,"#EEECEA",spacing=17)
            c.box(480,151,470,1.5,"#EEE9DE",alpha=.25+.35*self.p["amplitude"](t))

    def library_scale(self, t, k, default):
        return default

    def draw_editorial(self, t, u, dt):
        c,a=self.c,self.a
        mono=bool(self.s.get("monochrome"))
        a.photo(self.photo_id(0),480,360,960,720,zoom=1+.018*smooth(0,1,u),
                gray=float(mono),contrast=1.19 if mono else 1.045,vignette=.32 if mono else .15)
        c.draw("lens_glow",781,189,435,384,alpha=.27 if mono else .11)
        end=smooth(self.s.get("closing_at",self.duration),self.duration,dt) if "closing_at" in self.s else 0
        c.box(480,360,960,720,"#151415",alpha=.23*end)
        c.draw("caption_shade",278,608,565,233,alpha=.94)
        a.icon("music",63,556,22)
        c.text(self.artist,84,556,19,"bold",WHITE)
        if mono:
            c.text(self.s.get("closing_title",self.title.lower()+"."),49,610,43,"italic",WHITE,alpha=1-.32*end)
        else:
            c.text(self.title,48,607,41,"serif",WHITE)
        c.text(self.name,51,660,17,"ui","#EEEAE7")

    def draw_outro(self, t, u, dt):
        self.draw_editorial(t,u,dt)
