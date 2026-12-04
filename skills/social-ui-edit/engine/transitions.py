# [Modified by Gemini - 2026-12-04] Packaged for Gainmotion Skill #05 (social-ui-edit)
"""GPU transitions between two composed scenes, in 4:3 design space."""
from graphics import SCREEN, gl


FRAGMENT = """#version 330
in vec2 uv;
out vec4 color;
uniform sampler2D outgoing;
uniform int effect;
uniform float progress, turn;
const vec2 aspect = vec2(1.33333333, 1.);
bool onPage(vec2 p) {return all(greaterThanEqual(p,vec2(0))) && all(lessThanEqual(p,aspect));}
vec3 paper(vec2 p) {return texture(outgoing, clamp(p/aspect,0.,1.)).rgb;}
void main() {
    vec2 pos = uv * aspect;
    float t = progress;
    if (effect == 1) {
        // Inverse orthographic projection of a page wrapped around a diagonal cylinder.
        vec2 n = normalize(vec2(.87,1.));
        float radius = .105;
        float axis = mix(dot(aspect,n)+.001, -radius-.04, t);
        float d = dot(pos,n) - axis;
        vec2 foot = pos - n*d;
        vec2 reverse = foot + n*(3.141593*radius-d);
        if(d <= 0. && onPage(reverse)) {
            float light = .93 - .12*exp(d/.055);
            color=vec4(mix(vec3(.98,.966,.947),paper(reverse),.14)*light,1.);
        } else if(d <= 0.) {
            color=vec4(paper(pos),1.);
        } else if(d < radius) {
            float angle = asin(clamp(d/radius,0.,1.));
            vec2 back = foot + n*radius*(3.141593-angle);
            vec2 front = foot + n*radius*angle;
            if(onPage(back)) {
                float light = .79 + .19*sin(angle);
                color=vec4(mix(vec3(1.,.982,.956),paper(back),.19)*light,1.);
            } else if(onPage(front)) {
                color=vec4(paper(front)*(.72+.28*cos(angle)),1.);
            } else color=vec4(0.,0.,0.,.17*exp(-d/.12));
        } else color=vec4(0.,0.,0.,.23*exp(-(d-radius)/.035)*(1.-t));
    } else {
        vec2 v=(uv-.5)*aspect;
        float r = mix(.837,.435,t);
        float angle = (effect==3 ? turn : 3.141593)*t;
        vec2 src=mat2(cos(angle),-sin(angle),sin(angle),cos(angle))*v;
        src=src/(aspect*mix(1.,.82,t))+.5;
        src=1.-abs(mod(src,2.)-1.);
        float alpha=(1.-smoothstep(r-.001,r+.001,length(v)))*(1.-smoothstep(.65,1.,t));
        color=vec4(texture(outgoing,src).rgb*alpha,alpha);
    }
}
"""


class Transitions:
    def __init__(self, canvas):
        self.program = canvas.ctx.program(vertex_shader=SCREEN, fragment_shader=FRAGMENT)
        self.va = canvas.ctx.vertex_array(self.program, [(canvas.quad, "2f", "corner")])

    def draw(self, texture, effect, progress, turn=0):
        texture.use(0)
        self.program["effect"] = effect
        self.program["progress"] = progress
        self.program["turn"] = turn
        self.va.render(gl.TRIANGLE_STRIP)
