#version 330

// Output pixels with row 0 at the top; the framebuffer is read back from row 0.
// u_unit is output width / 1920: sizes below are written for a 1920 wide picture.

const int BANDS = 48;
const float TAU = 6.28318530718;

uniform sampler2D u_composite;
uniform sampler2D u_titles;  // premultiplied
uniform vec2 u_resolution;
uniform float u_unit;

uniform float u_time;
uniform float u_kick;
uniform float u_kick_age;
uniform float u_energy;
uniform float u_outro;
uniform float u_intro;  // seconds of fade-in from black; 0 = off
uniform float u_spectrum[BANDS];

uniform vec2 u_eye;
uniform vec2 u_staff;
uniform vec2 u_bead;
uniform float u_iris;
uniform vec3 u_lines;  // inner, outer, half height
uniform float u_spark_top;

uniform float u_kick_glow;
uniform float u_ring_speed;
uniform float u_ring_reach;
uniform float u_ring_opacity;
uniform vec3 u_ring_colour;
uniform float u_ring_width;
uniform float u_ring_gate;
uniform float u_staff_glow;
uniform float u_sparks;

out vec3 out_colour;

float hash(ivec3 cell) {
    uvec3 v = uvec3(cell);
    uint h = v.x * 1597334673u ^ v.y * 3812015801u ^ v.z * 2798796415u;
    h = (h ^ (h >> 16u)) * 2246822519u;
    h = (h ^ (h >> 13u)) * 3266489917u;
    return float(h ^ (h >> 16u)) / 4294967295.0;
}

vec3 screen(vec3 base, vec3 light) {
    return 1.0 - (1.0 - base) * (1.0 - clamp(light, 0.0, 1.0));
}

float square(float x) {
    return x * x;
}

// Motes of light drifting up, one at most in each cell of a scrolling grid.
float sparks(vec2 p, float gate) {
    float size = 36.0 * u_unit;
    int column = int(floor(p.x / size));
    float speed = (18.0 + 26.0 * hash(ivec3(column, 0, 11))) * u_unit;
    float y = p.y + u_time * speed;
    int row = int(floor(y / size));
    if (hash(ivec3(column, row, 1)) >= 0.08 + 0.3 * gate) {
        return 0.0;
    }
    vec2 centre = (vec2(column, row) + 0.25
                   + 0.5 * vec2(hash(ivec3(column, row, 2)), hash(ivec3(column, row, 3)))) * size;
    centre.x += sin(u_time * 0.9 + TAU * hash(ivec3(column, row, 4))) * 0.2 * size;
    float radius = max(2.2 * u_unit, 1.0);
    float glint = 0.65 + 0.35 * sin(u_time * 3.0 + TAU * hash(ivec3(column, row, 5)));
    return exp(-square(distance(vec2(p.x, y), centre) / radius)) * glint
           * smoothstep(u_spark_top, u_spark_top + 60.0 * u_unit, p.y);
}

void main() {
    vec2 p = gl_FragCoord.xy;
    vec3 colour = clamp(texelFetch(u_composite, ivec2(p), 0).rgb, 0.0, 1.0);
    float gate = smoothstep(0.35, 0.7, u_energy);

    // Kick light: mostly lifts what is painted there, so the pupil stays dark.
    float eye_distance = distance(p, u_eye);
    float iris_light = exp(-square(eye_distance / (1.4 * u_iris)));
    vec3 iris_tone = colour * 1.1 + vec3(0.72, 0.80, 1.0) * 0.12;
    colour = screen(colour, iris_tone * u_kick_glow * u_kick * gate * iris_light);

    float staff_distance = distance(p, u_staff) / u_unit;
    float staff_light = exp(-square(staff_distance / 40.0))
                        * (1.0 - smoothstep(60.0, 80.0, staff_distance));
    colour = screen(colour, vec3(0.70, 0.55, 1.0) * u_staff_glow * u_kick * gate * staff_light);

    // Ring spreading from the eye
    float radius = u_iris + u_ring_speed * u_unit * u_kick_age;
    float reach = u_ring_reach * u_unit;
    float ring = exp(-square((eye_distance - radius) / max(u_ring_width * u_unit, 1.0)))
                 * u_ring_opacity * u_ring_gate * exp(-3.5 * u_kick_age) * gate
                 * (1.0 - smoothstep(0.75 * reach, reach, eye_distance));
    colour = screen(colour, u_ring_colour * ring);

    colour = screen(colour, vec3(0.70, 0.80, 1.0) * 0.85 * u_sparks * sparks(p, gate));

    // Titles stay as painted
    vec4 title = texture(u_titles, p / u_resolution);
    colour = title.rgb + colour * (1.0 - title.a);

    // Frequency lines mirrored from the bead, low bands nearest
    float along = abs(p.x - u_bead.x);
    if (along >= u_lines.x && along < u_lines.y) {
        float spacing = (u_lines.y - u_lines.x) / float(BANDS);
        float slot = (along - u_lines.x) / spacing;
        int band = min(int(slot), BANDS - 1);
        float thin = max(u_unit, 0.5);
        float line = 1.0 - smoothstep(thin, 2.0 * thin, abs(fract(slot) - 0.5) * spacing);
        float height = u_lines.z * u_spectrum[band];
        float cover = clamp(height - abs(p.y - u_bead.y) + 0.5, 0.0, 1.0);
        colour += vec3(0.62, 0.76, 1.0) * 0.7 * line * cover * gate;
    }

    // Outro: everything, titles and spectrum lines included, fades to black over the last seconds
    colour *= 1.0 - u_outro;

    // Intro: the whole picture builds up from black over the first seconds
    if (u_intro > 0.0) colour *= smoothstep(0.0, u_intro, u_time);

    out_colour = clamp(colour, 0.0, 1.0);
}
