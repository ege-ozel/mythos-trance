#version 330

uniform mat3 u_matrix;  // layer pixels -> output pixels, row 0 at the top
uniform vec2 u_size;    // layer size in its own pixels
uniform vec2 u_output;

in vec2 in_corner;
out vec2 v_pixel;
out vec2 v_screen;  // output pixels, row 0 at the top

void main() {
    v_pixel = in_corner * u_size;
    vec3 screen = u_matrix * vec3(v_pixel, 1.0);
    v_screen = screen.xy / screen.z;  // z is 1 unless the layer is tilted in depth
    gl_Position = vec4(screen.xy / u_output * 2.0 - screen.z, 0.0, screen.z);
}
