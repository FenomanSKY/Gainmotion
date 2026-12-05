#version 330
// [Modified by Gemini - 2026-12-05] Extended with Gemini chiaroscuro eye + 5 original December cinema plates
in vec2 uv;
out vec4 outColor;
uniform float clock,age,footageGain;
uniform int plate;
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
    for(int k=0;k<2;k++){
        vec2 cell=glass+vec2(float(k)*3.1,clock*(.45+float(k)*.2));
        vec2 id=floor(cell), q=fract(cell);
        float x=hash(id+15.)*.66+.17;
        float h=hash(id+5.);
        q.x+=(sin(q.y*5.+h*14.)*.021);
        vec2 d=(q-vec2(x,.32+h*.29))*vec2(1.6,.62);
        float drop=exp(-dot(d,d)*230.);
        float trail=strand(q.x-x,.024)*smoothstep(.8,.3,q.y)*smoothstep(.02,.25,q.y);
        light+=(drop*.8+trail*.19)*(.45+.55*h);
        glass=glass*1.76+3.59;
    }
    vec2 b=p+vec2(light*.05,-light*.025);
    float city=.10+.22*fb(b*vec2(4.,1.7)+vec2(.11*clock,0));
    for(int i=0;i<14;i++){
        vec2 pos=vec2(hash(vec2(i,3)),.31+.53*hash(vec2(i,7)));
        float r=length((b-pos)*vec2(1.33,1.));
        float rad=.012+.046*hash(vec2(i,2));
        city+=(.07+.2*hash(vec2(i,8)))*smoothstep(rad+.012,rad-.005,r);
    }
    return city+.23*light;
}

// Gemini dark chiaroscuro 35mm macro human eye
float eye(vec2 uv_in){
    float winter_mode = plate==9 ? 1.0 : 0.0;
    float t = age;
    float sc = 1.0 / (1.0 + 0.095 * clamp(t, 0.0, 2.5));
    vec2 p = (uv_in - vec2(0.50, 0.49)) * sc;
    p.x *= 1.3333333;
    float ca = cos(0.06), sa = sin(0.06);
    p = mat2(ca, -sa, sa, ca) * p;

    float open_h = 0.165 + 0.016 * smoothstep(0.0, 0.65, t) + 0.004 * sin(clock * 1.4);
    float x_norm = clamp((p.x - 0.02) / 0.56, -1.0, 1.0);
    float arch = sqrt(max(0.0, 1.0 - x_norm * x_norm));
    float upper_lid = -open_h * (0.72 * pow(arch, 0.72) + 0.28 * arch) - 0.038 * x_norm - 0.015;
    float lower_lid = open_h * 0.88 * pow(arch, 0.86) - 0.022 * x_norm + 0.020;

    float in_eye = smoothstep(upper_lid - 0.018, upper_lid + 0.016, p.y)
                 * smoothstep(lower_lid + 0.014, lower_lid - 0.014, p.y)
                 * smoothstep(0.57, 0.46, abs(p.x - 0.02));

    float pores = (fb(p * 34.0) - 0.5) * 0.055 + (noise(p * 115.0) - 0.5) * 0.028;
    float crease_wave = sin((p.y - lower_lid) * 62.0 + fb(p * 12.0) * 2.2) * 0.018
                      * smoothstep(0.02, 0.22, p.y - lower_lid) * smoothstep(0.38, 0.12, p.y - lower_lid);
    float lower_cheek_light = exp(-pow((p.y - (lower_lid + 0.13)) * 5.8, 2.0)) * smoothstep(0.75, 0.05, abs(p.x - 0.06)) * 0.24;
    float lower_trough_shadow = exp(-pow((p.y - (lower_lid + 0.30)) * 6.5, 2.0)) * 0.14;
    float upper_fold = exp(-pow((p.y - (upper_lid - 0.105)) * 13.5, 2.0)) * 0.24;
    float upper_brow_dark = smoothstep(upper_lid + 0.02, upper_lid - 0.28, p.y);

    float skin = 0.28 + lower_cheek_light - lower_trough_shadow - upper_fold + pores + crease_wave;
    skin = mix(skin, 0.08 + pores * 0.4, upper_brow_dark * 0.78);
    float waterline = exp(-pow((p.y - (lower_lid + 0.010)) * 64.0, 2.0)) * smoothstep(0.52, 0.12, abs(p.x - 0.02)) * (0.22 + 0.04 * sin(clock * 2.1));
    skin += waterline;

    vec2 eye_c = vec2(0.04 + sin(t * 0.8) * 0.014, -0.025);
    vec2 ep = p - eye_c;
    float r = length(ep);
    float ang = atan(ep.y, ep.x);

    float lid_cast_shadow = smoothstep(upper_lid - 0.01, upper_lid + 0.145, p.y);
    float corner_ao = smoothstep(0.56, 0.14, abs(p.x - 0.02));
    float sclera = (0.48 - 0.16 * r) * mix(0.24, 1.0, lid_cast_shadow) * mix(0.32, 1.0, corner_ao);
    sclera += (fb(ep * 18.0) - 0.5) * 0.025;

    float iris_r = 0.235;
    float iris_mask = smoothstep(iris_r + 0.014, iris_r - 0.014, r);
    float rad_fibers = fb(vec2(ang * 16.0, r * 28.0)) * 0.55 + ridge_fb(vec2(ang * 26.0, r * 18.0)) * 0.45;
    float limbal = smoothstep(iris_r - 0.045, iris_r, r);
    float lower_iris_glow = smoothstep(-0.04, 0.18, ep.y) * 0.14;
    float iris_val = mix(0.11 + rad_fibers * 0.18 + lower_iris_glow, 0.04, limbal * 0.90);
    iris_val *= mix(0.28, 1.0, lid_cast_shadow);

    float pupil_r = 0.088 - 0.006 * sin(t * 1.8);
    float pupil_mask = smoothstep(pupil_r + 0.012, pupil_r - 0.008, r);
    float eyeball = mix(sclera, iris_val, iris_mask);
    eyeball = mix(0.035, eyeball, 1.0 - pupil_mask);

    vec2 w1 = (ep - vec2(-0.068, -0.028)) * vec2(1.0, 1.35);
    float catch1 = smoothstep(0.044, 0.014, max(abs(w1.x), abs(w1.y))) * (0.42 + 0.14 * winter_mode) * lid_cast_shadow;
    vec2 w2 = ep - vec2(0.055, 0.048);
    float catch2 = smoothstep(0.020, 0.006, length(w2)) * 0.24;
    eyeball = clamp(eyeball + catch1 + catch2, 0.03, 0.68);

    float lum = mix(skin, eyeball, in_eye);

    float upper_lash_band = exp(-pow((p.y - (upper_lid - 0.016)) * 28.0, 2.0)) * smoothstep(0.56, 0.08, abs(p.x - 0.02));
    float lash_wisp = 0.55 + 0.45 * fb(vec2(p.x * 52.0 + p.y * 18.0, p.y * 14.0));
    float upper_shadow = upper_lash_band * lash_wisp * 0.82;

    float lower_lash_band = exp(-pow((p.y - (lower_lid + 0.032)) * 32.0, 2.0)) * smoothstep(0.50, 0.10, abs(p.x - 0.04));
    float lower_wisp = smoothstep(0.42, 0.78, fb(vec2(p.x * 68.0 - p.y * 16.0, p.y * 16.0)));
    float lower_shadow = lower_lash_band * lower_wisp * 0.34;

    lum = mix(lum, 0.045, clamp(max(upper_shadow, lower_shadow), 0.0, 0.85));
    float pvig = smoothstep(0.88, 0.22, length(p * vec2(0.95, 1.25)));
    lum *= mix(0.32, 1.0, pvig);
    return clamp(lum, 0.045, 0.64);
}

// Plate 13: 35mm Darkroom Contact-Sheet Filmstrip passing through projector gate
float contact_sheet(vec2 p){
    // Slow vertical reel pull with slight projector cadence
    float scroll = age * 0.36;
    float fy = p.y * 1.42 + scroll;
    float cell = floor(fy);
    float ly = fract(fy);
    float lx = p.x;

    // 35mm sprocket rails on far left (<0.105) and far right (>0.895)
    float in_frame = smoothstep(0.105, 0.116, lx) * smoothstep(0.895, 0.884, lx)
                   * smoothstep(0.048, 0.064, ly) * smoothstep(0.952, 0.936, ly);

    // Sprocket perforations marching cleanly down the dark celluloid edges
    float sp_y = fract(p.y * 10.5 + scroll * 7.4);
    float sp_l = smoothstep(0.024, 0.017, abs(lx - 0.052)) * smoothstep(0.27, 0.18, abs(sp_y - 0.5));
    float sp_r = smoothstep(0.024, 0.017, abs(lx - 0.948)) * smoothstep(0.27, 0.18, abs(sp_y - 0.5));
    float sprockets = max(sp_l, sp_r);

    // Subtle darkroom celluloid base with faint back-table light through sprockets
    float rail = 0.068 + 0.018 * fb(vec2(p.x * 8.0, fy * 4.0)) + sprockets * (0.28 + 0.05 * sin(clock * 4.0));

    // Inside each 35mm film frame: rotating living winter memories (3 distinct themes!)
    vec2 fuv = vec2((lx - 0.115) / 0.77, (ly - 0.06) / 0.88);
    int kind = int(mod(abs(cell), 3.0));
    float mem = 0.12;
    if (kind == 0) {
        // Memory A: moonlit misty horizon & twin silhouettes drifting apart
        float moon = exp(-length((fuv - vec2(0.50, 0.34)) * vec2(1.3, 1.0)) * 5.2) * 0.52;
        float mist = fb(fuv * vec2(4.2, 3.0) + vec2(clock * 0.16, 0.0)) * 0.24;
        float horizon = smoothstep(0.64, 0.68, fuv.y);
        float s1 = smoothstep(0.085, 0.035, length((fuv - vec2(0.36 - age * 0.012, 0.56)) * vec2(1.8, 0.65)));
        float s2 = smoothstep(0.085, 0.035, length((fuv - vec2(0.64 + age * 0.012, 0.55)) * vec2(1.8, 0.65)));
        mem = mix(0.14 + moon + mist, 0.09 + moon * 0.45 * (0.6 + 0.4 * sin(fuv.y * 55.0 + clock * 2.0)), horizon);
        mem = mix(mem, 0.055, clamp(s1 + s2, 0.0, 0.92));
    } else if (kind == 1) {
        // Memory B: falling snow beneath a lone glowing winter streetlight
        float lamp = exp(-length((fuv - vec2(0.52, 0.26)) * vec2(1.2, 1.0)) * 5.5) * 0.62;
        float cone = smoothstep(0.24, 0.92, fuv.y) * exp(-pow((fuv.x - 0.52) / (0.10 + 0.42 * max(0.0, fuv.y - 0.24)), 2.0)) * 0.25;
        float pole = smoothstep(0.014, 0.006, abs(fuv.x - 0.64)) * smoothstep(0.20, 0.24, fuv.y);
        mem = 0.09 + lamp + cone + 0.14 * fb(fuv * 3.5 + vec2(clock * 0.2, 0.0)) + 0.26 * flakes(fuv, 18.0, 0.85);
        mem = mix(mem, 0.05, pole);
    } else {
        // Memory C: silver ocean crests under overcast winter night
        mem = sea(clamp(fuv, 0.0, 1.0)) * 0.95;
    }
    // Delicate inner film-gate border burn & soft exposure flicker
    float frame_vig = smoothstep(0.75, 0.18, length(fuv - 0.5));
    mem = mem * mix(0.55, 1.05, frame_vig) + 0.015 * sin(clock * 11.0 + cell * 2.3);

    // Subtle film edge code dash marks between sprockets
    float edge_mark = smoothstep(0.008, 0.003, abs(lx - 0.088)) * step(0.84, fract(fy * 4.0)) * 0.14;
    return clamp(mix(rail + edge_mark, mem, in_frame), 0.05, 0.88);
}

// Plate 14: Frozen Winter Lake & Crescent Moon Reflection (Act IV-A Bridge & Act VI Coda)
float frozen_lake(vec2 p){
    float horizon = 0.54;
    // Pale silver moon slightly left of center casting a wide atmospheric corona
    vec2 mpos = vec2(0.36 + age * 0.008, 0.24);
    float d_moon = length((p - mpos) * vec2(1.33, 1.0));
    float corona = 0.34 * exp(-d_moon * 3.2) + 0.16 * exp(-d_moon * 1.15);
    // Crescent moon disk (outer circle minus offset inner shadow circle)
    float disc = smoothstep(0.048, 0.041, d_moon);
    float bite = smoothstep(0.042, 0.036, length((p - (mpos + vec2(0.018, -0.008))) * vec2(1.33, 1.0)));
    float moon = max(0.0, disc - bite * 0.86) * 0.72;

    // Drifting high winter clouds across sky
    float clouds = fb(p * vec2(3.6, 5.2) + vec2(clock * 0.09, -clock * 0.02));
    float sky = 0.09 + 0.18 * clouds * smoothstep(0.0, 0.56, p.y) + corona + moon;

    // Distant jagged pine treeline silhouette along the horizon
    float tree_h = 0.055 * ridge_fb(vec2(p.x * 16.0, 1.2)) + 0.018 * noise(vec2(p.x * 65.0, 3.4));
    float trees = smoothstep(horizon - tree_h + 0.008, horizon - tree_h - 0.006, p.y) * smoothstep(horizon + 0.01, horizon - 0.005, p.y);
    float upper = mix(sky, 0.055 + 0.04 * corona, trees * 0.92);

    // Lower half: glassy dark ice/water reflecting moonlight with delicate horizontal ripples
    float wy = max(0.0, p.y - horizon) / (1.0 - horizon);
    float ripple = sin(wy * 85.0 - clock * 2.4 + fb(vec2(p.x * 9.0, wy * 18.0)) * 5.0);
    float refl_x = abs(p.x - mpos.x) / (0.04 + 0.24 * wy);
    float shimmer = exp(-refl_x * refl_x * 2.4) * (0.28 + 0.22 * smoothstep(-0.3, 0.9, ripple)) * smoothstep(1.0, 0.08, wy);
    float ice_crack = (1.0 - smoothstep(0.012, 0.045, abs(ridge_fb(vec2(p.x * 5.0, wy * 8.0 + 0.4)) - 0.62))) * 0.08 * wy;
    float water = 0.075 + 0.10 * clouds * (1.0 - wy * 0.5) + shimmer + ice_crack;

    float v = mix(upper, water, smoothstep(horizon - 0.006, horizon + 0.012, p.y));
    // Slow descending winter snow motes
    v += 0.20 * flakes(p, 19.0, 0.62) + 0.11 * flakes(p, 38.0, 0.92);
    return clamp(v, 0.055, 0.86);
}

void main(){
    vec2 p=(uv-.5)/(1.+.073*age)+.5;
    float v=0.;
    if(plate==99){
        // [Modified by Gemini - 2026-12-05] 35mm panchromatic silver-halide darkroom grading for real footage & real photos
        float zoom = max(1.0, footageCrop.z) * (1.03 + min(0.085, age * 0.026));
        vec2 drift = vec2(sin(age * 0.42) * 0.008, -min(0.014, age * 0.004));
        vec2 q = clamp((uv - 0.5) / zoom + footageCrop.xy + drift, vec2(0.004), vec2(0.996));
        vec3 src = texture(layers, q).rgb;
        float lum = dot(src, vec3(0.26, 0.64, 0.10));
        float film = mix(pow(clamp(lum, 0.0, 1.0), 1.06), smoothstep(0.04, 0.94, lum), 0.58);
        v = clamp(0.062 + 0.74 * film * max(0.35, footageGain), 0.058, 0.86);
    }else if(plate==8 || plate==9){
        v=eye(uv);
    }else if(plate==1){
        v=sea(p);
    }else if(plate==6){
        v=rain(p);
    }else if(plate==13){
        v=contact_sheet(uv);
    }else if(plate==14){
        v=frozen_lake(p);
    }else{
        float pan=(plate==2 || plate==4 || plate==11)?-1.:1.;
        // Smooth bounded pan so long-duration clips (3s-12s) NEVER hit texture CLAMP_TO_EDGE streaks!
        float scale = 1.24;
        float drift_x = sin(age * 0.48) * 0.058 * pan + clamp((age - 0.3) * 0.028, -0.032, 0.032) * pan;
        float drift_y = clamp((age - 0.3) * 0.012, -0.025, 0.025);
        p = clamp((uv - .5) / scale + .5 + vec2(drift_x, drift_y), vec2(0.015), vec2(0.985));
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
            // Ballroom chandelier swaying gently over polished misty dance floor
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
            // Rose doorway: moody twilight chiaroscuro slit (capped <= 0.54 so white rose-ember type stays razor-legible!)
            float slit_glow = exp(-length((p - vec2(0.58, 0.46)) * vec2(1.7, 0.72)) * 2.6) * 0.22;
            float beam = exp(-pow((p.x - 0.56 - (p.y - 0.45) * 0.38) * 3.2, 2.0)) * 0.15 * smoothstep(0.05, 0.95, p.y);
            float petal_drift = texture(layers, clamp(p + vec2(-age * 0.045, -age * 0.03) + wind * 2.0, 0.01, 0.99)).b;
            v = 0.075 + 0.10 * fog + b * 0.30 + slit_glow + beam;
            v = mix(v, 0.052 + 0.022 * fog, a * 0.88);
            v = mix(v, 0.042, petal_drift * 0.78);
            v += 0.12 * flakes(p, 22.0, 0.68);
            v = min(v, 0.54);
        }else if(plate==12){
            // Empty hallway floor POV: slanted window light across wooden boards & distant door glow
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
