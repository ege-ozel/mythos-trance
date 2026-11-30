"""Draws one video frame of a scene on an offscreen GPU context."""
from pathlib import Path

import moderngl
import numpy as np

from visualizer.audio import FrameFeatures
from visualizer.scene import Scene
from visualizer.stars import star_map

_SHADERS = Path(__file__).parent / "shaders"


class Engine:
    def __init__(self, scene: Scene):
        height, width = scene.image.shape[:2]
        self._size = (width, height)
        self._ctx = moderngl.create_standalone_context(require=330)
        with self._ctx:
            self._program = self._ctx.program(
                vertex_shader=(_SHADERS / "quad.vert").read_text(encoding="utf-8"),
                fragment_shader=(_SHADERS / "scene.frag").read_text(encoding="utf-8"))
            corners = np.array([-1, -1, 1, -1, -1, 1, 1, 1], dtype="f4")
            self._quad = self._ctx.buffer(corners.tobytes())
            self._vao = self._ctx.vertex_array(self._program, [(self._quad, "2f", "in_position")])
            stars = self._texture(star_map(scene.image))
            stars.filter = (moderngl.NEAREST, moderngl.NEAREST)  # one value per star
            self._textures = [self._texture(scene.image), self._texture(scene.masks), stars]
            self._colour = self._ctx.renderbuffer(self._size, components=3)
            self._target = self._ctx.framebuffer(color_attachments=[self._colour])

            self._set(u_image=0, u_masks=1, u_stars=2, u_resolution=self._size,
                      u_eye=scene.eye, u_staff=scene.staff, u_bead=scene.bead,
                      u_iris=scene.iris_radius,
                      u_lines=(scene.spectrum["inner"], scene.spectrum["outer"],
                               scene.spectrum["half_height"]))
            self._set(**{f"u_{name}": value for name, value in scene.effects.items()})

    def _texture(self, pixels: np.ndarray):
        texture = self._ctx.texture(self._size, pixels.shape[2],
                                    np.ascontiguousarray(pixels).tobytes(), alignment=1)
        texture.repeat_x = texture.repeat_y = False
        texture.filter = (moderngl.LINEAR, moderngl.LINEAR)
        return texture

    def _set(self, **uniforms):
        for name, value in uniforms.items():
            self._program[name].value = value

    def render(self, time: float, features: FrameFeatures, outro: float = 0.0) -> np.ndarray:
        """Return the frame at `time` as (H, W, 3) uint8, top row first."""
        with self._ctx:
            self._set(u_time=time, u_kick=features.kick, u_kick_age=features.kick_age,
                      u_bass=features.bass, u_energy=features.energy, u_outro=outro)
            self._program["u_spectrum"].write(
                np.asarray(features.spectrum, dtype="f4").tobytes())
            for unit, texture in enumerate(self._textures):
                texture.use(location=unit)
            self._target.use()
            self._vao.render(moderngl.TRIANGLE_STRIP)
            data = self._target.read(components=3, alignment=1)
        width, height = self._size
        return np.frombuffer(data, dtype=np.uint8).reshape(height, width, 3)

    def close(self) -> None:
        if self._ctx is None:
            return
        with self._ctx:
            for resource in (self._vao, self._quad, self._target, self._colour,
                             *self._textures, self._program):
                resource.release()
        self._ctx.release()
        self._ctx = None

    def __enter__(self) -> "Engine":
        return self

    def __exit__(self, *exc) -> None:
        self.close()
