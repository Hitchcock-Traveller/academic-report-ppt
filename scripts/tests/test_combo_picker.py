#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests for combo_picker.py (L×P×C mix selection) + doc consistency."""
import subprocess
import sys
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[2]
SCRIPTS = SKILL / "scripts"
REF = SKILL / "references"
sys.path.insert(0, str(SCRIPTS))
import combo_picker as cp  # noqa: E402


class ComboUnit(unittest.TestCase):
    def test_cartesian_and_valid_counts(self):
        self.assertEqual(len(cp.LAYOUTS), 10)
        self.assertEqual(len(cp.PALETTES), 9)
        self.assertEqual(len(cp.CHARTS), 8)
        allv = cp.all_valid()
        self.assertEqual(len(cp.LAYOUTS) * len(cp.PALETTES) * len(cp.CHARTS), 720)
        self.assertEqual(len(allv), 614)

    def test_wcag_contrast(self):
        # WCAG 2.x relative luminance / contrast ratio
        self.assertAlmostEqual(cp.contrast("#FFFFFF", "#000000"), 21.0, places=1)
        self.assertAlmostEqual(cp.contrast("#FFFFFF", "#16233F"), 15.60, places=1)
        self.assertLess(cp.contrast("#FFFFFF", "#F0824A"), 3.0)   # P09 primary: white fails even large
        self.assertGreaterEqual(cp.contrast("#FFFFFF", "#E4002B"), 4.5)  # P06 red passes body text
        self.assertEqual(cp.contrast("#123456", "#123456"), 1.0)

    def test_hue_harmony_zones(self):
        self.assertEqual(cp.harmony_zone("#16233F", "#E1001A"), "split")      # P01 132 deg
        self.assertEqual(cp.harmony_zone("#1F4E79", "#0097A7"), "analogous")  # P03: 209 vs 186 = 23 deg
        self.assertEqual(cp.harmony_zone("#1F2F3D", "#2384B4"), "analogous")  # P02 8 deg
        self.assertEqual(cp.harmony_zone("#3D3DB8", "#B83DB8"), "clash")      # 240 vs 300 = 60 deg
        self.assertEqual(cp.harmony_zone("#111111", "#E4002B"), "neutral")    # P07-like greys

    def test_rules(self):
        # C2 reverse flow needs a dark panel (white-on-primary >= 4.5)
        self.assertTrue(cp.valid("S02", "P01", "C2"))
        self.assertFalse(cp.valid("S02", "P09", "C2"))
        # C4 red-keyword needs warm accent that passes 4.5 on white
        self.assertTrue(cp.valid("S05", "P06", "C4"))
        self.assertFalse(cp.valid("S05", "P07", "C4"))   # black accent, not warm
        self.assertFalse(cp.valid("S05", "P02", "C4"))   # blue accent contrast 4.17 < 4.5
        self.assertFalse(cp.valid("S05", "P03", "C4"))   # teal accent contrast 3.51 < 4.5 and not warm
        # S01 band needs white title contrast >= 3
        self.assertFalse(cp.valid("S01", "P09", "C1"))
        # S10 gradient cover: light primary allowed because dark ink is chosen (cover_ink_ok)
        self.assertTrue(cp.valid("S10", "P09", "C8"))
        # S04 accent title needs >= 3; P03 teal 3.51 passes, P09 orange 2.69 fails
        self.assertTrue(cp.valid("S04", "P03", "C1"))
        self.assertFalse(cp.valid("S04", "P09", "C1"))
        self.assertTrue(cp.valid("S04", "P06", "C1"))

    def test_curated_valid_and_unique(self):
        self.assertEqual(len(cp.CURATED), 16)
        keys = [(l, p, c) for l, p, c, *_ in cp.CURATED]
        self.assertEqual(len(set(keys)), 16)
        for l, p, c, name, scene, why in cp.CURATED:
            self.assertTrue(cp.valid(l, p, c), (name, l, p, c, cp.explain(l, p, c)))
            self.assertTrue(name and scene and why)

    def test_cli_deterministic(self):
        def run(*a):
            r = subprocess.run([sys.executable, "-X", "utf8", str(SCRIPTS / "combo_picker.py"), *a],
                               capture_output=True, text=True, encoding="utf-8", errors="replace")
            return r.returncode, r.stdout
        rc1, o1 = run("--random", "6", "--seed", "11")
        rc2, o2 = run("--random", "6", "--seed", "11")
        self.assertEqual((rc1, rc2), (0, 0))
        self.assertEqual(o1, o2)
        self.assertNotEqual(o1, run("--random", "6", "--seed", "12")[1])
        self.assertIn("614", run("--all")[1])
        rc, o = run("--check", "S02", "P01", "C7")
        self.assertEqual(rc, 0)
        self.assertIn("VALID", o)
        rc, o = run("--check", "S02", "P09", "C2")
        self.assertEqual(rc, 1)
        self.assertIn("INVALID", o)

    def test_guide_doc_consistency(self):
        g = (REF / "combination-guide.md").read_text(encoding="utf-8")
        for k in cp.LAYOUTS:
            self.assertIn(k, g)
        for k, v in cp.PALETTES.items():
            self.assertIn(k, g)
            for field in ("primary", "secondary", "panel", "accent"):
                self.assertIn(v[field], g, (k, field, v[field]))
        for k in cp.CHARTS:
            self.assertIn(k, g)
        self.assertIn("720", g)
        self.assertIn("614", g)
        self.assertIn("WCAG", g)
        self.assertIn("4.5:1", g)
        self.assertIn("3:1", g)
        self.assertIn("色相", g)
        # v3.5: the 4 previously-unverified items are now sourced in the guide
        for hexv in ("#E69F00", "#56B4E9", "#009E73", "#F0E442", "#0072B2", "#D55E00", "#CC79A7"):
            self.assertIn(hexv, g, hexv)
        for kw in ("Mayer", "cambridge.org", "colourwheel.org", "Paired", "150°", "210°"):
            self.assertIn(kw, g, kw)


if __name__ == "__main__":
    unittest.main()
