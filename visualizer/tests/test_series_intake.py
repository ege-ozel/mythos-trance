import contextlib
import io
import json
import os
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

from visualizer.series.__main__ import main
from visualizer.series.intake import guess_key, take_in
from visualizer.series.manifest import load_god
from visualizer.tests.test_series_prompts import manifest


def picture(path: Path, background: tuple, size=(320, 180), time: float = 0.0) -> Path:
    """A flat background with a grey block in the middle."""
    pixels = np.full((size[1], size[0], 3), background, np.uint8)
    pixels[60:120, 100:220] = (150, 130, 110)
    Image.fromarray(pixels).save(path)
    if time:
        os.utime(path, (time, time))
    return path


GREEN, BLACK, SKY = (0, 255, 0), (0, 0, 0), (40, 35, 60)


class IntakeTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.downloads = self.folder / "inen"
        self.downloads.mkdir()
        self.target = self.folder / "katmanlar"
        self.manifest = self.folder / "god.json"
        self.manifest.write_text(json.dumps(manifest()), encoding="utf-8")
        self.god = load_god(self.manifest)

    def take(self, **kwargs):
        return take_in(self.god, self.downloads, self.target, **kwargs)

    def three(self, first=SKY, second=BLACK, third=GREEN):
        return [picture(self.downloads / f"ChatGPT Image {number}.png", colour,
                        time=1_700_000_000 + number)
                for number, colour in enumerate((first, second, third), 1)]

    def test_guesses_how_the_background_was_painted(self):
        for colour, key in ((GREEN, "green"), (BLACK, "black"), (SKY, "opaque")):
            path = picture(self.downloads / f"{key}.png", colour)
            self.assertEqual(guess_key(path), key)

    def test_takes_files_that_carry_the_layer_name(self):
        source = picture(self.downloads / "02-agac.png", BLACK)
        report = self.take()
        self.assertEqual((self.target / "02-agac.png").read_bytes(), source.read_bytes())
        self.assertTrue(source.is_file(), "the download must stay where it is")
        self.assertEqual([item.file for item in report.taken], ["02-agac.png"])
        self.assertEqual(report.missing, ["01-gok.png", "03-taht.png"])

    def test_named_mapping(self):
        picture(self.downloads / "bir resim.png", GREEN)
        self.take(mapping={"03-taht.png": "bir resim.png"})
        self.assertTrue((self.target / "03-taht.png").is_file())

    def test_in_order_gives_the_oldest_download_to_the_first_layer(self):
        sources = self.three()
        report = self.take(in_order=True)
        for source, file in zip(sources, ("01-gok.png", "02-agac.png", "03-taht.png")):
            self.assertEqual((self.target / file).read_bytes(), source.read_bytes())
        self.assertEqual(report.missing, [])

    def test_in_order_uses_the_newest_files_for_the_layers_still_missing(self):
        picture(self.downloads / "eski.png", SKY, time=1_600_000_000)
        sources = self.three()
        self.take(in_order=True)
        self.assertEqual((self.target / "01-gok.png").read_bytes(), sources[0].read_bytes())

    def test_in_order_stops_at_a_wrong_background_and_copies_nothing(self):
        self.three(second=GREEN, third=BLACK)
        with self.assertRaisesRegex(ValueError, "02-agac.png"):
            self.take(in_order=True)
        self.assertFalse(self.target.exists() and any(self.target.iterdir()))

    def test_in_order_needs_enough_files(self):
        picture(self.downloads / "tek.png", SKY)
        with self.assertRaisesRegex(ValueError, "3"):
            self.take(in_order=True)

    def test_wrong_background_is_refused(self):
        picture(self.downloads / "03-taht.png", BLACK)
        with self.assertRaisesRegex(ValueError, "03-taht.png"):
            self.take()
        self.assertFalse((self.target / "03-taht.png").exists())

    def test_existing_layer_is_kept_unless_asked(self):
        self.target.mkdir()
        old = picture(self.target / "02-agac.png", BLACK).read_bytes()
        picture(self.downloads / "02-agac.png", BLACK, size=(300, 170))
        report = self.take()
        self.assertEqual((self.target / "02-agac.png").read_bytes(), old)
        self.assertEqual(report.kept, ["02-agac.png"])
        self.take(replace=True)
        self.assertNotEqual((self.target / "02-agac.png").read_bytes(), old)

    def test_grey_black_and_odd_size_are_warned_about(self):
        picture(self.downloads / "02-agac.png", (14, 14, 14), size=(400, 400))
        warnings = " ".join(self.take().taken[0].warnings)
        self.assertIn("siyah", warnings)
        self.assertIn("400x400", warnings)

    def test_reports_where_the_visible_part_sits(self):
        picture(self.downloads / "03-taht.png", GREEN)
        box = self.take().taken[0].box
        # The block spans x 100..220 and y 60..120; the matte is choked by a pixel.
        for got, painted in zip(box, (100, 60, 220, 120)):
            self.assertLessEqual(abs(got - painted), 2)

    def test_clean_layer_has_no_warnings(self):
        picture(self.downloads / "02-agac.png", BLACK)
        self.assertEqual(self.take().taken[0].warnings, [])

    def test_a_download_of_another_type_is_saved_as_png(self):
        source = self.downloads / "kare.webp"
        Image.new("RGB", (320, 180), SKY).save(source, lossless=True)
        self.take(mapping={"01-gok.png": "kare.webp"})
        with Image.open(self.target / "01-gok.png") as taken:
            self.assertEqual(taken.format, "PNG")

    def test_mapping_to_an_unknown_layer_or_file_is_refused(self):
        with self.assertRaisesRegex(ValueError, "09-yok.png"):
            self.take(mapping={"09-yok.png": "a.png"})
        with self.assertRaisesRegex(FileNotFoundError, "a.png"):
            self.take(mapping={"01-gok.png": "a.png"})

    def run_main(self, *args):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = main(list(args))
        return code, output.getvalue()

    def test_command_takes_in_from_the_given_folder(self):
        self.three()
        code, output = self.run_main("intake", str(self.manifest), "--from",
                                     str(self.downloads), "--to", str(self.target), "--in-order")
        self.assertEqual(code, 0)
        self.assertIn("03-taht.png", output)

    def test_command_reports_a_refusal_without_a_traceback(self):
        picture(self.downloads / "03-taht.png", BLACK)
        code, output = self.run_main("intake", str(self.manifest), "--from",
                                     str(self.downloads), "--to", str(self.target))
        self.assertEqual(code, 2)
        self.assertIn("03-taht.png", output)

    def test_command_prints_prompts(self):
        code, output = self.run_main("prompts", str(self.manifest))
        self.assertEqual(code, 0)
        self.assertIn("02-agac.png", output)
        self.assertIn("Layer: only the tree.", output)


if __name__ == "__main__":
    unittest.main()
