#version 330

uniform sampler2D u_image;  // premultiplied
uniform vec2 u_size;
uniform float u_brightness;
uniform float u_opacity;

in vec2 v_pixel;
out vec4 out_colour;

void main() {
    vec4 colour = texture(u_image, v_pixel / u_size);
    out_colour = vec4(min(colour.rgb * u_brightness, vec3(1.0)), colour.a) * u_opacity;
}
