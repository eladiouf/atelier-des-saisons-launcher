import json
import unittest
from pathlib import Path

import build_pack
import publish_pack

ROOT = Path(__file__).resolve().parent.parent
JAR_NAME = "block_factorys_bosses-2.1.2-neo-1.21.1.jar"
JAR_SHA256 = "9e230bd509e7aeb3af4c08125db0340734c0179d83483649a16e45c0ea085e8c"
JAR_SIZE = 23943105
JAR_URL = "https://cdn.modrinth.com/data/q2bV1Tm1/versions/lE9PF6Wp/block_factorys_bosses-2.1.2-neo-1.21.1.jar"


class BossesRisePackTest(unittest.TestCase):
    def test_mod_is_pinned_and_upstream(self):
        self.assertIn("bossesrise", build_pack.CATEGORIES["Hostilité"])
        self.assertEqual("2.1.2", build_pack.VERSION_OVERRIDES["bossesrise"])
        self.assertIn("bossesrise", publish_pack.UPSTREAM_MODS)
        self.assertEqual("1.10.0", publish_pack.PACK_VERSION)

    def test_manifest_lists_bossesrise_upstream(self):
        manifest = json.loads((ROOT / "pack/manifest.json").read_text(encoding="utf-8"))
        self.assertEqual("1.10.0", manifest["pack_version"])
        self.assertEqual("v1.10.0", manifest["release"])
        self.assertEqual(217, len(manifest["files"]))
        entry = next((e for e in manifest["files"] if e["path"] == f"mods/{JAR_NAME}"), None)
        self.assertIsNotNone(entry)
        self.assertEqual(JAR_SIZE, entry["size"])
        self.assertEqual(JAR_SHA256, entry["sha256"])
        self.assertEqual(JAR_URL, entry["url"])
        self.assertNotIn("asset", entry)
        staged = ROOT / "pack_stage/mods" / JAR_NAME
        self.assertTrue(staged.is_file())
        self.assertEqual(JAR_SIZE, staged.stat().st_size)

    def test_docs_match_pack_data(self):
        data = json.loads((ROOT / "docs/pack_data.json").read_text(encoding="utf-8"))
        self.assertEqual("1.10.0", data["version"])
        self.assertEqual(217, data["mod_count"])
        self.assertEqual(174, data["content_count"])
        self.assertEqual(22, data["questlog"]["chapters"])
        self.assertEqual(192, data["questlog"]["quests"])
        self.assertEqual(18, data["questlog"]["new_quests"])
        self.assertEqual(9, data["by_category"]["Hostilité"])
        mod = next((m for m in data["mods"] if m["title"] == "Bosses'Rise"), None)
        self.assertIsNotNone(mod)
        self.assertEqual("2.1.2", mod["version"])
        self.assertEqual("Hostilité", mod["category"])
        self.assertTrue(mod["server"])
        for rel in ("README.md", "pack/README.md", "docs/index.html"):
            text = (ROOT / rel).read_text(encoding="utf-8")
            with self.subTest(rel=rel):
                self.assertIn("1.10.0", text)
                self.assertIn("217", text)
                self.assertIn("22 chapitres", text)
                self.assertIn("192", text)


if __name__ == "__main__":
    unittest.main()
