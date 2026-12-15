#version 330

// One layer of the scene. All positions are in the layer's own pixels; every
// effect is switched off by leaving its uniform at zero.

const float TAU = 6.28318530718;
const float PI = 3.14159265359;

uniform sampler2D u_image;   // premultiplied
uniform sampler2D u_closed;  // second picture: shut eyes, or the look coming in
uniform float u_mix;         // share of the look coming in
uniform sampler2D u_stars;   // r star pixel, g random value per star
uniform vec2 u_size;
uniform float u_brightness;
uniform float u_opacity;
uniform float u_time;
uniform float u_gate;
uniform bool u_mist;
uniform bool u_light;          // screen or add: the layer is light, not paint

uniform float u_twinkle;
uniform vec4 u_iris;         // centre x, y, radius, seconds per turn
uniform vec4 u_galaxy;       // centre x, y, long radius, seconds per turn
uniform vec2 u_galaxy_shape; // short over long radius, long axis angle (radians)
uniform float u_blink;       // 0 open, 1 closed
uniform vec4 u_blink_shape;  // ellipse centre x, y, radius x, y
uniform vec4 u_cloth;        // start y, right limit, amplitude, wavelength
uniform float u_cloth_speed;
uniform vec2 u_shimmer;      // below y, amount
uniform vec4 u_twist_a;       // axis point x, y, axis direction x, y
uniform vec4 u_twist_b;       // phase (turns), range start, range end, fade
uniform float u_twist_c;      // pitch of the helix, pixels
uniform bool u_hollow;        // the undrawn part of a drawn layer is see-through, not dark
uniform bool u_shimmer_pale; // the water is white, not cyan
uniform float u_windows;     // how much the warm lit windows flicker
uniform vec3 u_wave;         // tip x, y, amount
uniform float u_ripple;
uniform float u_scroll;  // layer pixels slid sideways
uniform float u_gain;        // dims or lifts what the layer ends up showing
uniform float u_water;       // gain of the bright water while it takes its turn
uniform sampler2D u_order;   // r when a pixel is drawn, g vein, b halo
uniform vec2 u_draw;         // progress (past 1.1 whole), brightness of the undrawn
uniform vec3 u_tip_colour;   // the light at the tip of a stroke being drawn
uniform float u_tip;         // how lit that tip is: out where the stroke has stopped
uniform vec3 u_flow;        // tip x, y, amount
uniform vec3 u_flow_colour;  // what the streams add where the layer is already bright
uniform vec4 u_stream;       // direction x, y, speed in px a second, amount
uniform vec4 u_stream_shape; // gap between bands, sharpness, streak width, streak length
uniform vec3 u_stream_colour;
uniform vec4 u_spray;        // mouth x, y, width, drop size (px); size 0 is off
uniform float u_glow;        // a halo of the layer's own light around it
uniform float u_kick_ages[6]; // seconds since each of the last kicks
uniform vec4 u_planets[4];   // centre x, y, radius, seconds per turn
uniform int u_planet_count;
uniform float u_planet_painted[4];  // 1: turn the painted surface itself; 2: wrap u_surface
uniform sampler2D u_surface; // flat map of a whole planet (longitude across, latitude down)
uniform float u_hue;         // radians the hue turns
uniform bool u_halo;         // a drawn symbol: red is its line, alpha its halo
uniform vec3 u_halo_colour;
uniform vec3 u_halo_colour2;  // the rim colour of a two-colour symbol
uniform bool u_halo_two;
uniform float u_flare;    // 0..1: a symbol's wide glow while it swells
uniform float u_backing;  // how much a sprite darkens what is behind its strokes, 0..1
uniform vec4 u_eyes;         // two centres: x, y, x, y
uniform vec2 u_eye_size;     // radius x, y
uniform vec3 u_eye_tone;     // flare colour relative to the default gold (1 = gold)
uniform float u_eye_level;   // 0 out, 1 as painted, above 1 flaring

// A look spreading from a point: centre x, y and radius in output pixels, soft edge width
// (negative: the old look, gone inside the circle). A width of 0 is off.
uniform vec4 u_front;

in vec2 v_pixel;
in vec2 v_screen;
out vec4 out_colour;

float hash(ivec3 cell) {
    uvec3 v = uvec3(cell);
    uint h = v.x * 1597334673u ^ v.y * 3812015801u ^ v.z * 2798796415u;
    h = (h ^ (h >> 16u)) * 2246822519u;
    h = (h ^ (h >> 13u)) * 3266489917u;
    return float(h ^ (h >> 16u)) / 4294967295.0;
}

// Value noise in 0..1; time is the third axis, so it never loops.
float noise(vec3 p) {
    ivec3 i = ivec3(floor(p));
    vec3 f = fract(p);
    f = f * f * (3.0 - 2.0 * f);
    float near = mix(
        mix(hash(i), hash(i + ivec3(1, 0, 0)), f.x),
        mix(hash(i + ivec3(0, 1, 0)), hash(i + ivec3(1, 1, 0)), f.x), f.y);
    float far = mix(
        mix(hash(i + ivec3(0, 0, 1)), hash(i + ivec3(1, 0, 1)), f.x),
        mix(hash(i + ivec3(0, 1, 1)), hash(i + ivec3(1, 1, 1)), f.x), f.y);
    return mix(near, far, f.z);
}

// Turn the hue and keep the luminance.
vec3 turned(vec3 c, float angle) {
    float co = cos(angle), si = sin(angle);
    vec3 r = vec3(0.213 + 0.787 * co - 0.213 * si, 0.715 - 0.715 * co - 0.715 * si,
                  0.072 - 0.072 * co + 0.928 * si);
    vec3 g = vec3(0.213 - 0.213 * co + 0.143 * si, 0.715 + 0.285 * co + 0.140 * si,
                  0.072 - 0.072 * co - 0.283 * si);
    vec3 b = vec3(0.213 - 0.213 * co - 0.787 * si, 0.715 - 0.715 * co + 0.715 * si,
                  0.072 + 0.928 * co + 0.072 * si);
    return max(vec3(dot(c, r), dot(c, g), dot(c, b)), 0.0);
}

// One eye going out into its socket, or flaring with a halo and a streak.
vec3 eye(vec3 light, vec2 centre, float cover) {
    vec2 d = (v_pixel - centre) / u_eye_size;
    float core = exp(-pow(dot(d, d), 1.5));
    if (u_eye_level < 1.0) {
        vec3 socket = vec3(0.20, 0.12, 0.07) * cover;
        return mix(light, socket, core * (1.0 - u_eye_level));
    }
    vec2 wide = d / vec2(2.5, 2.2), thin = d / vec2(4.25, 0.44);
    vec3 add = vec3(1.0, 0.75, 0.31) * exp(-dot(wide, wide)) * 0.8
               + vec3(1.0, 0.90, 0.67) * exp(-dot(thin, thin)) * 0.7
               + vec3(1.0, 0.98, 0.90) * core;
    add = clamp(add * u_eye_tone * (u_eye_level - 1.0), 0.0, 1.0);
    return 1.0 - (1.0 - light) * (1.0 - add * cover);
}

// Sample at a moved position, filtered as if it had not moved.
vec4 fetch(sampler2D picture, vec2 at) {
    vec2 uv = v_pixel / u_size;
    return textureGrad(picture, at / u_size, dFdx(uv), dFdy(uv));
}

// A planet turning under its painted light: the soft light stays put, and a
// surface made on the sphere itself travels across it, so it never smears.
vec3 planet(vec3 light, vec4 body, float painted) {
    vec2 p = (v_pixel - body.xy) / body.z;
    float r = length(p);
    if (r >= 1.0) {
        return light;
    }
    vec3 normal = vec3(p, sqrt(1.0 - r * r));
    float tilt = 0.32;
    normal.xy = mat2(cos(tilt), -sin(tilt), sin(tilt), cos(tilt)) * normal.xy;
    float angle = TAU * u_time / body.w;
    vec3 at = vec3(normal.x * cos(angle) + normal.z * sin(angle), normal.y,
                   normal.z * cos(angle) - normal.x * sin(angle));
    vec3 soft_here = textureLod(u_image, v_pixel / u_size, log2(max(body.z / 5.0, 1.0))).rgb;
    if (painted > 1.5) {
        // The map wrapped round the globe, lit by the painting's own light and shade.
        vec2 uv = vec2(atan(at.x, at.z) / TAU + 0.5, asin(clamp(at.y, -1.0, 1.0)) / PI + 0.5);
        float detail = log2(max(float(textureSize(u_surface, 0).x) / (TAU * body.z), 1.0));
        vec3 map = textureLod(u_surface, uv, detail).rgb;
        vec3 mean = textureLod(u_surface, vec2(0.5), 20.0).rgb;
        // Only the light comes from the painting (blurred past its plates), so nothing
        // painted stays put on the turning surface, right out to the rim.
        vec3 lit = textureLod(u_image, v_pixel / u_size, log2(max(body.z / 3.0, 1.0))).rgb;
        vec3 wrapped = lit * clamp(map / max(mean, vec3(0.02)), 0.0, 3.0);
        return mix(light, wrapped, 1.0 - smoothstep(0.95, 1.0, r));
    }
    if (painted > 0.5) {
        // The painted surface travels round the globe; the painted light and shade stay.
        // Three copies a third of a turn apart, each weighted by how squarely it faces us,
        // so no point is ever taken from the squeezed edge of the painting.
        vec3 sum = vec3(0.0);
        float weights = 0.0;
        for (int k = 0; k < 3; k++) {
            float a = angle + TAU * float(k) / 3.0;
            vec3 on = vec3(normal.x * cos(a) + normal.z * sin(a), normal.y,
                           normal.z * cos(a) - normal.x * sin(a));
            float w = pow(max(on.z, 0.0), 4.0);
            vec2 from = mat2(cos(tilt), sin(tilt), -sin(tilt), cos(tilt)) * on.xy;
            vec2 source = body.xy + from * body.z;
            vec3 shade = textureLod(u_image, source / u_size, log2(max(body.z / 5.0, 1.0))).rgb;
            sum += w * clamp(fetch(u_image, source).rgb / max(shade, vec3(0.02)), 0.0, 3.0);
            weights += w;
        }
        vec3 turned = soft_here * sum / max(weights, 1e-4);
        return mix(light, turned, 1.0 - smoothstep(0.80, 0.98, r));
    }
    vec3 seed = at * 2.6 + body.x * 0.013;
    float land = noise(seed) + 0.5 * noise(seed * 2.3 + 7.1) + 0.25 * noise(seed * 5.1 + 3.7);
    float vein = pow(1.0 - abs(2.0 * noise(seed * 1.9 + 11.3) - 1.0), 7.0);
    vec3 soft = soft_here;
    vec3 turned_surface = soft * (0.35 + 0.75 * land) + soft * vec3(1.5, 1.15, 0.7) * vein;
    // The painted bright rim stays as it is.
    return mix(light, turned_surface, 1.0 - smoothstep(0.72, 0.98, r));
}

vec4 mist() {
    float soft = max(15.0, 0.2 * u_size.y);
    float edge = smoothstep(0.0, soft, v_pixel.y)
                 * (1.0 - smoothstep(u_size.y - soft, u_size.y, v_pixel.y));
    vec3 at = vec3(v_pixel.x / 240.0 - u_time * 0.12, v_pixel.y / 55.0, u_time * 0.05);
    float cloud = (noise(at) + 0.5 * noise(at * 2.03 + 19.1)) / 1.5;
    float density = smoothstep(0.28, 0.80, cloud) * edge;
    return vec4(vec3(0.45, 0.55, 0.75) * density, density);
}

// How much of a colour is the bright cyan water.
float river(vec3 light) {
    return smoothstep(0.60, 0.72, light.b) * smoothstep(0.37, 0.48, light.g)
           * (1.0 - smoothstep(0.55, 0.66, light.r));
}

// Drops thrown up from a cup's mouth, each on its own arc, gone once back inside.
vec4 spray() {
    vec4 sum = vec4(0.0);
    for (int i = 0; i < 34; i++) {
        float life = 1.5 + 1.1 * hash(ivec3(i, 1, 7));
        float cycle = u_time / life + hash(ivec3(i, 2, 7));
        int turn = int(floor(cycle));
        float age = fract(cycle) * life;
        vec2 start = u_spray.xy + vec2((hash(ivec3(i, turn, 11)) - 0.5) * u_spray.z,
                                       (hash(ivec3(i, turn, 13)) - 0.5) * 16.0);
        vec2 speed = vec2((hash(ivec3(i, turn, 17)) - 0.38) * 110.0,
                          -(75.0 + 105.0 * hash(ivec3(i, turn, 19))));
        float fall = 190.0;
        vec2 here = start + speed * age + vec2(0.0, 0.5 * fall * age * age);
        vec2 going = normalize(speed + vec2(0.0, fall * age));
        if (here.y > start.y + 6.0) continue;
        // It grows out of the wine and thins away at the end of its flight.
        float size = u_spray.w * (0.45 + 0.75 * hash(ivec3(i, turn, 23)))
                     * smoothstep(0.0, 0.12, age) * (1.0 - smoothstep(0.75, 1.0, age / life));
        if (size < 0.3) continue;
        vec2 arm = v_pixel - here;
        // A little longer along the way it flies.
        vec2 own = vec2(dot(arm, going) / 1.45, dot(arm, vec2(-going.y, going.x)));
        float inside = 1.0 - smoothstep(size - 0.8, size + 0.8, length(own));
        if (inside <= 0.0) continue;
        float shine = 1.0 - smoothstep(0.0, 0.75 * size, length(arm + vec2(0.3, 0.35) * size));
        vec3 wine = mix(vec3(0.50, 0.01, 0.14), vec3(0.92, 0.10, 0.30),
                        smoothstep(-size, size, arm.y));
        wine = mix(wine, vec3(1.0, 0.72, 0.85), shine);
        sum = vec4(wine, 1.0) * inside + sum * (1.0 - inside);
    }
    return sum;
}

void main() {
    if (u_spray.w > 0.0) {
        out_colour = spray() * vec4(vec3(min(u_gain, 1.2)), 1.0) * u_opacity;
        return;
    }
    if (u_mist) {
        out_colour = mist() * u_opacity;
        return;
    }
    vec2 at = v_pixel;
    at.x += u_scroll;

    if (u_ripple > 0.0) {
        vec2 drift = vec2(noise(vec3(v_pixel / 90.0, u_time * 0.18)),
                          noise(vec3(v_pixel / 90.0 + 31.0, u_time * 0.18))) - 0.5;
        at += drift * 2.0 * u_ripple;
    }
    if (u_cloth.z > 0.0) {
        float weight = smoothstep(u_cloth.x, mix(u_cloth.x, u_size.y, 0.5), v_pixel.y)
                       * (1.0 - smoothstep(u_cloth.y - 20.0, u_cloth.y, v_pixel.x));
        at.x += u_cloth.z * weight
                * sin(TAU * v_pixel.y / u_cloth.w - u_cloth_speed * u_time);
    }
    vec4 colour;
    if (u_twist_c > 0.0) {
        float along = dot(v_pixel - u_twist_a.xy, u_twist_a.zw);
        float zone = smoothstep(u_twist_b.y, u_twist_b.y + u_twist_b.w, along)
                     * (1.0 - smoothstep(u_twist_b.z - u_twist_b.w, u_twist_b.z, along));
        float p = fract(u_twist_b.x);
        // Two copies half a pitch apart, crossfaded, so the jump back never shows.
        float w = abs(1.0 - 2.0 * p);
        vec4 one = fetch(u_image, at + u_twist_a.zw * u_twist_c * p * zone);
        vec4 two = fetch(u_image, at + u_twist_a.zw * u_twist_c * fract(p + 0.5) * zone);
        colour = mix(two, one, w);
        colour = mix(fetch(u_image, at), colour, zone);
    } else {
        colour = fetch(u_image, at);
    }
    if (u_mix > 0.0) {
        colour = mix(colour, fetch(u_closed, at), u_mix);
    }

    if (u_iris.z > 0.0) {
        vec2 arm = v_pixel - u_iris.xy;
        float inside = 1.0 - smoothstep(0.9 * u_iris.z, u_iris.z, length(arm));
        float angle = TAU * u_time / u_iris.w;
        // Turned clockwise on screen: look up the point it came from.
        mat2 back = mat2(cos(angle), -sin(angle), sin(angle), cos(angle));
        colour = mix(colour, fetch(u_image, u_iris.xy + back * arm), inside);
    }
    if (u_galaxy.z > 0.0) {
        // A tilted disc turning on its own plane: opened to a circle, turned, pressed back,
        // so its outline stays where it was painted.
        float c = cos(u_galaxy_shape.y), s = sin(u_galaxy_shape.y);
        vec2 arm = mat2(c, -s, s, c) * (v_pixel - u_galaxy.xy);  // long axis along x
        arm.y /= u_galaxy_shape.x;
        // Whole while the galaxy lasts, fading only in the dark sky beyond its arms.
        float inside = 1.0 - smoothstep(0.72, 1.0, length(arm) / u_galaxy.z);
        float angle = TAU * u_time / u_galaxy.w;
        arm = mat2(cos(angle), -sin(angle), sin(angle), cos(angle)) * arm;
        arm.y *= u_galaxy_shape.x;
        colour = mix(colour, fetch(u_image, u_galaxy.xy + mat2(c, s, -s, c) * arm), inside);
    }
    if (u_blink > 0.0) {
        vec2 e = (v_pixel - u_blink_shape.xy) / u_blink_shape.zw;
        float inside = 1.0 - smoothstep(0.9, 1.0, length(e));
        float edge = 1.05 - 1.15 * u_blink;  // the lids come from top and bottom
        float lid = smoothstep(edge - 0.05, edge + 0.05, abs(e.y));
        colour = mix(colour, fetch(u_closed, v_pixel), inside * lid);
    }

    vec3 light = colour.rgb;
    if (u_halo) {
        // The line is mostly the colour itself, a little brighter than the halo.
        light = colour.r * mix(vec3(1.0), u_halo_colour, 0.8) * 1.15
                + colour.a * u_halo_colour * 1.2;
        if (u_halo_two) {
            vec3 line = mix(u_halo_colour, u_halo_colour2, clamp(colour.g / max(colour.r, 1e-4), 0.0, 1.0));
            light = colour.r * mix(vec3(1.0), line, 0.94) * 1.0
                    + colour.a * mix(u_halo_colour, u_halo_colour2, 0.65) * 0.8;
        }
    }
    if (u_flare > 0.0) {
        float wide = textureLod(u_image, v_pixel / u_size, 3.5).a;
        light += u_flare * 2.2 * wide * mix(u_halo_colour, u_halo_colour2, 0.5);
    }
    if (u_twinkle > 0.0) {
        vec2 star = texture(u_stars, at / u_size).rg;
        float speed = 1.2 + 2.0 * fract(star.g * 7.31);
        float swing = u_twinkle * star.r * sin(u_time * speed + star.g * TAU);
        light += light * swing * (swing > 0.0 ? 1.0 - light : vec3(1.0));
    }
    if (u_shimmer.y > 0.0 && v_pixel.y > u_shimmer.x) {
        // Only the bright cyan water, with glints running downstream.
        float water = river(light);
        float glint = noise(vec3(v_pixel.x / 14.0, v_pixel.y / 9.0 - u_time * 2.2,
                                 u_time * 0.4)) - 0.5;
        if (u_shimmer_pale) {
            // White falls: bright, and not as warm as the lit stone around them.
            vec3 pure = colour.rgb / max(colour.a, 0.001);
            water = smoothstep(0.55, 0.75, pure.b) * smoothstep(-0.28, -0.16, pure.b - pure.r);
        }
        light *= 1.0 + 2.0 * u_shimmer.y * glint * water * (0.5 + 0.5 * u_gate);
    }
    if (u_windows > 0.0) {
        // Warm, bright light only: each window flickers on its own, like a flame.
        vec3 pure = colour.rgb / max(colour.a, 0.001);
        float lit = smoothstep(0.8, 0.95, pure.r) * smoothstep(0.18, 0.35, pure.r - pure.b);
        float flame = noise(vec3(v_pixel.x / 7.0, v_pixel.y / 7.0, u_time * 1.5));
        light *= 1.0 + u_windows * (2.0 * flame - 1.0) * lit * (0.5 + 0.5 * u_gate);
    }
    if (u_water != 1.0 && v_pixel.y > u_shimmer.x) {
        light *= mix(1.0, u_water, river(colour.rgb));
        if (u_water > 1.0) {
            // Bright water throws its light on the banks around it.
            float around = 0.0;
            for (int i = 0; i < 16; i++) {
                float angle = TAU * float(i) / 8.0;
                float reach = i < 8 ? 5.0 : 11.0;
                around += river(fetch(u_image, at + reach * vec2(cos(angle), sin(angle))).rgb);
            }
            light += (u_water - 1.0) * 0.45 * around / 16.0 * colour.a * vec3(0.25, 0.75, 1.0);
        }
    }
    if (u_wave.z > 0.0) {
        light *= 1.0 + u_wave.z * sin(distance(v_pixel, u_wave.xy) * 0.025 - u_time * 1.6);
    }

    for (int i = 0; i < u_planet_count; i++) {
        light = planet(light, u_planets[i], u_planet_painted[i]);
    }
    if (u_flow.z > 0.0) {
        float out_ = distance(v_pixel, u_flow.xy);
        float wander = 6.0 * noise(vec3(v_pixel / 110.0, u_time * 0.25));
        float stream = pow(0.5 + 0.5 * sin(out_ * 0.028 - u_time * 6.0 + wander), 5.0);
        // Every kick sends its own pulse, which runs on while later ones follow.
        float pulse = 0.0;
        for (int i = 0; i < 6; i++) {
            float front = (out_ - u_kick_ages[i] * 900.0) / 70.0;
            pulse += exp(-front * front) * exp(-u_kick_ages[i] * 0.7);
        }
        float boost = u_flow.z * (stream * (0.4 + 1.2 * u_gate) + 1.8 * pulse * u_gate);
        // Brighter, and towards white where it was already bright.
        float lit = dot(light, vec3(0.3, 0.5, 0.2));
        light = light * (1.0 + 1.6 * boost) + boost * lit * lit * u_flow_colour;
    }

    if (u_stream.w > 0.0) {
        // Light travelling one way over the paint, which itself never moves.
        float along = dot(v_pixel, u_stream.xy) - u_time * u_stream.z;
        float lit = dot(light, vec3(0.3, 0.5, 0.2));
        float swing, bright;
        if (u_stream_shape.z > 0.0) {
            float across = dot(v_pixel, vec2(-u_stream.y, u_stream.x));
            vec2 cell = vec2(across / u_stream_shape.z, along / u_stream_shape.w);
            float n = 0.7 * noise(vec3(cell, u_time * 0.3))
                      + 0.3 * noise(vec3(cell * 2.1 + 5.3, u_time * 0.5));
            swing = (n - 0.5) * 2.0;
            bright = pow(smoothstep(0.45, 0.80, n), u_stream_shape.y);
        } else {
            bright = pow(0.5 + 0.5 * cos(TAU * along / u_stream_shape.x), u_stream_shape.y);
            swing = bright - 0.25;
        }
        light *= 1.0 + u_stream.w * swing;
        light += u_stream.w * bright * (0.25 * colour.a + lit) * u_stream_colour;
    }

    if (u_glow > 0.0) {
        vec3 around = textureLod(u_image, at / u_size, 4.0).rgb;
        for (int i = 0; i < 8; i++) {
            float angle = TAU * float(i) / 8.0;
            vec2 beside = at + 14.0 * vec2(cos(angle), sin(angle));
            around += textureLod(u_image, beside / u_size, 3.0).rgb;
        }
        light += u_glow * 1.4 * around / 9.0;
    }

    float undrawn = 1.0;
    if (u_draw.x < 1.1) {
        vec3 order = texture(u_order, v_pixel / u_size).rgb;
        float done = clamp((u_draw.x - order.r) / 0.025, 0.0, 1.0);
        light *= mix(u_draw.y, 1.0, done);
        if (u_hollow) undrawn = mix(u_draw.y, 1.0, done);
        if (u_draw.x > 0.0) {
            // The light at the tip of each stroke.
            float front = (u_draw.x - order.r - 0.012) / 0.018;
            float tip = u_tip * exp(-front * front) * min(order.g + order.b, 1.0);
            light = mix(light, u_tip_colour, tip);
        }
    }

    if (u_eye_size.x > 0.0 && u_eye_level != 1.0) {
        light = eye(eye(light, u_eyes.xy, colour.a), u_eyes.zw, colour.a);
    }

    if (u_hue != 0.0) {
        light = turned(light, u_hue);
    }

    // Paint stays premultiplied; light may brighten past its own coverage.
    vec3 ceiling = u_light ? vec3(1.0) : vec3(colour.a);
    vec3 shown = min(light * u_brightness, ceiling);
    if (u_gain > 1.0) {
        // Lifted towards full and never into it, so the bright strokes keep their shape.
        vec3 room = max(ceiling, vec3(0.001));
        shown = ceiling * (1.0 - pow(max(1.0 - shown / room, 0.0), vec3(u_gain)));
    } else if (u_gain < 1.0) {
        // Clipped channels turn grey when dimmed: scale them back together instead.
        vec3 bright = light * u_brightness;
        vec3 share = bright / max(ceiling, vec3(0.001));
        vec3 hued = bright / max(1.0, max(share.r, max(share.g, share.b)));
        shown = mix(shown, hued, clamp((1.0 - u_gain) * 4.0, 0.0, 1.0));
        shown = min(shown * u_gain, ceiling);
    }
    float cover = colour.a;
    if (u_backing > 0.0) {
        // only along the strokes: their own halo, spread wider
        cover = u_backing * clamp(textureLod(u_image, v_pixel / u_size, 2.5).a * 2.6, 0.0, 1.0);
    }
    out_colour = vec4(shown, cover) * undrawn * u_opacity;
    if (u_front.w != 0.0) {
        float soft = abs(u_front.w);
        float inside = 1.0 - smoothstep(u_front.z - soft, u_front.z, distance(v_screen, u_front.xy));
        out_colour *= u_front.w > 0.0 ? inside : 1.0 - inside;
    }
}
