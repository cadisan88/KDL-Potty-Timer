import hashlib
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from potty.character import COLORS, DEFAULT, OPTIONS, POSES, draw, valid

# Everything worn, so that every colour has something to show on.
DRESSED = dict(DEFAULT, glasses="glasses", bow="bow")


class ValidTest(unittest.TestCase):
    def test_default_and_every_value(self):
        self.assertTrue(valid(DEFAULT))
        for key, values in OPTIONS.items():
            for value in values:
                self.assertTrue(valid(dict(DEFAULT, **{key: value})), (key, value))

    def test_rejects_wrong_shapes_without_raising(self):
        for look in (None, 3, "fox", [], [DEFAULT], {}, {"animal": "fox"}, dict(DEFAULT, extra="x")):
            self.assertFalse(valid(look), look)
        for key in OPTIONS:
            missing = dict(DEFAULT)
            del missing[key]
            self.assertFalse(valid(missing), key)
            for value in ("dragon", "", None, 1, True, [], ["fox"], {}, {"a": 1}):
                self.assertFalse(valid(dict(DEFAULT, **{key: value})), (key, value))

    def test_eight_colours(self):
        self.assertEqual(len(COLORS), 8)
        self.assertEqual(len(set(COLORS.values())), 8)


class DrawTest(unittest.TestCase):
    def test_every_value_is_well_formed(self):
        for pose in POSES:
            for base in (DRESSED, dict(DRESSED, top="longdress"), dict(DRESSED, animal="bunny", gender="boy")):
                for key, values in OPTIONS.items():
                    for value in values:
                        look = dict(base, **{key: value})
                        root = ET.fromstring(draw(pose, look))
                        self.assertEqual(root.tag, "{http://www.w3.org/2000/svg}svg")

    def test_every_change_shows(self):
        for pose in POSES:
            for base in (DRESSED, dict(DRESSED, top="shirt", bottom="pants"), dict(DRESSED, bottom="skirt")):
                before = draw(pose, base)
                for key, values in OPTIONS.items():
                    for value in values:
                        if value != base[key]:
                            self.assertNotEqual(draw(pose, dict(base, **{key: value})), before, (pose, key, value))

    def test_hidden_choices_change_nothing(self):
        unworn = dict(DEFAULT, head="none")
        for pose in POSES:
            for color in COLORS:
                for key in ("headColor", "glassesColor", "bowColor"):
                    self.assertEqual(draw(pose, dict(unworn, **{key: color})), draw(pose, unworn))
            for top in ("shortdress", "longdress"):
                for color in COLORS:
                    dress = dict(DEFAULT, top=top, topColor=color)
                    for bottom in OPTIONS["bottom"]:
                        for bottom_color in COLORS:
                            worn = dict(dress, bottom=bottom, bottomColor=bottom_color)
                            self.assertEqual(draw(pose, worn), draw(pose, dress))

    def test_default_is_the_original_fox(self):
        # The starting fox must stay exactly the one from the story: SHA-256 of the original drawings.
        originals = {"wait": "a055fc11e26dcb30d477a6698658aacbca42f02d17389d61d16129522876faca",
                     "go": "7f972104e180adb06822f9020c792896b11e5c4c5aa8f2e607601b2f4b0900ee",
                     "yay": "25c2c6ca96948d0cd2a9c5e7798e0286b82cf774278745ad7e9151e98c83f1d4"}
        for pose in POSES:
            self.assertEqual(hashlib.sha256(draw(pose, DEFAULT).encode("utf-8")).hexdigest(), originals[pose], pose)


if __name__ == "__main__":
    unittest.main()
