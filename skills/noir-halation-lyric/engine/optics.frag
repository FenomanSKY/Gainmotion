#version 330
// [Modified by Gemini - 2026-12-05] Extended 35mm darkroom optics: 2D blurVec, split-prism ghosting,
// soft anamorphic letterbox gate, optical iris vignette, warmth halation tone-shift, 6-mode inversions.
in vec2 uv;
out vec4 color;
uniform sampler2D letters,haloNear,haloFar,cinema,stockNoise;
uniform vec3 bg,ink,halation,warm;
uniform float clock,frame,grain,strength,burn,burnDir,gain,white,breath;
uniform vec2 blurVec;
uniform float splitPrism,letterbox,irisVignette,warmth,gateWeave;
uniform int inverse,hasPlate,wrapText;
uniform vec2 size;

float hash(vec2 p){
    vec3 q=fract(vec3(p.xyx)*vec3(.1031,.11369,.13787));
    q+=dot(q,q.yzx+19.19);
    return fract((q.x+q.y)*q.z);
}
float field(vec2 p){
    vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f);
    return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);
}
vec3 masks(vec2 p){
    if(wrapText==1) p.x=fract(p.x);
    if(wrapText==2) p.y=fract(p.y);
    if(p.x<0. || p.x>1. || p.y<0. || p.y>1.) return vec3(0.);
    return vec3(texture(letters,p).r,texture(haloNear,p).r,texture(haloFar,p).r);
}
void main(){
    // Subtle 35mm projector gate weave (< 1.4px organic drift, never jittery!)
    vec2 weave = gateWeave > 0.001
        ? vec2(sin(clock * 2.9) * 0.9, cos(clock * 2.1 + 1.3) * 1.2) * gateWeave / size
        : vec2(0.0);
    vec2 p = uv + weave;

    float radial=1.-dot(p-.5,p-.5);
    float haze=texture(stockNoise,(p*vec2(7.,4.8)+vec2(clock*.35,-clock*.21))/256.).r;
    vec2 phase=fract(frame*vec2(.129,.731));
    float stock=texture(stockNoise,(floor(p*size)+.5)/256.+phase).r;
    float clump=texture(stockNoise,p*vec2(63.,47.)/256.+phase.yx).r;
    float density=grain*((stock-.5)*.77+(clump-.5)*.64);
    vec3 base=bg+(.002*radial+.003*haze)+density;
    base+=breath*(.002+.0031*sin(clock*3.7)+.005*(haze-.5));
    if(hasPlate==1){
        vec3 plate_col = texture(cinema, clamp(p, 0.0, 1.0)).rgb;
        if(splitPrism > 0.01){
            vec2 po = vec2(0.014 * splitPrism, 0.004 * splitPrism);
            vec3 pL = texture(cinema, clamp(p - po, 0.0, 1.0)).rgb;
            vec3 pR = texture(cinema, clamp(p + po, 0.0, 1.0)).rgb;
            plate_col = mix(plate_col, plate_col * 0.65 + (pL + pR) * 0.24, splitPrism * 0.72);
        }
        base = plate_col + density * 1.8;
    }

    // 2D directional optical motion blur (horizontal whip-pan OR vertical 35mm projector roll!)
    vec3 mask=masks(p);
    float bmag = length(blurVec);
    if(bmag > 0.7){
        mask=vec3(0.);
        vec2 bstep = blurVec / size;
        for(int i=0;i<13;i++){
            float f=float(i)/12.-.5;
            mask+=masks(p + f * bstep) * (1.-abs(f)*1.2);
        }
        mask/=8.8;
    }

    // Double-exposure anamorphic split-prism text ghosting (for intimate duet / memories)
    vec3 ghostAura = vec3(0.0);
    if(splitPrism > 0.01){
        vec2 off = vec2(0.018 * splitPrism, 0.005 * splitPrism * sin(clock * 1.8));
        vec3 mL = masks(p - off);
        vec3 mR = masks(p + off);
        vec3 cyanTint = vec3(0.76, 0.91, 0.96);
        vec3 roseTint = vec3(0.95, 0.84, 0.80);
        ghostAura = (cyanTint * (mL.x * 0.22 + mL.y * 0.26) + roseTint * (mR.x * 0.22 + mR.y * 0.26)) * splitPrism;
    }

    // Dynamic darkroom halation color shift: -1 icy slate <-> 0 winter cyan <-> +1 champagne-rose ember
    vec3 targetHalo = warmth >= 0.0
        ? mix(halation, vec3(0.90, 0.69, 0.62), clamp(warmth, 0.0, 1.0))
        : mix(halation, vec3(0.68, 0.78, 0.90), clamp(-warmth, 0.0, 1.0));
    vec3 emission = mix(vec3(.90,.90,.89), targetHalo, .30 + 0.14 * abs(warmth));
    vec3 aura = emission * (mask.y * .81 + mask.z * 1.16) * strength + ghostAura;
    vec3 rgb = base + (1. - base) * (1. - exp(-aura));
    rgb = mix(rgb, ink, clamp(mask.x, 0., 1.));

    // Optical darkroom enlarger iris vignette (keeps edges living charcoal, never dead black)
    if(irisVignette > 0.005){
        float d = length((uv - 0.5) * vec2(1.18, 1.0));
        float iv = smoothstep(0.84, 0.28, d);
        rgb = mix(rgb, max(bg + density * 1.2, rgb * 0.34), (1.0 - iv) * irisVignette);
    }

    // Soft feathered anamorphic cinema gate letterbox (textured darkroom matte >= luma 13)
    if(letterbox > 0.002){
        float edge = min(uv.y, 1.0 - uv.y);
        float gate = smoothstep(letterbox - 0.005, letterbox + 0.004, edge);
        vec3 matte_bar = bg * 1.04 + density * 1.1 + vec3(0.004);
        rgb = mix(matte_bar, rgb, gate);
    }

    if(burn>0.){
        float x=burnDir>0.?p.x:1.-p.x;
        float distance=1.-x + .15*(p.y-.55)+.18*(field(p*vec2(2.5,3.)+vec2(clock*.14,0.))-.5);
        float front=burn*burn*1.94-distance;
        float fog=smoothstep(-.17,.38,front)*smoothstep(0.,.15,burn);
        vec3 burnWarm = mix(warm, vec3(0.90, 0.70, 0.64), clamp(warmth, 0.0, 1.0) * 0.55);
        vec3 leak=mix(vec3(.355,.40,.397),burnWarm,smoothstep(-.08,.61,front));
        leak=mix(leak,vec3(.993,.986,.982),smoothstep(.38,1.04,front));
        rgb=mix(rgb,leak+density*.28,fog);
    }

    rgb=mix(bg+density,rgb,gain);

    // 6-mode cinema darkroom inversions: 1=whole, 2=left, 3=right, 4=top, 5=bottom, 6=radial iris
    float splitX=smoothstep(.5-9./1440.,.5+9./1440.,p.x);
    float splitY=smoothstep(.5-9./1080.,.5+9./1080.,p.y);
    float radInv=smoothstep(.38,.26,length((p-.5)*vec2(1.33,1.)));
    float inversion = 0.0;
    if(inverse==1) inversion = 1.0;
    else if(inverse==2) inversion = 1.0 - splitX;
    else if(inverse==3) inversion = splitX;
    else if(inverse==4) inversion = 1.0 - splitY;
    else if(inverse==5) inversion = splitY;
    else if(inverse==6) inversion = radInv;
    rgb=mix(rgb,1.-rgb,inversion);

    rgb=mix(rgb,vec3(.992,.990,.989)+density*.13,white);
    color=vec4(clamp(rgb,0.,1.),1.);
}
