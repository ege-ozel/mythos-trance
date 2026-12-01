#version 330

// One layer of the scene. All positions are in the layer's own pixels; every
// effect is switched off by leaving its uniform at zero.

const float TAU = 6.28318530718;

uniform sampler2D u_image;   // premultiplied
uniform sampler2D u_closed;  // second picture for blinking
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
uniform float u_blink;       // 0 open, 1 closed
uniform vec4 u_blink_shape;  // ellipse centre x, y, radius x, y
uniform vec4 u_cloth;        // start y, right limit, amplitude, wavelength
uniform float u_cloth_speed;
uniform vec2 u_shimmer;      // below y, amount
uniform vec3 u_wave;         // tip x, y, amount
uniform float u_ripple;
uniform float u_hue;         // radians the hue turns
uniform bool u_halo;         // a drawn symbol: red is its line, alpha its halo
uniform vec3 u_halo_colour;

in vec2 v_pixel;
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

// Sample at a moved position, filtered as if it had not moved.
vec4 fetch(sampler2D picture, vec2 at) {
    vec2 uv = v_pixel / u_size;
    return textureGrad(picture, at / u_size, dFdx(uv), dFdy(uv));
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

void main() {
    if (u_mist) {
        out_colour = mist() * u_opacity;
        return;
    }
    vec2 at = v_pixel;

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
    vec4 colour = fetch(u_image, at);

    if (u_iris.z > 0.0) {
        vec2 arm = v_pixel - u_iris.xy;
        float inside = 1.0 - smoothstep(0.9 * u_iris.z, u_iris.z, length(arm));
        float angle = TAU * u_time / u_iris.w;
        // Turned clockwise on screen: look up the point it came from.
        mat2 back = mat2(cos(angle), -sin(angle), sin(angle), cos(angle));
        colour = mix(colour, fetch(u_image, u_iris.xy + back * arm), inside);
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
    }
    if (u_twinkle > 0.0) {
        vec2 star = texture(u_stars, at / u_size).rg;
        float speed = 1.2 + 2.0 * fract(star.g * 7.31);
        float swing = u_twinkle * star.r * sin(u_time * speed + star.g * TAU);
        light += light * swing * (swing > 0.0 ? 1.0 - light : vec3(1.0));
    }
    if (u_shimmer.y > 0.0 && v_pixel.y > u_shimmer.x) {
        // Only the bright cyan water, with glints running downstream.
        float water = smoothstep(0.60, 0.72, light.b) * smoothstep(0.37, 0.48, light.g)
                      * (1.0 - smoothstep(0.55, 0.66, light.r));
        float glint = noise(vec3(v_pixel.x / 14.0, v_pixel.y / 9.0 - u_time * 2.2,
                                 u_time * 0.4)) - 0.5;
        light *= 1.0 + 2.0 * u_shimmer.y * glint * water * (0.5 + 0.5 * u_gate);
    }
    if (u_wave.z > 0.0) {
        light *= 1.0 + u_wave.z * sin(distance(v_pixel, u_wave.xy) * 0.025 - u_time * 1.6);
    }

    if (u_hue != 0.0) {
        light = turned(light, u_hue);
    }

    // Paint stays premultiplied; light may brighten past its own coverage.
    vec3 ceiling = u_light ? vec3(1.0) : vec3(colour.a);
    out_colour = vec4(min(light * u_brightness, ceiling), colour.a) * u_opacity;
}
