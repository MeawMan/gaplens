"""Keep docs/MANUAL.md in step with its chapters and with the code."""
import re
import unittest
from pathlib import Path

from gaplens import metrics
from gaplens.methods import REGISTRY

DOCS = Path(__file__).resolve().parents[1] / "docs"


def _assembled() -> str:
    parts = sorted((DOCS / "manual").glob("[AB][0-9][0-9]-*.md"))
    texts = [p.read_text(encoding="utf-8").replace("\r\n", "\n").strip("\n") for p in parts]
    return "\n\n".join(texts) + "\n"


def _slug(heading: str) -> str:
    heading = re.sub(r"<[^>]+>", "", heading).lower()
    return re.sub(r"[^\w\- ]", "", heading).replace(" ", "-")


class DocsSyncTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ref = (DOCS / "MANUAL.md").read_text(encoding="utf-8").replace("\r\n", "\n")

    def test_manual_is_the_concatenation_of_its_chapters(self):
        self.assertEqual(self.ref, _assembled(), "rebuild docs/MANUAL.md with: python docs/build_pdf/assemble.py")

    def test_every_registered_method_is_documented(self):
        missing = [m for m in REGISTRY if not re.search(rf"(?<![\w]){re.escape(m)}(?![\w])", self.ref)]
        self.assertEqual(missing, [])

    def test_method_counts_match_the_registry(self):
        optional = {"xgboost", "lightgbm", "tide_utide", "gw_pastas"} & set(REGISTRY)
        self.assertFalse([m.id for m in REGISTRY.values() if m.info.status == "planned"], "planned methods must not be catalogued")
        n, core = len(REGISTRY), len(REGISTRY) - len(optional)
        self.assertEqual(len(optional), 4)
        self.assertIn(f"{n} methods are catalogued. **{core}** use only the core libraries", self.ref)
        self.assertIn(f"{n} methods: {core} that use only the core libraries and {len(optional)} that need", self.ref)

    def test_images_exist(self):
        for ref in re.findall(r"!\[[^\]]*\]\(([^)]+)\)", self.ref):
            self.assertTrue((DOCS / ref).is_file(), ref)

    def test_internal_links_resolve(self):
        anchors = {_slug(h.strip()) for h in re.findall(r"^#{1,4} (.+)$", self.ref, re.M)}
        bad = sorted({a for a in re.findall(r"\]\(#([^)]+)\)", self.ref) if a not in anchors})
        self.assertEqual(bad, [])

    def test_every_preset_is_documented(self):
        for name, weights in metrics.PRESETS.items():
            rows = [l for l in self.ref.splitlines() if l.startswith(f"| `{name}` |")]
            ok = any(all(f"{g} {w:g}" in row for g, w in weights.items()) for row in rows)
            self.assertTrue(ok, f"{name}: no row lists all weights")


if __name__ == "__main__":
    unittest.main()
