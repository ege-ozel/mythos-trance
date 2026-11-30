#version 330

// Coordinates are image pixels with row 0 at the top: gl_FragCoord.y is used as
// the row index and the framebuffer is read back from row 0.

const int BANDS = 48;
const float TAU = 6.28318530718;

uniform sampler2D u_image;
uniform sampler2D u_masks;  // r nebula, g sky, b fog, a title lock
uniform vec2 u_resolution;

uniform float u_time;
uniform float u_kick;
uniform float u_kick_age;
uniform float u_bass;
uniform float u_energy;
uniform float u_outro;
uniform float u_spectrum[BANDS];

uniform vec2 u_eye;
uniform vec2 u_staff;
uniform vec2 u_bead;
uniform float u_iris;
uniform vec3 u_lines;  // inner, outer, half height

uniform float u_flow_px;
uniform float u_bass_flow_px;
uniform float u_bass_glow;
uniform float u_star_twinkle;
uniform float u_eye_breath;
uniform float u_breath_period;
uniform float u_fog_opacity;
uniform float u_kick_glow;
uniform float u_ring_speed;
uniform float u_ring_reach;
uniform float u_ring_opacity;
uniform float u_staff_glow;

out vec3 out_colour;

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

float fbm(vec3 p) {
    return (noise(p) + 0.5 * noise(p * 2.03 + 19.1)) / 1.5;
}

float luminance(vec3 c) {
    return dot(c, vec3(0.2126, 0.7152, 0.0722));
}

vec3 screen(vec3 base, vec3 light) {
    return 1.0 - (1.0 - base) * (1.0 - clamp(light, 0.0, 1.0));
}

float square(float x) {
    return x * x;
}

void main() {
    vec2 p = gl_FragCoord.xy;
    vec4 masks = texture(u_masks, p / u_resolution);
    float nebula = masks.r;
    float gate = smoothstep(0.35, 0.7, u_energy);
    float bass = u_bass * gate;

    // 1. Nebula flow
    vec2 drift = vec2(fbm(vec3(p / 150.0, u_time * 0.11)),
                      fbm(vec3(p / 150.0 + 37.0, u_time * 0.11))) - 0.5;
    vec2 offset = clamp(drift * 2.6, -1.0, 1.0)
                  * (u_flow_px + u_bass_flow_px * bass) * nebula;
    vec2 q = p + offset;
    vec3 colour = texture(u_image, q / u_resolution).rgb;

    // 3. Star detection happens on the picture before any light is added
    float around = 0.0;
    for (int i = 0; i < 8; i++) {
        float angle = TAU * float(i) / 8.0;
        around += luminance(texture(u_image, (q + 4.0 * vec2(cos(angle), sin(angle)))
                                             / u_resolution).rgb);
    }
    float star = smoothstep(0.08, 0.25, luminance(colour) - around / 8.0);

    // 2. Nebula brightness
    colour *= 1.0 + u_bass_glow * bass * nebula;

    // 3. Star twinkle, each star with its own phase and speed
    float phase = noise(vec3(q / 11.0, 3.0)) * TAU * 3.0;
    float speed = 1.2 + 2.0 * noise(vec3(q / 23.0, 9.0));
    colour *= 1.0 + u_star_twinkle * star * masks.g * sin(u_time * speed + phase);

    float eye_distance = distance(p, u_eye);

    // 4. Eye breath
    float breath = 0.5 + 0.5 * sin(TAU * u_time / u_breath_period);
    float halo = square(smoothstep(2.5 * u_iris, 0.0, eye_distance));
    colour = screen(colour, vec3(0.45, 0.40, 1.0) * u_eye_breath * breath * halo);

    // 5. Fog
    float mist = fbm(vec3(p * vec2(1.0 / 260.0, 1.0 / 90.0) - vec2(u_time * 0.045, 0.0),
                          u_time * 0.03));
    float density = smoothstep(0.32, 0.78, mist) * masks.b * u_fog_opacity;
    colour = screen(colour, vec3(0.45, 0.55, 0.75) * density);

    // 6. Kick light at the eye and the staff
    float iris_light = exp(-square(eye_distance / (1.4 * u_iris)));
    colour = screen(colour, vec3(0.72, 0.80, 1.0) * u_kick_glow * u_kick * gate * iris_light);
    float staff_distance = distance(p, u_staff);
    float staff_light = exp(-square(staff_distance / 40.0))
                        * (1.0 - smoothstep(60.0, 80.0, staff_distance));
    colour = screen(colour, vec3(0.75, 0.85, 1.0) * u_staff_glow * u_kick * gate * staff_light);

    // 7. Ring spreading from the eye
    float radius = u_iris + u_ring_speed * u_kick_age;
    float ring = exp(-square((eye_distance - radius) / 5.0))
                 * u_ring_opacity * exp(-3.5 * u_kick_age) * gate
                 * (1.0 - smoothstep(0.75 * u_ring_reach, u_ring_reach, eye_distance));
    colour = screen(colour, vec3(0.70, 0.80, 1.0) * ring);

    // 8. Frequency lines mirrored from the bead, low bands nearest
    float along = abs(p.x - u_bead.x);
    if (along >= u_lines.x && along < u_lines.y) {
        float spacing = (u_lines.y - u_lines.x) / float(BANDS);
        float slot = (along - u_lines.x) / spacing;
        int band = min(int(slot), BANDS - 1);
        float line = 1.0 - smoothstep(1.0, 2.0, abs(fract(slot) - 0.5) * spacing);
        float height = u_lines.z * u_spectrum[band];
        float cover = clamp(height - abs(p.y - u_bead.y) + 0.5, 0.0, 1.0);
        colour += vec3(0.62, 0.76, 1.0) * 0.7 * line * cover * gate;
    }

    // 9. Outro
    colour *= 1.0 - 0.4 * u_outro;

    // 10. Titles stay exactly as painted
    vec3 source = texelFetch(u_image, ivec2(p), 0).rgb;
    out_colour = mix(clamp(colour, 0.0, 1.0), source, masks.a);
}
