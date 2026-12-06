#version 330
// [Modified by Gemini - 2026-12-05] 35mm Darkroom Cinema Plate Shader v2:
// Adds full-bleed 3D camera-coupled parallax, smooth roll overscan (zero edge bars),
// panchromatic 35mm film curve for real video & real photography (plate == 99), and 15 fallback plates.
in vec2 uv;
out vec4 outColor;
uniform float clock,age,footageGain,camRoll,camZoom,aspect;
uniform int plate;
uniform vec2 camParallax;
uniform vec3 tint,footageCrop;
uniform sampler2D layers;

float hash(vec2 p){
    vec3 q=fract(vec3(p.xyx)*vec3(.1031,.11369,.13787));
    q+=dot(q,q.yzx+19.19);
    return fract((q.x+q.y)*q.z);
}
float noise(vec2 p){
    vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f);
    return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);
}
float fb(vec2 p){
    return noise(p)*.54+noise(p*2.1+3.)*.27+noise(p*4.33-11.)*.13+noise(p*8.8+6.1)*.06;
}
float ridge_fb(vec2 p){
    float v=0., a=.5;
    for(int i=0;i<4;i++){
        float n=1.-abs(2.*noise(p)-1.);
        v+=a*n*n;
        p=mat2(.8,-.6,.6,.8)*p*2.1+vec2(5.1,2.7);
        a*=.5;
    }
    return v;
}
float soft(float x){return clamp(x,0.,1.);}
float strand(float dist,float width){return exp(-dist*dist/(width*width));}
float flakes(vec2 p,float scale,float speed){
    vec2 g=p*scale+vec2(clock*.31,-clock*speed);
    vec2 id=floor(g), q=fract(g)-.5;
    q-=.70*(vec2(hash(id),hash(id+13.))-.5);
    return smoothstep(.075,.006,length(q*vec2(1.6,.75)))*step(.61,hash(id+7.));
}

vec2 camera_coupled_uv(vec2 in_uv, vec2 center_xy, float user_zoom){
    // Aspect-correct rotation around center + camera-coupled parallax with mathematical overscan safety
    float eff_zoom = max(max(1.0, user_zoom), camZoom);
    vec2 d = (in_uv - 0.5) / eff_zoom;
    vec2 da = vec2(d.x * aspect, d.y);
    float c = cos(camRoll), s = sin(camRoll);
    vec2 rot = vec2(da.x * c - da.y * s, da.x * s + da.y * c);
    vec2 un = vec2(rot.x / max(0.25, aspect), rot.y);
    // Keep crop center inside safe region so rotation + parallax NEVER clips border pixels
    vec2 safe_c = clamp(center_xy + camParallax, vec2(0.5 - (0.48 - 0.5 / eff_zoom)), vec2(0.5 + (0.48 - 0.5 / eff_zoom)));
    return clamp(un + safe_c, vec2(0.004), vec2(0.996));
}

float sea(vec2 p){
    float depth=.20+.95*p.y*p.y;
    vec2 q=vec2(p.x*2.+age*.34,(1.-p.y)/(depth+.17)*1.45);
    q.x+=.19*sin(q.y*1.9+clock*.28);
    float swell=fb(q*vec2(1.8,2.4)+vec2(clock*.11,-clock*.35));
    float warp=fb(q*vec2(2.7,3.8)+swell*2.);
    float phase=q.y*6.+swell*9.+clock*2.12;
    float ridge=sin(phase)+.27*sin(phase*2.1+warp*3.);
    float comb=fb(vec2(q.x*28.+swell*5.,q.y*101.+ridge*3.-clock*2.5));
    float crest=smoothstep(.06,.94,ridge+.73*warp)*smoothstep(.16,.83,p.y);
    vec2 eddy=q*vec2(15.,29.)+4.*vec2(warp,swell)+1.9*fb(q*12.+clock*.6);
    float lace=fb(eddy*1.42+vec2(clock*.5,0.));
    float foam=(1.-smoothstep(.015,.105,abs(lace-.51)))*crest;
    float glitter=fb(vec2(q.x*68.+swell*13.,q.y*171.+warp*19.)-clock*.49);
    return .16+.16*warp+.10*ridge+.20*(comb-.4)+foam*(.22+.25*comb)+.15*(glitter-.45);
}

float rain(vec2 p){
    vec2 glass=p*vec2(10.,6.);
    float light=0.;
    for(int o=-1;o<=1;o++) for(int r=-1;r<=1;r++){
        vec2 id=floor(glass)+vec2(o,r);
        vec2 d=glass-id-.5;
        d.x+=(hash(id)-.5)*.62;
        float speed=.28+.62*hash(id+9.);
        d.y=fract(d.y-clock*speed+hash(id+21.))-.5;
        light+=exp(-dot(d*vec2(4.2,1.6),d*vec2(4.2,1.6)))*(.25+.75*hash(id+3.));
        float streak=exp(-d.x*d.x*34.)*smoothstep(.5,-.1,d.y)*smoothstep(-.55,-.1,d.y);
        light+=.24*streak;
    }
    float bokeh=0.;
    for(int i=0;i<11;i++){
        float fi=float(i);
        vec2 c=vec2(hash(vec2(fi,1.7)),.16+.64*hash(vec2(fi,4.3)));
        float rad=.025+.062*hash(vec2(fi,8.1));
        bokeh+=smoothstep(rad,rad*.22,length((p-c)*vec2(1.33,1.)))*(.12+.22*hash(vec2(fi,2.9)));
    }
    return clamp(.10+.15*fb(p*4.+vec2(0,-clock*.18))+.33*light+.32*bokeh,0.,1.);
}

float eye(vec2 p){
    vec2 c=vec2(.445,.475);
    float a=-.07;
    vec2 q=p-c;
    vec2 r=vec2(q.x*cos(a)-q.y*sin(a),q.x*sin(a)+q.y*cos(a));
    r/=1.+.075*age;
    float ew=.405;
    float u=clamp(r.x/ew,-1.1,1.1);
    float eye_open=1.-.88*smoothstep(.76,.88,age)*(1.-smoothstep(.88,1.02,age));
    float top_lid=-.225*(1.-u*u)*.96*eye_open+.014*u;
    float bot_lid=.168*(1.-u*u)*.92+.010*u;
    float inside=smoothstep(top_lid-.014,top_lid+.014,r.y)*smoothstep(bot_lid+.014,bot_lid-.014,r.y)*step(abs(u),1.00);
    float brow_d=abs(r.y-(-.315-.045*(1.-u*u)-.025*u));
    float brow_m=exp(-brow_d*brow_d/.0016)*smoothstep(1.22,.45,abs(u));
    float brow_hair=ridge_fb(vec2(r.x*22.+r.y*7.,r.y*52.));
    float pore=fb(r*vec2(52.,58.))*0.55+fb(r*vec2(120.,115.))*0.45;
    float skin=.17+.18*exp(-pow((r.y-.24)/.15,2.))*exp(-pow((r.x+.12)/.42,2.))
               +.14*exp(-pow((r.y+.24)/.12,2.))*exp(-pow((r.x-.08)/.35,2.))
               -.07*exp(-pow((r.y-(top_lid-.055))/.028,2.))*smoothstep(1.05,.25,abs(u))
               -.08*exp(-pow((r.x-.44)/.16,2.))
               +.04*(pore-.5);
    skin=mix(skin,.045+.025*brow_hair,brow_m*.82);
    float iris_r=length((r-vec2(.028,.010))*vec2(1.04,1.));
    float iris_ang=atan(r.y-.010,r.x-.028);
    float fibers=ridge_fb(vec2(iris_ang*10.,iris_r*22.+clock*.08));
    float fibers2=fb(vec2(iris_ang*24.,iris_r*36.));
    float iris_ring=smoothstep(.178,.154,iris_r)*smoothstep(.042,.064,iris_r);
    float limbal=smoothstep(.146,.176,iris_r)*smoothstep(.192,.166,iris_r);
    float iris_col=(.12+.24*fibers+.10*fibers2)*(1.-.55*limbal);
    iris_col*=.65+.35*smoothstep(-.16,.14,r.y);
    float pupil=smoothstep(.058,.044,iris_r);
    float sclera=.44-.17*smoothstep(.10,.40,abs(r.x))-.11*smoothstep(-.05,-.20,r.y);
    sclera+=.03*(fb(r*vec2(18.,24.))-.5);
    float eyeball=mix(sclera,iris_col,iris_ring);
    eyeball=mix(eyeball,.016,pupil);
    eyeball*=smoothstep(top_lid-.004,top_lid+.065,r.y)*0.55+0.45;
    vec2 gl1=r-vec2(-.056,-.042);
    vec2 gl2=r-vec2(.084,.044);
    float catch1=smoothstep(.046,.014,length(gl1*vec2(1.1,1.35)))*.86;
    float catch2=smoothstep(.022,.006,length(gl2))*.38;
    float wet=exp(-pow((r.y-(bot_lid-.007))/.008,2.))*smoothstep(.92,.25,abs(u))*.28;
    eyeball+=catch1+catch2+wet;
    float v=mix(skin,eyeball,inside);
    float lash_band=exp(-pow((r.y-(top_lid+.004))/.020,2.))*smoothstep(1.02,.32,abs(u));
    float lash_tex=smoothstep(.35,.78,ridge_fb(vec2(r.x*58.+r.y*18.,r.y*28.)));
    v=mix(v,.022,lash_band*(.55+.38*lash_tex));
    float lower_lash=exp(-pow((r.y-(bot_lid+.014))/.012,2.))*smoothstep(.96,.30,abs(u));
    v=mix(v,.045,lower_lash*.42);
    float vig=smoothstep(1.05,.20,length((p-vec2(.46,.49))*vec2(1.15,1.25)));
    v*=.38+.62*vig;
    if(plate==9) v+=.12*flakes(p,24.,.85);
    return clamp(v,0.032,0.92);
}

float contact_sheet(vec2 p){
    vec2 gp = vec2(p.x, fract(p.y + age * 0.14));
    float bx = abs(p.x - 0.5);
    float edge_band = smoothstep(0.41, 0.425, bx);
    float sprock_y = fract(gp.y * 14.0);
    float hole_x = smoothstep(0.468, 0.462, bx) * smoothstep(0.432, 0.438, bx);
    float hole_y = smoothstep(0.22, 0.27, sprock_y) * smoothstep(0.78, 0.73, sprock_y);
    float sprock = hole_x * hole_y;
    float row_y = fract(gp.y * 2.0);
    float cell_border = smoothstep(0.035, 0.048, row_y) * smoothstep(0.965, 0.952, row_y) * (1.0 - edge_band);
    float row_id = floor((p.y + age * 0.14) * 2.0);
    vec2 cell_uv = vec2((p.x - 0.09) / 0.82, row_y);
    float scene_a = 0.12 + 0.34 * fb(cell_uv * vec2(4.2, 3.1) + vec2(row_id * 3.7, clock * 0.15));
    float beam = exp(-pow((cell_uv.x - 0.5 - 0.18 * sin(row_id * 1.9)) * 4.2, 2.0)) * 0.26;
    float sil = smoothstep(0.58, 0.42, length((cell_uv - vec2(0.5, 0.62)) * vec2(1.4, 0.9)));
    float frame_lum = clamp(scene_a + beam - sil * 0.22, 0.06, 0.68);
    float v = mix(0.055, frame_lum, cell_border);
    v = mix(v, 0.52, sprock * 0.65);
    v += (1.0 - edge_band) * 0.03 * sin(gp.y * 180.0);
    return clamp(v, 0.045, 0.78);
}

float frozen_lake(vec2 p){
    float horizon = 0.58;
    vec2 mpos = vec2(0.50, 0.26);
    float md = length((p - mpos) * vec2(1.33, 1.0));
    float moon_disc = smoothstep(0.062, 0.048, md) * 0.62;
    float corona = exp(-md * 5.2) * 0.34 + exp(-md * 1.9) * 0.14;
    float clouds = fb(p * vec2(3.6, 5.2) + vec2(clock * 0.09, -clock * 0.03));
    float sky = 0.075 + 0.14 * clouds * smoothstep(0.0, 0.65, p.y) + corona + moon_disc;
    float ridge = fb(vec2(p.x * 16.0, 2.3)) * 0.075 + ridge_fb(vec2(p.x * 38.0, 1.1)) * 0.042;
    float tree_h = 0.028 + ridge * (0.45 + 0.55 * smoothstep(0.08, 0.45, abs(p.x - 0.50)));
    float trees = smoothstep(horizon - tree_h + 0.008, horizon - tree_h - 0.006, p.y) * smoothstep(horizon + 0.01, horizon - 0.005, p.y);
    float upper = mix(sky, 0.055 + 0.04 * corona, trees * 0.92);
    float wy = max(0.0, p.y - horizon) / (1.0 - horizon);
    float ripple = sin(wy * 85.0 - clock * 2.4 + fb(vec2(p.x * 9.0, wy * 18.0)) * 5.0);
    float refl_x = abs(p.x - mpos.x) / (0.04 + 0.24 * wy);
    float shimmer = exp(-refl_x * refl_x * 2.4) * (0.28 + 0.22 * smoothstep(-0.3, 0.9, ripple)) * smoothstep(1.0, 0.08, wy);
    float ice_crack = (1.0 - smoothstep(0.012, 0.045, abs(ridge_fb(vec2(p.x * 5.0, wy * 8.0 + 0.4)) - 0.62))) * 0.08 * wy;
    float water = 0.075 + 0.10 * clouds * (1.0 - wy * 0.5) + shimmer + ice_crack;
    float v = mix(upper, water, smoothstep(horizon - 0.006, horizon + 0.012, p.y));
    v += 0.20 * flakes(p, 19.0, 0.62) + 0.11 * flakes(p, 38.0, 0.92);
    return clamp(v, 0.055, 0.86);
}

void main(){
    vec2 p = camera_coupled_uv(uv, vec2(0.5, 0.5), 1.0 + 0.04 * min(2.0, age));
    float v=0.;
    if(plate==99){
        // 35mm panchromatic darkroom grading on full-bleed camera-coupled real footage & photography
        float user_z = max(1.0, footageCrop.z) * (1.02 + min(0.06, age * 0.018));
        vec2 q = camera_coupled_uv(uv, footageCrop.xy, user_z);
        vec3 src = texture(layers, q).rgb;
        float lum = dot(src, vec3(0.26, 0.64, 0.10));
        float film = mix(pow(clamp(lum, 0.0, 1.0), 1.06), smoothstep(0.04, 0.94, lum), 0.58);
        v = clamp(0.062 + 0.74 * film * max(0.35, footageGain), 0.058, 0.86);
    }else if(plate==8 || plate==9){
        v=eye(p);
    }else if(plate==1){
        v=sea(p);
    }else if(plate==6){
        v=rain(p);
    }else if(plate==13){
        v=contact_sheet(p);
    }else if(plate==14){
        v=frozen_lake(p);
    }else{
        vec2 wind=vec2(sin(p.y*6.+clock*2.7)+.32*sin(p.x*15.+clock*2.8),cos(p.x*7.+clock*1.2))*.009;
        float a=texture(layers,clamp(p+wind*(plate==4 || plate>=10 ? .12 : 1.), 0.01, 0.99)).r;
        float b=texture(layers,clamp(p+wind*.38, 0.01, 0.99)).g;
        float c=texture(layers,clamp(p+wind*(plate==11 ? 1.85 : 1.35), 0.01, 0.99)).b;
        float fog=fb(p*vec2(3.8,3.)+vec2(clock*.19,0.));
        float smoke=fb(p*vec2(19.,13.)+vec2(clock*.83,.15*clock))-.5;
        if(plate==0){
            v=.33+.13*fog-.13*p.y+.15*strand(p.y-.63,.21);
            v=mix(v,.068+.026*fog,a);
            float shirt=.14+.14*fb(p*vec2(13.,2.))-.048*sin(p.x*87.+p.y*4.+fb(p*7.)*4.)*smoothstep(.38,.93,p.y);
            v=mix(v,shirt,b); v=mix(v,.055+.044*fog,c);
        }else if(plate==2 || plate==3){
            vec2 light=plate==2?vec2(.54,.43):vec2(.61,.43);
            float lamp=exp(-length((p-light)*vec2(1.3,.9))*4.);
            v=.17+.16*fog+.60*lamp;
            v=mix(v,.10+.06*fog+.035*lamp,c);
            v=mix(v,.065+.094*fog+.047*lamp,a);
            v=mix(v,.041+.064*fog,b);
            v+=.067*exp(-dot(p-light,p-light)*80.);
        }else if(plate==4){
            float halo=exp(-length((p-vec2(.323,.312))*vec2(1.3,1.))*6.);
            v=.15+.16*fog+.33*halo+.16*strand(p.y-.84,.15);
            v=mix(v,.10,c*.59); v=mix(v,.060,a); v=mix(v,.96,b);
            v+=halo*.13+.34*flakes(p,23.,.97)+.18*flakes(p,48.,1.4);
        }else if(plate==5){
            v=.44+.20*fog-.15*p.y;
            v=mix(v,.24+.10*fog,a); v=mix(v,.07+.15*noise(p*vec2(37,134)),b);
            v+=.16*max(0.,texture(layers,clamp(p+wind*.45+vec2(0,.004),0.01,0.99)).g-b);
            v+=.17*flakes(p,33.,.95);
        }else if(plate==10){
            float sway = sin(clock * 1.15) * 0.012 * p.y;
            vec2 sp = clamp(p + vec2(sway, 0.0), 0.01, 0.99);
            float sa = texture(layers, sp).r;
            float sb = texture(layers, sp).g;
            float sc = texture(layers, p).b;
            float shaft = exp(-pow((p.x - 0.50 - (p.y - 0.30) * 0.24) * 3.4, 2.0)) * 0.16;
            float floor_mask = smoothstep(0.74, 0.82, p.y);
            float refl = texture(layers, clamp(vec2(sp.x, 1.52 - sp.y), 0.01, 0.99)).g * floor_mask * 0.38;
            v = 0.09 + 0.13 * fog + sc * 0.26 + shaft + refl;
            v = mix(v, 0.055, sa * 0.88);
            v += sb * (0.56 + 0.12 * sin(clock * 6.5 + p.x * 19.0)) + 0.15 * flakes(p, 26.0, 0.45);
        }else if(plate==11){
            float slit_glow = exp(-length((p - vec2(0.58, 0.46)) * vec2(1.7, 0.72)) * 2.6) * 0.22;
            float beam = exp(-pow((p.x - 0.56 - (p.y - 0.45) * 0.38) * 3.2, 2.0)) * 0.15 * smoothstep(0.05, 0.95, p.y);
            float petal_drift = texture(layers, clamp(p + vec2(-age * 0.045, -age * 0.03) + wind * 2.0, 0.01, 0.99)).b;
            v = 0.075 + 0.10 * fog + b * 0.30 + slit_glow + beam;
            v = mix(v, 0.052 + 0.022 * fog, a * 0.88);
            v = mix(v, 0.042, petal_drift * 0.78);
            v += 0.12 * flakes(p, 22.0, 0.68);
            v = min(v, 0.54);
        }else if(plate==12){
            float door_glow = exp(-length((p - vec2(0.50, 0.35)) * vec2(2.4, 1.1)) * 4.5) * 0.40;
            v = 0.08 + 0.10 * fog + door_glow + b * 0.38;
            v += a * 0.14 * smoothstep(0.42, 0.95, p.y);
            v = mix(v, 0.052 + 0.02 * fog, c * 0.88);
            v += 0.07 * strand(p.y - 0.86, 0.12) * b;
        }else{
            v=.40+.18*fog-.14*p.y+.12*strand(p.x-.67,.18);
            v=mix(v,.18+.09*fog,a*.80); v=mix(v,.055+.065*fog,b);
        }
        v+=smoke*.08*(1.-.65*max(a,b));
    }
    v*=1.-.29*dot(uv-.5,uv-.5);
    outColor=vec4(clamp(v*(vec3(1.)+(tint-vec3(dot(tint,vec3(.2126,.7152,.0722))))*.72),0.,1.),1.);
}
