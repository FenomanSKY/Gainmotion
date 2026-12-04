# [Modified by Gemini - 2026-12-04] Packaged for Gainmotion Skill #05 (social-ui-edit) with cross-format ffprobe audio duration support
"""Render a manifest to H.264/AAC or sample selected design frames."""
import argparse
import bisect
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import wave

sys.path.insert(0,str(Path(__file__).resolve().parent))
import numpy as np
from PIL import Image

from art import Art
from graphics import Canvas, clamp, gl, lerp, smooth
from scenes import Scene
from manual import ManualScene
from reference_scene import ReferenceScene
from media import IMAGE_EXTENSIONS, VIDEO_EXTENSIONS
from graphics import ease_in_out, expo
from transitions import Transitions

TYPES={"sms","clock","disc","collage","feed","status","story","library","editorial","outro","portrait"}
TRANSITIONS={"cut","spin_disc","spin_drop","whip","push","radial","black","negative","white"}
MANUAL_ENTRIES={"cut","peel","iris_disc","disc_zoom","card_land","status_zoom","beat","warm"}

def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def audio_duration(path: Path) -> float:
    if path.suffix.lower() == ".wav":
        with wave.open(str(path)) as audio:
            return audio.getnframes() / audio.getframerate()
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        capture_output=True, text=True, check=True,
    )
    return float(probe.stdout.strip())


def load_project(file):
    file=Path(file).resolve();root=file.parent;project=read(file)
    if set(project)=={"preset"}:
        file=(root/project["preset"]).resolve();root=file.parent;project=read(file)
    manual=project.get("choreography")=="manual"
    def data(value):
        return read(root/value) if isinstance(value,str) else value
    project["audio"]=(root/project["audio"]).resolve()
    if not project["audio"].is_file():
        raise FileNotFoundError(project["audio"])
    length=audio_duration(project["audio"])
    duration=float(project.get("duration",length));project["duration"]=duration
    if not 0<duration<=length+.02:raise ValueError("Duration exceeds the supplied audio or is zero")
    source=data(project["lyrics"])
    if isinstance(source,dict):source=source.get("lines",source.get("words",[]))
    if source and "word" in source[0]:source=[{"words":source}]
    project["line_map"]={item["id"]:item for item in source if "id" in item}
    project["words"]=sorted((w for line in source for w in line["words"]),key=lambda w:w["start"])
    for word in project["words"]:
        if not 0<=word["start"]<word["end"]:
            raise ValueError(f"Invalid word timestamp: {word}")
    folder=(root/project.get("media_dir",project.get("photo_dir","."))).resolve()
    photos=project.get("media",project.get("photos"))
    if photos is None:
        photos={f.stem:f.name for f in sorted(folder.iterdir()) if f.suffix.lower() in IMAGE_EXTENSIONS|VIDEO_EXTENSIONS}
    if not photos:raise ValueError("At least one media asset is required")
    for name,value in list(photos.items()):
        asset={"file":value} if isinstance(value,str) else dict(value)
        asset["path"]=folder/asset["file"]
        if asset.get("cutout"):asset["cutout"]=folder/asset["cutout"]
        for key in ("path","cutout"):
            if asset.get(key) and not asset[key].is_file():raise FileNotFoundError(asset[key])
        photos[name]=asset
    default_ids=list(photos)
    def media_slot(slot):
        if isinstance(slot,str):
            if slot not in photos:raise ValueError(f"Unknown media ID {slot}")
            return slot
        ident=slot["id"]
        overrides={k:v for k,v in slot.items() if k!="id"}
        if overrides.keys()-{"speed","start_sec","loop","pingpong","focus"}:
            raise ValueError(f"Unknown media option in {slot}")
        source=photos[media_slot(ident)]
        key=(ident,json.dumps(overrides,sort_keys=True))
        photos.setdefault(key,{**source,**overrides})
        return key
    project["photos"]=photos
    if "rms" in project:
        envelope=data(project["rms"])
        values=np.asarray(envelope["rms_norm"],dtype=float);rate=float(envelope["fps"])
        if not len(values) or rate<=0:raise ValueError("RMS requires samples and positive fps")
        values=np.convolve(np.pad(values,(2,2),mode="edge"),np.ones(5)/5,mode="valid")
        def amplitude(t):
            idx=min(len(values)-1,max(0,t*rate));lo=int(idx)
            return lerp(values[lo],values[min(lo+1,len(values)-1)],idx-lo)
        project["amplitude"]=amplitude
    else:project["amplitude"]=lambda t:0
    timeline=project["scenes"]
    if not timeline or timeline[0].get("start",0)!=0:raise ValueError("Start the timeline at 0")
    avatar=project["identity"].get("avatar")
    if avatar:project["identity"]["avatar"]=media_slot(avatar)
    for i,s in enumerate(timeline):
        s.setdefault("start",0 if not i else timeline[i-1]["end"])
        s.setdefault("end",timeline[i+1]["start"] if i+1<len(timeline) and "start" in timeline[i+1] else duration)
        if (s["type"] not in TYPES or (s["type"]=="portrait" and not manual)
            or s.get("entry","cut") not in (MANUAL_ENTRIES if manual else TRANSITIONS)):
            raise ValueError(f"Unknown template or entry in scene {i+1}")
        if s["end"]<=s["start"] or (i and abs(s["start"]-timeline[i-1]["end"])>1e-7):
            raise ValueError("Scenes must be contiguous with positive durations")
        if "line" in s and s["line"] not in project["line_map"]:raise ValueError(f"Unknown cue line {s['line']}")
        slots=s.get("media",s.get("photos",default_ids))
        if not slots:raise ValueError(f"Empty media list in scene {i+1}")
        s["photos"]=[media_slot(slot) for slot in slots]
        if "backdrop" in s:s["backdrop"]=media_slot(s["backdrop"])
        if s.get("entry")=="status_zoom" and (not i or timeline[i-1]["type"]!="status"
                or timeline[i-1]["photos"][-1]!=s["photos"][0]):
            raise ValueError("status_zoom needs the final status card as the first Story")
    for asset in photos.values():
        if (not math.isfinite(asset.get("speed",1)) or asset.get("speed",1)<=0
            or not math.isfinite(asset.get("start_sec",0)) or asset.get("start_sec",0)<0):
            raise ValueError("Video speed must be positive and start_sec non-negative")
    if abs(timeline[-1]["end"]-duration)>1e-7:raise ValueError("Last scene must end at duration")
    return project


class Film:
    def __init__(self,project,w,h,fps):
        self.c=c=Canvas(w,h);self.fps=fps;self.duration=project["duration"]
        self.manual=project.get("choreography")=="manual"
        self.reference=project.get("design")=="ref4-film"
        self.cinema_bars=project.get("cinema_bars",[])
        scene_type=ReferenceScene if self.reference else ManualScene if self.manual else Scene
        self.art=Art(c,project);self.scenes=[scene_type(c,self.art,project,s) for s in project["scenes"]]
        self.transitions=Transitions(c) if self.manual else None
        self.starts=[s.start for s in self.scenes]
        tex=c.ctx.texture((w,h),4);tex.filter=(gl.LINEAR,gl.LINEAR)
        self.buffer=c.ctx.framebuffer([tex]);c.assets["previous"]=(tex,w,h)
        print("OpenGL:",c.ctx.info["GL_RENDERER"],flush=True)

    def state(self,t):
        i=max(0,bisect.bisect_right(self.starts,t)-1);s=self.scenes[i]
        dt=t-s.start
        return i,s,clamp(dt/s.duration),dt

    def scene(self,s,t):
        dt=t-s.start
        self.art.elapsed=t-s.s.get("media_origin",s.start)
        if not self.manual and s.s["type"]=="sms":
            # Underlay stays visible when the rounded white phone tilts away.
            i=self.scenes.index(s)
            if dt>.79*s.duration and i+1<len(self.scenes) and self.scenes[i+1].s["type"]=="clock":
                n=self.scenes[i+1];n.paint(n.start,0,0)
            else:self.c.box(480,360,3000,2400,"#FFFFFF")
        s.paint(t,clamp(dt/s.duration),dt)

    def capture(self, scene, t, target):
        c=self.c
        self.buffer.use()
        self.buffer.clear(0,0,0,1)
        c.camera()
        self.scene(scene,t)
        c.targets[target].use()
        c.camera()

    def reference_sample(self,t,index,i,s,dt):
        c=self.c
        entry=s.s.get("entry","cut")
        key={"peel":"peel","iris_disc":"iris","disc_zoom":"punch","card_land":"land",
             "status_zoom":"card","warm":"clock2"}.get(entry)
        if key and i and key in s.s.get("motion",{}) and t*30<s.event(key)["end30"]:
            prev=self.scenes[i-1]
            k=s.motion(key,t)
            if key=="card":
                self.scene(prev,t)
                c.camera()
                x,y,w,h=prev.status_card(len(prev.photos),1)
                self.art.elapsed=t-s.start
                self.art.photo(s.photo_id(0),lerp(x,480,k),lerp(y,360,k),
                               lerp(w,960,k),lerp(h,720,k),r=17*(1-k))
                s.story_ui(t,dt/s.duration,smooth(.51,.93,k))
                return
            self.capture(prev,t,index)
            self.scene(s,t)
            c.camera()
            if key in ("peel","iris"):
                angle=math.radians(s.event(key).get("rotation_deg",0))
                self.transitions.draw(c.assets["previous"][0],1 if key=="peel" else 3,k,angle)
            elif key=="punch":
                # In the cinema layout the outgoing scene punches its disc layer
                # directly so its readable margins survive the dissolve.
                z=1 if self.cinema_bars else 1+.48*k
                blur=0 if self.cinema_bars else .029*math.sin(math.pi*k)
                c.draw("previous",480,360,960*z,720*z,radial=blur,
                       alpha=1-smooth(.26,.84,k))
                c.box(480,360,960,720,"#FFE1BC",alpha=.29*math.sin(math.pi*k))
            elif key=="land":
                stretch=1-.76*smooth(0,.64,k)
                c.draw("previous",480,360,960*stretch,720,alpha=1-smooth(.05,.74,k),
                       radial=.018*math.sin(math.pi*k))
            else:
                c.draw("previous",480,360,960,720,alpha=1-k)
                c.box(480,360,960,720,"#FFE4C8",alpha=.56*math.sin(math.pi*k))
            return
        for accent in ("flash","mirror","closing"):
            if accent not in s.s.get("motion",{}):
                continue
            ev=s.event(accent)
            if ev["start30"]<=t*30<ev["end30"]:
                k=s.motion(accent,t)
                n=math.floor(t*60+.000001)-ev["start30"]*2
                self.capture(s,t,index)
                negative=.82 if accent!="closing" and n in (2,3) else 0
                c.draw("previous",480,360,960,720,invert=negative)
                exposure=.48*math.exp(-((k-.52)/.22)**2)
                c.box(480,360,960,720,"#FFE7C8",alpha=exposure)
                return
        self.scene(s,t)

    def manual_sample(self, t, frame, index, i, s, dt):
        c=self.c
        entry=s.s.get("entry","cut")
        span=s.s.get("transition_sec",0)
        if i and span and dt<span:
            prev=self.scenes[i-1]
            k=clamp(dt/span)
            if entry=="status_zoom":
                self.scene(prev,t)
                c.camera()
                self.art.elapsed=t-s.s.get("media_origin",s.start)
                x,y,w,h=prev.status_card(len(prev.photos),1)
                k=ease_in_out(k,3)
                self.art.photo(s.photo_id(0),lerp(x,480,k),lerp(y,360,k),
                               lerp(w,960,k),lerp(h,720,k),r=17*(1-k))
                s.story_ui(t,dt/s.duration,smooth(.55,1,k))
                return
            self.capture(prev,t,index)
            self.scene(s,t)
            c.camera()
            if entry in {"peel","iris_disc"}:
                self.transitions.draw(c.assets["previous"][0],1 if entry=="peel" else 2,
                                      ease_in_out(k,3 if entry=="peel" else 4))
            elif entry=="disc_zoom":
                z=lerp(1,2.65,ease_in_out(k,3))
                c.draw("previous",480,360,960*z,720*z,radial=.024*4*k*(1-k),
                       alpha=1-smooth(.24,.93,k))
            elif entry=="card_land":
                c.draw("previous",480,360,960,720,alpha=1-expo(k*3))
            elif entry=="warm":
                c.draw("previous",480,360,960,720,alpha=1-smooth(0,1,k))
                c.box(480,360,960,720,"#FFE2B9",alpha=.50*4*k*(1-k))
            return
        # Beat accents are locked to the output frame, including when shutter sampling.
        exit_hit=s.s.get("exit_hit")
        rel=frame-round(exit_hit*self.fps) if exit_hit is not None else -1
        first=math.ceil(s.start*self.fps-1e-8)
        accent=entry=="beat" and s.s["type"]=="status" and 0<=frame-first<2
        if rel in (0,1) or accent:
            self.capture(s,t,index)
            c.draw("previous",480,360,960,720,invert=.78 if accent else 1)
        else:
            self.scene(s,t)
            if rel==2:
                c.camera()
                c.box(480,360,960,720,"#FFE7C9",alpha=.60)

    def sample(self,t,frame,index):
        c=self.c;c.start(index)
        i,s,u,dt=self.state(t)
        if self.reference:
            self.reference_sample(t,index,i,s,dt)
            stamp=frame*30/self.fps
            for keys in self.cinema_bars:
                if keys[0][0] < stamp < keys[-1][0]:
                    for (start,h0),(end,h1) in zip(keys,keys[1:]):
                        if stamp<=end:
                            height=c.targets[index].size[1]
                            pixels=round(lerp(h0,h1,smooth(start,end,stamp))*height/1080)
                            h=pixels*720/height
                            c.camera()
                            c.box(480,h/2,960,h,"black")
                            c.box(480,720-h/2,960,h,"black")
                            break
            return
        if self.manual:
            self.manual_sample(t,frame,index,i,s,dt)
            return
        entry=s.s.get("entry","cut")
        # Flash lengths are output frames, independent of shutter and render size.
        first=math.ceil(s.start*self.fps-1e-8)
        elapsed=frame-first
        if entry=="black" and elapsed==0:return
        if entry=="white" and elapsed in (0,1):
            c.targets[index].clear(1,1,1,1);return
        flash=entry=="negative" and elapsed in (0,1)
        speed={"spin_disc":.18,"spin_drop":.19,"whip":.095,"push":.145,"radial":.17}
        window=min(s.duration*.28,speed.get(entry,0))
        if i and (flash or (window and dt<window)):
            prev=self.scenes[i-1]
            self.buffer.use();self.buffer.clear(0,0,0,1);c.camera()
            self.scene(prev,min(prev.end-1e-7,prev.end-.045+dt*.45))
            c.targets[index].use();c.camera()
            if flash:
                c.draw("previous",480,360,960,720,invert=1)
                return
            self.scene(s,t);c.camera()
            p=smooth(0,window,dt)
            if entry=="spin_disc":
                scale=lerp(1.13,.48,p)
                c.draw("previous",480,360,960*scale,720*scale,r=p*340,angle=-105*p,alpha=1-smooth(.52,1,p))
            elif entry=="spin_drop":
                scale=lerp(1.06,.48,p)
                c.draw("previous",480,360+45*p,960*scale,720*scale,r=18*p,angle=-45*p,alpha=1-p)
            elif entry=="whip":
                scale=1+.43*p
                c.draw("previous",480-74*p,360,966*scale,726*scale,alpha=1-p)
            elif entry=="push":c.draw("previous",480-963*p,360,961,720)
            elif entry=="radial":
                scale=1-.42*p
                c.draw("previous",480,360,960*scale,720*scale,r=18*p,alpha=1-p,
                       radial=.072*math.sin(math.pi*p),vignette=.74*math.sin(math.pi*p))
            return
        self.scene(s,t)

    def frame(self,n):
        t=n/self.fps
        i,s,u,dt=self.state(t)
        kind=s.s["type"]
        fast=(kind in {"disc","collage","sms"} or dt<.23 or s.end-t<.12
              or kind=="feed" and u<.73 or kind=="story" and .30<u<.70
              or kind=="library" and u<.48 or kind=="status" and u<.85
              or kind=="clock" and u>.89)
        count=4 if fast else 1
        if self.manual:
            # Real footage already contains a camera exposure. Shutter only designed movement.
            entry=s.s.get("transition_sec",0)
            count=4 if dt<entry or kind in {"disc","sms","collage","story","feed"} else 1
        for j in range(count):
            # 180° exposure centered on the nominal presentation time. Lock hard cuts.
            shutter=.16 if self.manual else .5
            offset=((j+.5)/count-.5)*shutter/self.fps
            sample=max(s.start,min(s.end-1e-8,t+offset))
            self.sample(sample,n,j)
        return self.c.finish(count)


def encode(film,project,width,height,fps,output):
    raw_frames=project["duration"]*fps
    frames=math.ceil(raw_frames-1e-8)
    output=Path(output).resolve();output.parent.mkdir(parents=True,exist_ok=True)
    fd,temp=tempfile.mkstemp(prefix=output.stem+".",suffix=".rendering.mp4",dir=output.parent);os.close(fd)
    dur=f"{frames/fps:.9f}"
    audio_length=format(project["duration"],".9f")
    cmd=["ffmpeg","-hide_banner","-loglevel","error","-y","-f","rawvideo","-pixel_format","rgb24","-video_size",
         f"{width}x{height}","-framerate",str(fps),"-i","pipe:0","-i",str(project["audio"]),
         "-map","0:v","-map","1:a","-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,"
         "setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709",
         "-c:v","libx264","-preset","veryfast","-threads","5","-crf","16","-color_primaries","bt709","-color_trc",
         "bt709","-colorspace","bt709","-color_range","tv","-af","atrim=duration="+audio_length+",apad",
         "-c:a","aac","-b:a","192k","-ar","44100","-ac","2",
         "-t",dur,"-movflags","+faststart",temp]
    try:
        with subprocess.Popen(cmd,stdin=subprocess.PIPE) as ff:
            try:
                for n in range(frames):
                    ff.stdin.write(film.frame(n))
                    if n%max(1,round(fps*3))==0:print(f"{n}/{frames}",flush=True)
                ff.stdin.close()
                if ff.wait():raise RuntimeError("FFmpeg encoding failed")
            except BaseException:
                ff.kill()
                raise
        os.replace(temp,output)
    finally:
        Path(temp).unlink(missing_ok=True)
    print(f"{frames} frames -> {output}",flush=True)


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("manifest",type=Path)
    ap.add_argument("-o","--output",type=Path)
    ap.add_argument("--width",type=int);ap.add_argument("--height",type=int)
    ap.add_argument("--fps",type=int)
    ap.add_argument("--preview",action="store_true",help="Use compact defaults (640 x 480, 30 fps)")
    ap.add_argument("--only-frames",nargs="+",type=float,metavar="SECONDS")
    ap.add_argument("--frames-dir",type=Path)
    args=ap.parse_args()
    p=load_project(args.manifest)
    w=args.width if args.width is not None else 640 if args.preview else p.get("width",1440)
    h=args.height if args.height is not None else 480 if args.preview else p.get("height",1080)
    fps=args.fps if args.fps is not None else 30 if args.preview else p.get("fps",60)
    if min(w,h,fps)<=0 or w%2 or h%2:ap.error("Need positive FPS and positive even dimensions")
    film=Film(p,w,h,fps)
    if args.only_frames:
        folder=args.frames_dir or args.manifest.parent/"frames"
        folder.mkdir(parents=True,exist_ok=True)
        for t in args.only_frames:
            if not 0<=t<p["duration"]:ap.error("Frame times must fall inside the clip")
            n=min(math.ceil(p["duration"]*fps-1e-8)-1,int(t*fps+.5))
            Image.frombytes("RGB",(w,h),film.frame(n)).save(folder/f"frame_{n:05d}.jpg",quality=95)
    else:
        encode(film,p,w,h,fps,args.output or args.manifest.with_suffix(".mp4"))

if __name__=="__main__":
    main()
