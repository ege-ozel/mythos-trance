"""Composites a layered scene into video frames on an offscreen GPU context."""
from dataclasses import replace
from pathlib import Path

import moderngl
import numpy as np

from visualizer.assets import add_shadow
from visualizer.audio import PULSES, FrameFeatures, gate
from visualizer.colours import Colours
from visualizer.motion import Flight, Pose, pose
from visualizer.power import drive, halo, presence, response
from visualizer.scene import Layer, Scene
from visualizer.stars import star_map
from visualizer.veins import drawing_order

_SHADERS = Path(__file__).parent / "shaders"
_SPARK_TOP = 750 / 941  # sparks stay below this share of the height
_MOST_PLANETS = 4  # as many as layer.frag holds
_PLAIN = dict(u_mist=False, u_light=False, u_twinkle=0.0, u_iris=(0, 0, 0, 1), u_galaxy=(0, 0, 0, 1),
              u_galaxy_shape=(1, 0), u_blink=0.0,
              u_blink_shape=(0, 0, 1, 1), u_cloth=(0, 0, 0, 1), u_cloth_speed=0.0,
              u_shimmer=(0, 0), u_shimmer_pale=False, u_hollow=False, u_twist_a=(0, 0, 0, 0), u_twist_b=(0, 0, 0, 0), u_twist_c=0.0, u_windows=0.0, u_wave=(0, 0, 0), u_ripple=0.0, u_hue=0.0, u_halo=False, u_backing=0.0, u_flare=0.0,
              u_mix=0.0, u_flow=(0, 0, 0), u_planet_count=0,
              u_water=1.0, u_gain=1.0, u_glow=0.0, u_flow_colour=(0.5, 0.75, 1.0),
              u_stream=(0, 0, 0, 0), u_stream_shape=(1, 1, 0, 1), u_stream_colour=(1.0, 1.0, 1.0), u_spray=(0, 0, 0, 0),
              u_scroll=0.0, u_draw=(2.0, 1.0), u_tip_colour=(0.75, 0.94, 1.0), u_tip=1.0,
              u_eyes=(0, 0, 0, 0), u_eye_size=(0, 0), u_eye_level=1.0, u_eye_tone=(1.0, 1.0, 1.0))
_HALO = (150, 175, 255)  # when the scene has no colours of its own
_BLEND = {
    "normal": (moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA),
    "screen": (moderngl.ONE, moderngl.ONE_MINUS_SRC_COLOR),
    "add": (moderngl.ONE, moderngl.ONE),
    "backed": (moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA),  # light that first dims what is under it
}


def _shift(x: float, y: float) -> np.ndarray:
    return np.array([[1.0, 0, x], [0, 1.0, y], [0, 0, 1.0]])


def _stretch(x: float, y: float) -> np.ndarray:
    return np.diag([x, y, 1.0])


def _turn(degrees: float) -> np.ndarray:
    """Clockwise on screen, because y points down."""
    c, s = np.cos(np.radians(degrees)), np.sin(np.radians(degrees))
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])


def _placement(layer: Layer) -> np.ndarray:
    return _shift(*layer.target) @ _stretch(layer.scale, layer.scale) @ _shift(
        -layer.origin[0], -layer.origin[1])


def _tilted(x: float, y: float, pitch: float, yaw: float, focal: float) -> np.ndarray:
    """A flat picture at (x, y) turned out of the screen's plane, seen in perspective."""
    a, b = np.radians(pitch), np.radians(yaw)
    r = (np.array([[np.cos(b), 0, np.sin(b)], [0, 1, 0], [-np.sin(b), 0, np.cos(b)]])
         @ np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]]))
    plane = np.array([[r[0, 0], r[0, 1], 0], [r[1, 0], r[1, 1], 0],
                      [r[2, 0] / focal, r[2, 1] / focal, 1.0]])
    return _shift(x, y) @ plane @ _shift(-x, -y)


def _floated(layer: Layer, matrix: np.ndarray, time: float) -> tuple:
    """A symbol adrift in depth: tumbling, coming nearer and going back. Matrix and brightness."""
    float_ = layer.effects["float"]
    seed = float_["seed"]
    turn = 2 * np.pi * (time / (19.0 + 14.0 * seed) + seed)
    near = float(np.clip(float_["near"] + float_.get("drift", 0.2) * np.sin(turn), 0.0, 1.0))
    small, large = float_.get("size", (0.55, 1.3))
    size = small + (large - small) * near
    x, y, _ = matrix @ (*layer.origin, 1.0)
    pitch = float_.get("tilt", 40.0) * np.sin(2 * np.pi * (time / (13.0 + 9.0 * seed) + 2 * seed))
    yaw = float_.get("tilt", 40.0) * np.sin(2 * np.pi * (time / (17.0 + 11.0 * seed) + 3 * seed))
    grown = _shift(x, y) @ _stretch(size, size) @ _shift(-x, -y) @ matrix
    return _tilted(x, y, pitch, yaw, 160.0) @ grown, 0.55 + 0.6 * near


def _ringed(layer: Layer, matrix: np.ndarray, time: float) -> tuple:
    """A symbol riding a tilted ring that has real depth. Matrix, brightness, and whether it is
    on the near side."""
    ring = layer.effects["ring"]
    angle = 2 * np.pi * (ring["at"] + time / ring["turn"])
    z = float(np.sin(angle))  # -1 the far side, 1 the near side
    seen = 1.0 / (1.0 - ring["depth"] * z)  # perspective: what is near is larger and wider apart
    x = ring["centre"][0] + ring["radius"][0] * np.cos(angle) * seen
    y = ring["centre"][1] + ring["radius"][1] * z * seen
    size = ring.get("size", 1.0) * seen
    here = matrix @ (*layer.origin, 1.0)
    placed = _shift(x, y) @ _stretch(size, size) @ _shift(-here[0], -here[1]) @ matrix
    yaw = ring.get("yaw", 50.0) * np.cos(angle)  # each disc turns with the ring
    low, high = ring.get("light", (0.3, 1.15))
    return _tilted(x, y, 0.0, yaw, 160.0) @ placed, low + (high - low) * (z + 1) / 2, z > 0


def _ease(x: float) -> float:
    x = min(max(x, 0.0), 1.0)
    return x * x * (3.0 - 2.0 * x)


def _at_moment(events: dict, time: float) -> tuple:
    """(how much of the symbol shows, how far it has swelled), each 0..1.

    At a part's start the unchosen fade in 2 s; a chosen one swells for 4 s and fades as it
    peaks. Near the part's end they all come back, one after another, over 7 s. A short part
    runs the leaving faster, never quicker than a second or two.
    """
    for start, end in events["parts"]:
        back = end - 2.0 + 0.12 * events["number"]
        if not start <= time < back + 7.0:
            continue
        if time >= back:
            return _ease((time - back) / 7.0), 0.0
        since = (time - start) / min(max((end - start - 2.0) / 7.0, 0.6), 1.0)
        if events["spot"] is None:
            return 1.0 - _ease(since / 2.0), 0.0
        return 1.0 - _ease((since - 4.0) / 3.0), _ease(since / 4.5)
    return 1.0, 0.0


def _motion(layer: Layer, move: Pose) -> np.ndarray:
    """What a pose does on the canvas, around the layer's pivot."""
    x, y, _ = _placement(layer) @ (*layer.pivot, 1.0)
    # A tilted plane turns along its ellipse: opened out to a circle, turned, pressed back.
    return (_shift(x + move.dx, y + move.dy) @ _stretch(1.0, move.tilt) @ _turn(move.angle)
            @ _stretch(1.0, 1.0 / move.tilt) @ _stretch(move.scale * move.squeeze, move.scale)
            @ _shift(-x, -y))


class Engine:
    def __init__(self, scene: Scene, size: tuple[int, int] = (1920, 1080)):
        self._scene = scene
        self._size = size
        self.intro_seconds = 0.0  # render.py sets it: fade in from black over this many seconds
        self._by_name = {layer.name: layer for layer in scene.layers}
        self._to_output = _stretch(size[0] / scene.canvas[0], size[1] / scene.canvas[1])
        self._resources = []
        self._ctx = moderngl.create_standalone_context(require=330)
        with self._ctx:
            self._layer_program = self._program("layer.vert", "layer.frag")
            self._post_program = self._program("quad.vert", "post.frag")
            self._layer_quad = self._quad(self._layer_program, "in_corner",
                                          [0, 0, 1, 0, 0, 1, 1, 1])
            self._post_quad = self._quad(self._post_program, "in_position",
                                         [-1, -1, 1, -1, -1, 1, 1, 1])
            self._textures = {layer.name: [self._texture(image) for image in layer.images]
                              for layer in scene.layers}
            for layer in scene.layers:
                if "scroll" in layer.effects:  # slides sideways for ever, wrapping round
                    for texture in self._textures[layer.name]:
                        texture.repeat_x = True
            self._stars = {}
            for layer in scene.layers:
                if "twinkle" in layer.effects:
                    stars = self._texture(star_map(layer.images[0][..., :3]), mipmaps=False)
                    stars.filter = (moderngl.NEAREST, moderngl.NEAREST)  # one value per star
                    self._stars[layer.name] = stars
            self._orders = {
                layer.name: self._texture(
                    drawing_order(layer.images[0], layer.effects["draw"]["tip"],
                                  layer.effects["draw"].get("straight", False)), mipmaps=False)
                for layer in scene.layers if "draw" in layer.effects}
            self._surfaces = {}  # per layer: the one planet map it wraps (planets.surface)
            for layer in scene.layers:
                for planet in layer.effects.get("planets", ()):
                    if "surface_pixels" in planet:
                        surface = self._texture(planet["surface_pixels"])
                        surface.repeat_x = True
                        self._surfaces[layer.name] = surface
            self._titles = self._texture(add_shadow(scene.titles, scene.title_shadow, scene.title_keep),
                                         mipmaps=False)

            composite = self._keep(self._ctx.texture(size, 4, dtype="f2"))
            composite.filter = (moderngl.NEAREST, moderngl.NEAREST)
            self._composite = composite
            self._composite_target = self._keep(
                self._ctx.framebuffer(color_attachments=[composite]))
            colour = self._keep(self._ctx.renderbuffer(size, components=3))
            self._target = self._keep(self._ctx.framebuffer(color_attachments=[colour]))
            self._set_scene_uniforms()
        self._places = self._symbol_places()

    @property
    def scene(self) -> Scene:
        return self._scene

    @property
    def size(self) -> tuple[int, int]:
        return self._size

    def _keep(self, resource):
        self._resources.append(resource)
        return resource

    def _program(self, vertex: str, fragment: str):
        return self._keep(self._ctx.program(
            vertex_shader=(_SHADERS / vertex).read_text(encoding="utf-8"),
            fragment_shader=(_SHADERS / fragment).read_text(encoding="utf-8")))

    def _quad(self, program, attribute: str, corners: list):
        buffer = self._keep(self._ctx.buffer(np.array(corners, dtype="f4").tobytes()))
        return self._keep(self._ctx.vertex_array(program, [(buffer, "2f", attribute)]))

    def _texture(self, pixels: np.ndarray, mipmaps: bool = True):
        height, width = pixels.shape[:2]
        texture = self._keep(self._ctx.texture(
            (width, height), pixels.shape[2], np.ascontiguousarray(pixels).tobytes(),
            alignment=1))
        texture.repeat_x = texture.repeat_y = False
        if mipmaps:  # layers are drawn much smaller than painted
            texture.build_mipmaps()
            texture.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR)
        else:
            texture.filter = (moderngl.LINEAR, moderngl.LINEAR)
        return texture

    @staticmethod
    def _set(program, **uniforms) -> None:
        for name, value in uniforms.items():
            program[name].value = value

    def _set_scene_uniforms(self) -> None:
        scene, (width, height) = self._scene, self._size
        sx, sy = width / scene.canvas[0], height / scene.canvas[1]
        self._set(self._layer_program, u_image=0, u_closed=1, u_stars=2, u_order=3, u_surface=4, u_output=self._size)
        self._set(self._post_program, u_composite=0, u_titles=1, u_resolution=self._size,
                  u_unit=width / 1920, u_bead=(scene.bead[0] * sx, scene.bead[1] * sy),
                  u_iris=scene.iris_radius * sx,
                  u_lines=(scene.spectrum["inner"] * sx, scene.spectrum["outer"] * sx,
                           scene.spectrum["half_height"] * sy),
                  u_spark_top=_SPARK_TOP * height)
        self._set(self._post_program,
                  **{f"u_{name}": float(value) for name, value in scene.accents.items()})
        self._set(self._post_program, u_ring_colour=(0.50, 0.68, 1.0), u_ring_width=5.0, u_ring_gate=1.0)

    def _set_ring(self, looks: dict | None) -> None:
        """The shock ring takes the colour of the layer marked `ring_colour` (its current look), with its width."""
        for layer in self._scene.layers:
            config = layer.effects.get("ring_colour")
            if not config or not layer.looks or "variants" not in layer.looks:
                continue
            going, coming, share, _ = (looks or {}).get(layer.name, (0, 0, 0.0, 1.0))
            variants = layer.looks["variants"]

            def tone(variant):
                stops = variant.get("stops")
                if not stops:
                    return np.array([0.5, 0.68, 1.0])
                mid, bright = np.array(stops[-2][1], float), np.array(stops[-1][1], float)
                return (config.get("bright", 0.5) * bright + (1 - config.get("bright", 0.5)) * mid) / 255

            colour = tone(variants[going]) * (1 - share) + tone(variants[coming]) * share
            low, high = config.get("only_above", (0.0, 0.0))  # rings only while the song's loudness is above this
            share = float(np.clip((self._intensity - low) / max(high - low, 1e-6), 0.0, 1.0)) if high > low else 1.0
            self._set(self._post_program, u_ring_colour=tuple(float(c) for c in colour),
                      u_ring_width=float(config.get("width", 5.0)),
                      u_ring_gate=share * share * (3.0 - 2.0 * share))
            return

    def _symbol_places(self) -> dict:
        """How far out each drawn symbol sits: 0 the nearest to the eye, 1 the farthest."""
        symbols = [layer for layer in self._scene.layers if "halo" in layer.effects and "half" not in layer.effects]
        if not symbols:
            return {}
        name, point = self._scene.anchors["eye"]
        eye = (_placement(self._by_name[name]) @ (*point, 1.0))[:2]
        reach = np.array([np.linalg.norm(eye - layer.target) for layer in symbols])
        places = (reach - reach.min()) / max(np.ptp(reach), 1e-6)
        return {layer.name: float(place) for layer, place in zip(symbols, places)}

    def _tone(self, name: str, colours: Colours | None) -> tuple:
        """The colour of one drawn symbol, 0..1: its share of the gradient."""
        tone = np.array(_HALO if colours is None else colours.main, float)
        if colours is not None and colours.ramp is not None:
            steps = np.linspace(0.0, 1.0, len(colours.ramp))
            tone = np.array([np.interp(self._places[name], steps, channel)
                             for channel in colours.ramp.T])
        return tuple(float(part) / 255 for part in tone)

    def _matrices(self, time: float, features: FrameFeatures, travel: dict | None = None,
                  swell: dict | None = None):
        """Per layer: layer pixels -> canvas, and the pose that got it there."""
        poses = {layer.name: pose(layer.motions, time, features) for layer in self._scene.layers}
        matrices = {}
        self._moments = {}  # symbols at a special moment: (share shown, share swelled)
        self._near = set()  # ring symbols on the near side: painted after what they pass before
        for layer in self._scene.layers:
            matrix = _motion(layer, poses[layer.name]) @ _placement(layer)
            if layer.follow:
                leader = self._by_name[layer.follow]
                matrix = _motion(leader, poses[leader.name]) @ matrix
            gone = (travel or {}).get(layer.name)
            if gone and gone[0] > 0.0:
                matrix = self._travelled(layer, matrix, matrices, gone[0])
            grown = (swell or {}).get(layer.name, 0.0)
            if grown > 0.0:  # swells about its own origin
                size = 1.0 + grown * (layer.effects["swell"]["size"] - 1.0)
                x, y, _ = matrix @ (*layer.origin, 1.0)
                matrix = _shift(x, y) @ _stretch(size, size) @ _shift(-x, -y) @ matrix
            if "ring" in layer.effects:
                matrix, lit, near = _ringed(layer, matrix, time)
                poses[layer.name] = replace(poses[layer.name],
                                            brightness=poses[layer.name].brightness * lit)
                if near:
                    self._near.add(layer.name)
            if layer.effects.get("near"):
                self._near.add(layer.name)
            if "float" in layer.effects:
                matrix, poses_brightness = _floated(layer, matrix, time)
                poses[layer.name] = replace(poses[layer.name],
                                            brightness=poses[layer.name].brightness * poses_brightness)
            if "events" in layer.effects:
                events = layer.effects["events"]
                shown, swell_ = _at_moment(events, time)
                self._moments[layer.name] = (shown, swell_)
                if swell_ > 0.0:  # grows about its centre while it glides to open sky
                    x, y, w = matrix @ (*layer.origin, 1.0)
                    x, y = x / w, y / w
                    size = 1.0 + swell_ * (events["size"] - 1.0)
                    to = events["spot"]
                    matrix = (_shift(x + swell_ * (to[0] - x), y + swell_ * (to[1] - y))
                              @ _stretch(size, size) @ _shift(-x, -y) @ matrix)
                    poses[layer.name] = replace(poses[layer.name],
                                                brightness=poses[layer.name].brightness * (1 + 0.6 * swell_))
            if self._scene.camera:
                leader = self._by_name[layer.follow] if layer.follow else layer
                matrix = self._seen(leader.effects.get("depth", 0.0), time) @ matrix
            matrices[layer.name] = matrix
        return matrices, poses

    def _in_order(self) -> list:
        """Back to front: a near ring symbol moves up to just after the layer its ring goes round."""
        layers = [layer for layer in self._scene.layers if layer.name not in self._near]
        near = [layer for layer in self._scene.layers if layer.name in self._near]
        if near:
            names = [layer.name for layer in layers]
            def closeness(one):  # the ring's own line first, then the far symbols before the near
                ring = one.effects.get("ring")
                return -2.0 if ring is None else np.sin(2 * np.pi * (ring["at"] + self._clock / ring["turn"]))

            round_ = near[0].effects.get("half") or near[0].effects["ring"]["round"]
            at = names.index(round_) + 1
            layers[at:at] = sorted(near, key=closeness)
        return layers

    def _seen(self, depth: float, time: float) -> np.ndarray:
        """2.5D: what the drifting camera does to a flat plane `depth` near (0 = fixed to the screen)."""
        if not depth:
            return np.eye(3)
        camera = self._scene.camera
        turn = 2 * np.pi * time / camera["period"]
        dx = camera["sway"][0] * np.sin(turn) * depth
        dy = camera["sway"][1] * np.sin(2 * turn) * depth
        # never below 1, so the drifting plane's own edges stay outside the frame
        size = 1.0 + camera["dolly"] * depth * (0.5 - 0.5 * np.cos(turn))
        x, y = camera["centre"]
        return _shift(x + dx, y + dy) @ _stretch(size, size) @ _shift(-x, -y)

    def _travelled(self, layer: Layer, matrix: np.ndarray, matrices: dict,
                   share: float) -> np.ndarray:
        """Carry a layer's centre `share` of the way to a point on another layer, shrinking it."""
        travel = layer.effects["travel"]
        here = matrix @ (*layer.origin, 1.0)
        there = matrices[travel["layer"]] @ (*travel["to"], 1.0)
        centre = here[:2] + share * (there[:2] - here[:2])
        size = 1.0 + share * (travel.get("size", 0.5) - 1.0)
        move = np.array([[size, 0.0, centre[0] - size * here[0]],
                         [0.0, size, centre[1] - size * here[1]],
                         [0.0, 0.0, 1.0]])
        return move @ matrix

    def _draw(self, layer: Layer, matrix: np.ndarray, image: int, brightness: float,
              blink: float = 0.0, hue: float = 0.0, look: tuple | None = None,
              shine: float = 1.0, drawn: tuple = (2.0, 1.0), turn: float = 1.0,
              level: float | None = None, appear: float = 1.0) -> None:
        mix, opacity = 0.0, layer.opacity * appear
        if look:
            image, other, mix, shown = look
            opacity *= shown
            self._textures[layer.name][other].use(location=1)
        if self._moments.get(layer.name, (1.0, 0.0))[0] <= 0.0:
            return
        texture = self._textures[layer.name][image]
        if "solid" in layer.effects:  # redrawn every frame: it turns and changes form
            texture.write(np.ascontiguousarray(layer.effects["solid"].draw(self._clock)).tobytes())
            texture.build_mipmaps()
        uniforms = dict(_PLAIN, u_size=texture.size, u_brightness=brightness,
                        u_opacity=opacity, u_mix=mix,
                        u_hue=float(np.radians(layer.tint * hue)), u_gate=self._loud)
        effects = layer.effects
        uniforms["u_halo"] = "halo" in effects
        uniforms["u_halo_two"] = "palette" in effects
        shown, swell_ = self._moments.get(layer.name, (1.0, 0.0))
        uniforms["u_backing"] = effects.get("backing", 0.0) * (1.0 - swell_)
        uniforms["u_flare"] = swell_
        uniforms["u_opacity"] *= shown  # opacity only for leaving and coming back
        if "palette" in effects:
            centre, rim = (tuple(part / 255 for part in tone) for tone in effects["palette"])
            uniforms["u_halo_colour2"] = rim
        if "halo" in effects:
            uniforms["u_halo_colour"] = (centre if "palette" in effects
                                         else self._tone(layer.name, self._colours))
        if "eyes" in effects:
            first, second = effects["eyes"]["at"]
            uniforms.update(u_eyes=(*first, *second), u_eye_size=tuple(effects["eyes"]["radius"]),
                            u_eye_level=shine,
                            u_eye_tone=tuple(c / g for c, g in zip(effects["eyes"].get("colour", (1.0, 0.75, 0.31)), (1.0, 0.75, 0.31))))
        if "scroll" in effects:  # px a second, plus px a beat while the kick runs steadily
            scroll = effects["scroll"]
            uniforms["u_scroll"] = float((scroll["calm"] * self._clock + scroll["rush"] * self._rush)
                                         % layer.images[0].shape[1])
        if "twinkle" in effects:
            uniforms["u_twinkle"] = effects["twinkle"]
            self._stars[layer.name].use(location=2)
        if "iris" in effects:
            iris = effects["iris"]
            uniforms["u_iris"] = (*iris["center"], iris["radius"], iris["turn"])
        if "blink" in effects and len(self._textures[layer.name]) > 1:
            shape = effects["blink"]
            uniforms["u_blink"] = blink
            uniforms["u_blink_shape"] = (*shape["center"], *shape["radius"])
            self._textures[layer.name][1].use(location=1)
        if "cloth" in effects:
            cloth = effects["cloth"]
            uniforms["u_cloth"] = (cloth["from_y"], cloth["right_x"], cloth["amplitude"],
                                   cloth["wavelength"])
            uniforms["u_cloth_speed"] = cloth["speed"]
        if "shimmer" in effects:
            uniforms["u_shimmer"] = (effects["shimmer"]["below_y"], effects["shimmer"]["amount"])
            uniforms["u_shimmer_pale"] = bool(effects["shimmer"].get("pale"))
        if "windows" in effects:
            uniforms["u_windows"] = effects["windows"]
        if "light_wave" in effects:
            wave = effects["light_wave"]
            uniforms["u_wave"] = (*wave["tip"], wave["amount"])
        if "turns" in effects:
            if effects["turns"].get("part") == "water":
                uniforms["u_water"] = turn
            else:
                uniforms["u_gain"] = turn
        if "draw" in effects:
            uniforms["u_draw"] = drawn[:2]
            uniforms["u_hollow"] = bool(effects["draw"].get("hollow"))
            if len(drawn) > 2:  # this drawing has a tip colour of its own
                uniforms["u_tip_colour"] = tuple(part / 255 for part in drawn[2])
            uniforms["u_tip"] = drawn[3] if len(drawn) > 3 else 1.0
            self._orders[layer.name].use(location=3)
        if "flow" in effects:
            flow = effects["flow"]
            uniforms["u_flow"] = (*flow["tip"], flow["amount"])
            if "colour" in flow:
                uniforms["u_flow_colour"] = tuple(part / 255 for part in flow["colour"])
        if "stream" in effects:
            # Light running one way: bands ("gap") or streaks ("grain": [width, length]).
            stream = effects["stream"]
            x, y = np.array(stream["dir"], float) / np.hypot(*stream["dir"])
            uniforms["u_stream"] = (float(x), float(y), stream["speed"], stream["amount"])
            uniforms["u_stream_shape"] = (stream.get("gap", 1.0), stream.get("sharp", 1.0),
                                          *stream.get("grain", (0.0, 1.0)))
            uniforms["u_stream_colour"] = tuple(part / 255 for part in stream.get("colour", (255, 255, 255)))
        if "spray" in effects:
            spray = effects["spray"]
            uniforms["u_spray"] = (*spray["at"], spray["width"], spray["size"])
        if "galaxy" in effects:
            galaxy = effects["galaxy"]
            uniforms["u_galaxy"] = (*galaxy["at"], galaxy["radius"], galaxy["period"])
            uniforms["u_galaxy_shape"] = (galaxy.get("tilt", 1.0), np.radians(galaxy.get("axis", 0.0)))
        if "planets" in effects:
            planets = effects["planets"][:_MOST_PLANETS]
            uniforms["u_planet_count"] = len(planets)
            packed = np.zeros((_MOST_PLANETS, 4), "f4")
            for number, planet in enumerate(planets):
                packed[number] = (*planet["at"], planet["radius"], planet["period"])
            self._layer_program["u_planets"].write(packed.tobytes())
            painted = np.zeros(_MOST_PLANETS, "f4")
            painted[:len(planets)] = [2.0 if "surface_pixels" in planet else
                                      float(planet.get("painted", False)) for planet in planets]
            if layer.name in self._surfaces:
                self._surfaces[layer.name].use(location=4)
            self._layer_program["u_planet_painted"].write(painted.tobytes())
        if "ripple" in effects:
            uniforms["u_ripple"] = effects["ripple"]
        if "hue" in effects:  # turns the colour with the music's loudness: [[intensity, degrees], ...]
            stops = np.array(effects["hue"], float)
            degrees = float(np.interp(self._intensity, stops[:, 0], stops[:, 1]))
            if "burst" in effects:  # at each section start the colour flashes to this many degrees
                degrees += (effects["burst"] - degrees) * self._burst
            uniforms["u_hue"] += float(np.radians(degrees))
        if "twist" in effects:
            # A helix on a straight rod seen from the side: sliding it along the rod's axis
            # by one pitch looks like it turning in place, so it never goes up or down.
            tw = effects["twist"]
            phase = self._clock / tw["period"] + tw.get("heat", 0.0) * self._heat
            axis, direction = tw["axis"], tw["dir"]
            uniforms["u_twist_a"] = (axis[0], axis[1], direction[0], direction[1])
            uniforms["u_twist_b"] = (float(phase), tw["range"][0], tw["range"][1], tw.get("fade", 40.0))
            uniforms["u_twist_c"] = float(tw["pitch"])
        if "power" in effects and level is not None:
            self._empower(uniforms, effects["power"], level, layer.blend)
        if "loudness" in effects:
            # Brightness and halo by the music's loudness, not by the section's structure:
            # {"gain": [[intensity, gain], ...], "glow": [[intensity, glow], ...]}.
            config = effects["loudness"]
            # "slow": true takes the loudness over several seconds, so nothing changes in a blink.
            heard = self._slow if config.get("slow") else self._intensity
            if "gain" in config:
                stops = np.array(config["gain"], float)
                uniforms["u_gain"] *= float(np.interp(heard, stops[:, 0], stops[:, 1]))
            if "glow" in config:
                stops = np.array(config["glow"], float)
                uniforms["u_glow"] = float(np.interp(heard, stops[:, 0], stops[:, 1]))
            if "opacity" in config:  # a solid painting that takes over: 0 away, 1 arrived
                stops = np.array(config["opacity"], float)
                uniforms["u_opacity"] *= float(np.interp(heard, stops[:, 0], stops[:, 1]))
        if "summit" in effects:
            # "show": only at the song's biggest peak; "hide": gives way to what is shown then.
            if "shrink" in effects:  # draws in towards a canvas point, then goes out
                shrink = effects["shrink"]
                size = 1.0 - (1.0 - shrink["to"]) * self._summit
                x, y = shrink["at"]
                matrix = _shift(x, y) @ _stretch(size, size) @ _shift(-x, -y) @ matrix
                uniforms["u_gain"] *= float(np.clip((1.0 - self._summit) / 0.4, 0.0, 1.0))
            elif "wave" in effects:  # spreads from this canvas point instead of fading everywhere
                uniforms["u_front"] = self._front(effects["wave"], effects["summit"] == "show")
            else:
                share = self._summit if effects["summit"] == "show" else 1.0 - self._summit
                uniforms["u_opacity" if layer.blend == "normal" else "u_gain"] *= share
        if "warm" in effects:
            # Its light opens slowly from the start of the video: {"seconds": 30, "from": 0.0}; "after": seconds to wait first.
            warm = effects["warm"]
            share = float(np.clip((self._clock - warm.get("after", 0.0)) / max(warm["seconds"], 1e-6), 0.0, 1.0))
            uniforms["u_gain"] *= warm.get("from", 0.0) + (1.0 - warm.get("from", 0.0)) * share * share * (3.0 - 2.0 * share)
        texture.use(location=0)
        self._paint(layer.blend, self._to_output @ matrix, uniforms)

    def _front(self, point: list, show: bool) -> tuple:
        """The edge of a look spreading from `point` as the summit comes in (layer.frag u_front)."""
        x, y, _ = self._to_output @ (*point, 1.0)
        width, height = self._size
        soft = 0.09 * width
        farthest = float(np.hypot(max(x, width - x), max(y, height - y)))
        return (float(x), float(y), float(self._summit) * (farthest + soft), soft if show else -soft)

    def _empower(self, uniforms: dict, config: dict, level: float, blend: str) -> None:
        """Fit a layer's light to how strongly the effects show now (power.py).

        A layer of light (screen, add) fades out entirely at no power; a painted one stays.
        With "peak" it shows only in the loudest moments; with "appear" a painted layer
        rises out of nothing like a light, but stays solid.
        """
        uniforms["u_gate"] = max(self._loud, drive(level))
        if "gain" in config:
            uniforms["u_gain"] *= response(level, config["gain"])
        if blend in ("screen", "add"):
            uniforms["u_gain"] *= presence(level)
        if config.get("appear") and blend == "normal":
            # A painted layer that rises out of nothing yet is solid once there.
            uniforms["u_opacity"] *= presence(level)
        if "fade" in config and blend == "normal":
            # A painted layer sent away slowly as the power falls and brought back as it
            # rises: opaque at and above fade[1], gone at and below fade[0].
            low, high = config["fade"]
            share = float(np.clip((level - low) / max(high - low, 1e-6), 0.0, 1.0))
            uniforms["u_opacity"] *= share * share * (3.0 - 2.0 * share)
        if config.get("peak"):
            # Shown only in the loudest moments, as the halo is.
            uniforms["u_gain"] *= halo(level)
        uniforms["u_glow"] = config.get("glow", 0.0) * halo(level)
        if "flow" in config and "u_flow" in uniforms:
            x, y, amount = uniforms["u_flow"]
            uniforms["u_flow"] = (x, y, amount * response(level, config["flow"]))
        if "shimmer" in config and "u_shimmer" in uniforms:
            below, amount = uniforms["u_shimmer"]
            uniforms["u_shimmer"] = (below, amount * response(level, config["shimmer"]))
        if "windows" in config and "u_windows" in uniforms:
            uniforms["u_windows"] *= response(level, config["windows"])

    def _draw_mist(self, layer: Layer) -> None:
        top, bottom = layer.effects["band"]
        margin = 0.35 * (bottom - top)
        size = (self._scene.canvas[0], bottom - top + 2 * margin)
        uniforms = dict(_PLAIN, u_mist=True, u_size=size, u_brightness=1.0,
                        u_opacity=layer.opacity)
        self._paint(layer.blend, self._to_output @ _shift(0, top - margin), uniforms)

    def _paint(self, blend: str, matrix: np.ndarray, uniforms: dict) -> None:
        program = self._layer_program
        program["u_matrix"].write(matrix.T.astype("f4").tobytes())
        self._set(program, **{"u_front": (0.0, 0.0, 0.0, 0.0), **uniforms, "u_light": blend != "normal"})
        self._ctx.blend_func = _BLEND[blend]
        self._layer_quad.render(moderngl.TRIANGLE_STRIP)

    def _draw_flyer(self, layer: Layer, flight: Flight, brightness: float,
                    hue: float) -> None:
        path = layer.effects["path"]
        start, end = np.array(path["from"], float), np.array(path["to"], float)
        x, y = start + (end - start) * flight.progress
        matrix = (_shift(x, y + path.get("bob", 0) * flight.bob)
                  @ _stretch(layer.scale, layer.scale)
                  @ _shift(-layer.origin[0], -layer.origin[1]))
        place = flight.wings * (len(layer.images) - 1)  # poses are a sheet from raised to level
        frame = min(int(place), max(len(layer.images) - 2, 0))
        other = min(frame + 1, len(layer.images) - 1)
        self._draw(layer, matrix, frame, brightness, hue=hue,
                   look=(frame, other, place - frame, 1.0))

    def render(self, time: float, features: FrameFeatures, outro: float = 0.0,
               blink: float = 0.0, flight: Flight | None = None,
               colours: Colours | None = None, looks: dict | None = None,
               eyes: dict | None = None, draws: dict | None = None,
               turns: dict | None = None, power: dict | None = None,
               pulses: tuple = (), appear: dict | None = None,
               travel: dict | None = None, swell: dict | None = None) -> np.ndarray:
        """Return the frame at `time` as (H, W, 3) uint8, top row first."""
        matrices, poses = self._matrices(time, features, travel, swell)
        hue = colours.hue if colours else 0.0
        self._colours = colours
        with self._ctx:
            self._composite_target.use()
            self._composite_target.clear(0.0, 0.0, 0.0, 0.0)
            self._ctx.enable(moderngl.BLEND)
            self._loud = loud = float(gate(features.energy))
            self._intensity = features.intensity
            self._summit = features.summit
            self._slow = features.slow
            self._burst = features.burst
            self._heat = features.heat
            self._rush = features.rush
            self._clock = time
            self._set(self._layer_program, u_time=time, u_gate=loud)
            ages = np.full(PULSES, 1000.0, "f4")
            heard = sorted((features.kick_age, *features.earlier_kicks, *pulses))[:PULSES]
            ages[:len(heard)] = heard
            self._layer_program["u_kick_ages"].write(ages.tobytes())
            for layer in self._in_order():
                brightness = poses[layer.name].brightness
                brightness *= 1.0 + layer.effects.get("bass_glow", 0.0) * features.bass * loud
                brightness *= 1.0 + (travel or {}).get(layer.name, (0.0, 0.0))[1]  # its flash
                if layer.kind == "image":
                    look = None
                    if layer.looks:
                        look = (looks or {}).get(layer.name, (0, 0, 0.0, 1.0))
                    self._draw(layer, matrices[layer.name], 0, brightness, blink, hue, look,
                               (eyes or {}).get(layer.name, 1.0),
                               (draws or {}).get(layer.name, (2.0, 1.0)),
                               (turns or {}).get(layer.name, 1.0),
                               (power or {}).get(layer.name),
                               (appear or {}).get(layer.name, 1.0))
                elif layer.kind == "mist":
                    self._draw_mist(layer)
                elif layer.kind == "flyer" and flight is not None:
                    self._draw_flyer(layer, flight, brightness, hue)
            self._ctx.disable(moderngl.BLEND)

            anchors = {}
            for name, (layer_name, point) in self._scene.anchors.items():
                x, y, _ = self._to_output @ matrices[layer_name] @ (*point, 1.0)
                anchors[name] = (float(x), float(y))
            self._set_ring(looks)
            self._set(self._post_program, u_time=time, u_kick=features.kick,
                      u_kick_age=features.kick_age, u_energy=features.energy, u_outro=outro,
                      u_intro=self.intro_seconds,
                      u_eye=anchors["eye"], u_staff=anchors["staff"])
            self._post_program["u_spectrum"].write(
                np.asarray(features.spectrum, dtype="f4").tobytes())
            self._composite.use(location=0)
            self._titles.use(location=1)
            self._target.use()
            self._post_quad.render(moderngl.TRIANGLE_STRIP)
            data = self._target.read(components=3, alignment=1)
        width, height = self._size
        return np.frombuffer(data, dtype=np.uint8).reshape(height, width, 3)

    def close(self) -> None:
        if self._ctx is None:
            return
        with self._ctx:
            for resource in reversed(self._resources):
                resource.release()
        self._ctx.release()
        self._ctx = None

    def __enter__(self) -> "Engine":
        return self

    def __exit__(self, *exc) -> None:
        self.close()
