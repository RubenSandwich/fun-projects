"""Verify generated STL files against their approved baseline hashes."""

import hashlib
import sys
import unittest
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_DIR))

MODEL_DIR = PROJECT_DIR / "models"
EXPECTED_SHA256 = {
    "01_top_red.stl": "7ab8782995a6a95164c76f9a816955b0a07021b374e216125f40bfe97c47b5d0",
    "02_natural_wood.stl": "fba9698b6398d04cbdb336b3625c1eb8ba8b41ba2139e92f5b8296946b160fc0",
    "03_red_cylinder.stl": "a9e1b668af8bb3bbbe289aa835db3a2217b24e91b2cd967637535893d17c3cfc",
    "04_blue_sphere.stl": "c68f1c01fe152c5d1225d44cd1693781b3acdda2e09bbccab315aba2d58db906",
    "05_yellow_frustum.stl": "4c4b8fdc0023fc74577f2bdecb919a2a3e6cf3f81f3992ee88ccc4292bf14897",
    "06_orange_frustum.stl": "231c42eee437ea640b81b28c04e546db81cb93ba2024c8a95d7b85847ce5125d",
    "07_purple_frustum.stl": "2bb42d1587753b4401ad38824ad0ebcbf2931196c1deb3aac5270781d72d810b",
    "08_green_frustum.stl": "59af3b3a6a087bd1e1e186978e7467c9431392ef2dd3c8d1f1d5b6c2a8160ce4",
    "09_blue_base.stl": "f8a7a53f1785b2b4eb1ca564f5fc7f6a8cd8b9d9baff92f9ef09619c16bfac81",
    "dowel_lower.stl": "447fbb14faecace34412d8d4d79a9b90cac5fbcf984fa97f719345e9d7559aaf",
    "dowel_middle.stl": "7174f211171fb4a3ecfd4631baff0383f70c7341ac9061f8c4b9b691595d2b69",
    "dowel_upper.stl": "7174f211171fb4a3ecfd4631baff0383f70c7341ac9061f8c4b9b691595d2b69",
}


class GeneratedModelHashTests(unittest.TestCase):
    """Keep printable part and dowel meshes fixed."""

    def test_stl_hashes_match_baseline(self) -> None:
        """Check printable part and dowel STL hashes against their baseline."""
        for filename, expected_hash in EXPECTED_SHA256.items():
            with self.subTest(model=filename):
                model_path = MODEL_DIR / filename
                self.assertTrue(model_path.is_file(), f"Missing model: {filename}")
                actual_hash = hashlib.sha256(model_path.read_bytes()).hexdigest()
                self.assertEqual(expected_hash, actual_hash, filename)

if __name__ == "__main__":
    unittest.main()
