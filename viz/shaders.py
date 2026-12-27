"""GLSL. Everything musical is placed by place(): time from now (s), row (0..1) and depth layer -> world position."""

LAYOUT = """
#version 410
#define PI 3.14159265
uniform mat4 cam;
uniform vec2 res;
uniform ivec2 mode;      // scene we come from, scene we go to
uniform float mixv;
uniform vec3 range;      // low key, high key, share of the height given to the drum lanes
uniform float clock;
uniform vec2 window;     // visible seconds before and after now
uniform float speed;
uniform vec2 plane;      // centre and height of the flat roll

float row(float pitch, float lane) {
    if (lane >= 0.) return range.z * (lane + .5) / 7.6;
    return range.z + (1. - range.z) * (pitch - range.x + .5) / (range.y - range.x + 1.);
}
float rowSize(float lane) {
    return lane >= 0. ? range.z / 7.6 : (1. - range.z) / (range.y - range.x + 1.);
}
vec3 placeIn(int m, float u, float q, float z) {
    if (m == 0) return vec3(u * speed - 1.75, (q - .5) * plane.y + plane.x, z * .02);
    if (m == 1) {                                                     // disc: one turn is 13 s, now is at the top
        float a = PI / 2. - u * 2. * PI / 13., r = .75 + q * 2.3;
        return vec3(cos(a) * r * 1.25, sin(a) * r, z * .16);
    }
    if (m == 2) {                                                     // tunnel: pitch goes round, drums at the bottom
        float a = -PI / 2. - 2. * PI * (q - range.z * .5) * .97 + sin(clock * .23) * .25;
        float r = 2.5 - z * .12;
        return vec3(cos(a) * r * 1.3, sin(a) * r + .05, -max(u, -1.5) * 4.6);
    }
    if (m == 3) return vec3((q - .5) * 9.2, -1.75 + z * .1, 1.6 - max(u, -1.2) * 3.2);     // highway
    return vec3(u * speed * 1.1 - 1.3, (q - .5) * 4.2 + .1, z * 1.4);                      // oblique layers
}
vec3 place(float u, float q, float z) {
    float m = mixv;
    if ((mode.x == 3) != (mode.y == 3)) {
        // The highway is a mirror image of the other scenes. Turned all at once it would be seen edge-on, so turn it like a page.
        float k = clamp((u + window.x) / (window.x + window.y), 0., 1.);
        m = smoothstep(0., 1., clamp(mixv * 2.2 - k * 1.2, 0., 1.));
    }
    return mix(placeIn(mode.x, u, q, z), placeIn(mode.y, u, q, z), m);
}
float edge(float u) {
    return smoothstep(-window.x, -window.x * .55, u) * (1. - smoothstep(window.y * .72, window.y, u));
}
"""

NOTE_V = LAYOUT + """
in vec2 corner;          // 0..1 along, -1..1 across
in vec4 time_;           // start, end (from now), pitch, lane
in vec4 look;            // velocity, layer, half height in rows, curve row
in vec3 color;
uniform sampler2D curves;
out vec2 uv; out float u; flat out vec2 span; flat out vec3 col; flat out float vel; out float vis;
void main() {
    float a = clamp(corner.x, 0., 1.);
    span = time_.xy;
    u = mix(time_.x, time_.y, a);
    // only build the part inside the window, so long notes keep their resolution
    float lo = max(time_.x, -window.x), hi = min(time_.y, window.y);
    u = mix(lo, max(hi, lo), a);
    float f = clamp((u - time_.x) / max(time_.y - time_.x, 1e-4), 0., 1.);
    vec2 c = texture(curves, vec2((f * 95. + .5) / 96., (look.w + .5) / float(textureSize(curves, 0).y))).rg;
    float q = row(time_.z + (time_.w < 0. ? c.g : 0.), time_.w);
    q += corner.y * look.z * c.r * rowSize(time_.w);
    vis = edge(u); uv = vec2(f, corner.y); col = color; vel = look.x;
    gl_Position = cam * vec4(place(u, q, look.y), 1.);
}
"""
NOTE_F = """
#version 410
in vec2 uv; in float u; flat in vec2 span; flat in vec3 col; flat in float vel; in float vis;
uniform float light;
uniform vec3 paper;
out vec4 o;
void main() {
    float pu = max(length(vec2(dFdx(u), dFdy(u))), 1e-6), pv = max(length(vec2(dFdx(uv.y), dFdy(uv.y))), 1e-6);
    vec2 d = vec2(min(u - span.x, span.y - u) / pu, (1. - abs(uv.y)) / pv);      // pixels to the edges
    float r = min(min(.5 / pv, 9.), .5 * (span.y - span.x) / pu);
    vec2 k = max(vec2(r) - d, 0.);
    float sd = r - length(k);
    if (k.x == 0. || k.y == 0.) sd = min(d.x, d.y);
    float cover = clamp(sd + .5, 0., 1.);
    float line = 1. - smoothstep(1., 2.2, sd);
    bool playing = span.x <= 0. && span.y > 0.;
    float done = clamp(.5 - u / pu, 0., 1.);                                    // this bit has been played
    float age = max(-span.x, 0.), since = max(-span.y, 0.);
    float flash = playing ? exp(-age * 5.) : 0.;
    float hot = playing ? 1. : exp(-since * 4.5);
    vec3 c; float a;
    if (light > .5) {
        vec3 ahead = mix(mix(paper, col, .22 + .2 * vel), col, line * .75);
        vec3 past = mix(paper, col, .5 + .5 * hot);
        c = mix(ahead, past, done);
        c = mix(c, vec3(1.), flash * .15 * done);
        a = 1.;
    } else {
        vec3 ahead = mix(col * (.10 + .16 * vel), col * .75, line);
        vec3 past = col * mix(.34, 1.25 + .9 * flash, hot) + vec3(.55) * flash;
        past += col * line * .25;
        c = mix(ahead, past, done);
        a = .94;
    }
    o = vec4(c, 1.) * a * cover * vis;
}
"""

LINE_V = LAYOUT + """
in vec2 corner;
in vec4 ends;            // u0, row0, u1, row1
in vec4 style;           // layer, width in px, alpha, 1 = fades at the window's edges
in vec3 color;
out vec4 c; out float side; flat out float wide;
void main() {
    float a = corner.x, b = a < .5 ? a + .01 : a - .01;
    vec2 p = mix(ends.xy, ends.zw, a), n = mix(ends.xy, ends.zw, b);
    vec4 A = cam * vec4(place(p.x, p.y, style.x), 1.), B = cam * vec4(place(n.x, n.y, style.x), 1.);
    vec2 d = (B.xy / max(B.w, .05) - A.xy / max(A.w, .05)) * res * (a < .5 ? 1. : -1.);
    d = length(d) > 1e-5 ? normalize(d) : vec2(1., 0.);
    wide = style.y * .5 + 1.;
    side = corner.y * wide;
    A.xy += vec2(-d.y, d.x) * side * 2. / res * A.w;
    gl_Position = A;
    c = vec4(color, style.z * (style.w > .5 ? edge(p.x) : 1.));
}
"""
LINE_F = """
#version 410
in vec4 c; in float side; flat in float wide; out vec4 o;
void main() { o = vec4(c.rgb, 1.) * c.a * clamp(wide - abs(side), 0., 1.); }
"""

# Sprites sit on a placed point, or directly on the screen (kind 3 and 4: rain, given in pixels).
SPRITE_V = LAYOUT + """
in vec2 corner;
in vec4 at;              // u, row, layer, kind
in vec4 shape;           // size px, age 0..1, dx px, dy px
in vec4 color;
out vec2 p; out vec4 c; flat out vec2 k;
void main() {
    p = corner; c = color; k = vec2(at.w, shape.y);
    if (at.w > 2.5) {
        vec2 s = at.w < 3.5 ? vec2(1.4, shape.x) : vec2(shape.x, shape.x * .3);
        gl_Position = vec4(((at.xy + corner * s) / res * 2. - 1.) * vec2(1., -1.), 0., 1.);
        return;
    }
    vec4 q = cam * vec4(place(at.x, at.y, at.z), 1.);
    q.xy += (corner * shape.x + shape.zw) * 2. / res * q.w;
    gl_Position = q;
}
"""
SPRITE_F = """
#version 410
in vec2 p; in vec4 c; flat in vec2 k; out vec4 o;
uniform float light;
void main() {
    float d = length(p), a;
    if (k.x < .5) a = pow(max(1. - d, 0.), 2.4);                                                    // glow
    else if (k.x < 1.5) { float w = mix(.20, .03, k.y); a = smoothstep(w, 0., abs(d - (1. - w))); } // ring
    else if (k.x < 2.5) a = 1. - smoothstep(.6, 1., d);                                             // spark
    else if (k.x < 3.5) a = (p.y * .5 + .5) * (1. - p.x * p.x);                                     // falling drop
    else { float w = .16; a = smoothstep(w, 0., abs(d - (1. - w))); }                               // ripple
    a *= c.a;
    o = vec4(c.rgb * a, light > .5 || k.x > 2.5 ? a : 0.);      // additive on dark themes
}
"""

TEXT_V = LAYOUT + """
in vec2 corner;
uniform vec4 box;        // x, y, w, h in px (y down); relative to the anchor when anchored
uniform vec4 anchor;     // u, row, layer, 1 = use it
uniform vec2 crop;
out vec2 uv;
void main() {
    vec2 t = vec2(mix(crop.x, crop.y, corner.x), corner.y * .5 + .5);
    uv = t;
    vec2 p = box.xy + vec2(t.x, t.y) * box.zw;
    if (anchor.w > .5) {
        vec4 q = cam * vec4(place(anchor.x, anchor.y, anchor.z), 1.);
        p += (q.xy / q.w * vec2(.5, -.5) + .5) * res;
    }
    gl_Position = vec4((p / res * 2. - 1.) * vec2(1., -1.), 0., 1.);
}
"""
TEXT_F = """
#version 410
in vec2 uv; uniform sampler2D tex; uniform vec4 tint; uniform float rgba; out vec4 o;
void main() {
    vec4 t = texture(tex, uv);
    o = rgba > .5 ? vec4(t.rgb * t.a, t.a) * tint.a : vec4(tint.rgb, 1.) * t.r * tint.a;
}
"""

QUAD_V = """
#version 410
in vec2 corner; out vec2 uv;
void main() { uv = vec2(corner.x, corner.y * .5 + .5); gl_Position = vec4(corner.x * 2. - 1., corner.y, 0., 1.); }
"""
BACK_F = """
#version 410
in vec2 uv; out vec4 o; uniform vec3 top, bottom; uniform float kick, light;
void main() {
    vec3 c = mix(bottom, top, smoothstep(0., 1., uv.y));
    float d = length((uv - vec2(.5, .45)) * vec2(1.2, 1.));
    c *= light > .5 ? 1. - .06 * d + .015 * kick : 1. + (.55 + .5 * kick) * (.5 - d);
    o = vec4(max(c, 0.), 1.);
}
"""
DOWN_F = """
#version 410
in vec2 uv; out vec4 o; uniform sampler2D tex; uniform float cut;
void main() {
    vec2 h = .5 / vec2(textureSize(tex, 0)) * 2.;
    vec3 c = texture(tex, uv).rgb * 4.;
    c += texture(tex, uv + h).rgb + texture(tex, uv - h).rgb;
    c += texture(tex, uv + h * vec2(1., -1.)).rgb + texture(tex, uv + h * vec2(-1., 1.)).rgb;
    o = vec4(max(c / 8. - cut, 0.), 1.);
}
"""
UP_F = """
#version 410
in vec2 uv; out vec4 o; uniform sampler2D tex;
void main() {
    vec2 h = 1. / vec2(textureSize(tex, 0));
    vec3 c = vec3(0.);
    for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++)
        c += texture(tex, uv + h * vec2(x, y)).rgb * float((2 - abs(x)) * (2 - abs(y)));
    o = vec4(c / 16., 1.);
}
"""
FINAL_F = """
#version 410
in vec2 uv; out vec4 o;
uniform sampler2D scene, bloom, hud;
uniform float glow, clock, water, fade, kick, dither;       // water: height of the puddle's edge, 0 = none
uniform vec3 deep;
float hash(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233)) + clock * 7.13) * 43758.5453); }
void main() {
    vec2 p = uv; float wet = 0.;
    if (uv.y < water) {
        float d = (water - uv.y) / max(water, .01);
        p.y = water + (water - uv.y) * 1.9;
        p.x += (sin(uv.y * 210. + clock * 2.6) + sin(uv.y * 87. - clock * 1.7)) * .0022 * (.3 + 2. * d);
        wet = 1.;
        vec3 r = texture(scene, p).rgb + texture(bloom, p).rgb * glow;
        r = mix(deep, r, .34 * (1. - .9 * d));
        r += deep * .9 * smoothstep(.02, 0., d);
        o.rgb = r;
    } else o.rgb = texture(scene, p).rgb + texture(bloom, p).rgb * glow;
    vec4 h = texture(hud, uv);
    vec3 c = o.rgb * (1. - h.a) + h.rgb;
    vec3 x = max(c - .8, 0.);
    c = min(c, .8) + .2 * (1. - exp(-x / .2 * .6));
    c = mix(12.92 * c, 1.055 * pow(max(c, 1e-5), vec3(1. / 2.4)) - .055, step(.0031308, c));
    c = c * fade + (hash(gl_FragCoord.xy) + hash(gl_FragCoord.yx + 71.7) - 1.) * dither;
    o = vec4(c, 1.);
}
"""
