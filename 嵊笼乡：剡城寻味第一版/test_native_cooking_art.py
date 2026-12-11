import unittest
import math
from collections import OrderedDict

from PIL import Image
from native_cooking_art import CookingArt, FILLING_PHASE_BUCKETS, TAU


class FillingTextureCacheTests(unittest.TestCase):
    def setUp(self):
        self.art = object.__new__(CookingArt)
        self.art._sprites = OrderedDict()
        self.art._gradient_cache = {}

    def test_phase_cache_uses_twelve_periodic_bins(self):
        textures = [
            self.art._filling_texture(.5, .5, .6, swirl=TAU * i / FILLING_PHASE_BUCKETS)
            for i in range(FILLING_PHASE_BUCKETS)
        ]
        keys = [key for key in self.art._sprites if key[0] == "filling-texture"]

        self.assertEqual(len(keys), FILLING_PHASE_BUCKETS)
        self.assertTrue(any(image.tobytes() != textures[0].tobytes() for image in textures[1:]))
        self.assertIs(
            self.art._filling_texture(.5, .5, .6, swirl=0),
            self.art._filling_texture(.5, .5, .6, swirl=TAU),
        )


class FillingPourTests(unittest.TestCase):
    def test_each_bottle_turns_inward_and_pours_down_from_its_mouth(self):
        art = object.__new__(CookingArt)
        for kind, side in (("soy", -1), ("wine", 1)):
            with self.subTest(kind=kind):
                x, y, angle, landing = art._bottle_pose(kind, True)
                mouth = (x + math.sin(angle) * 47, y - math.cos(angle) * 47)
                self.assertLess((mouth[0] - x) * side, 0)
                self.assertGreater((mouth[0] - landing[0]) * side, 0)
                self.assertLess(mouth[1], landing[1])
                image = Image.new("RGBA", (1280, 720))
                art._pour(image, kind)
                for point in (mouth, landing):
                    self.assertGreater(image.getpixel(tuple(round(v) for v in point))[3], 0)

    def test_released_bottles_return_to_their_controls(self):
        self.assertEqual(CookingArt._bottle_pose("soy")[:3], (378, 474, 0.0))
        self.assertEqual(CookingArt._bottle_pose("wine")[:3], (902, 474, 0.0))


if __name__ == "__main__":
    unittest.main()
