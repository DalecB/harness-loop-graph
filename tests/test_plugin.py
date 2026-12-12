"""Check the Codex marketplace and the portable package shared with Claude Code."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class PluginTest(unittest.TestCase):
    def test_marketplace_package(self):
        with tempfile.TemporaryDirectory() as tmp:
            staging = Path(tmp) / "local marketplace"
            subprocess.run(["bash", ROOT / "scripts/package-codex.sh", staging], check=True)
            self.check_package(staging.resolve())

    def check_package(self, staging):
        catalog = json.loads((staging / ".agents/plugins/marketplace.json").read_text())
        entry, = catalog["plugins"]
        self.assertEqual(entry["source"]["source"], "local")
        package = (staging / entry["source"]["path"]).resolve()
        manifest = json.loads((package / "plugin.json").read_text())
        claude = json.loads((ROOT / ".claude-plugin/plugin.json").read_text())
        name = manifest["name"]
        self.assertEqual(entry["name"], name)
        self.assertEqual(f'{name}@{catalog["name"]}', 'harness-loop-graph@harness-loop-graph')
        self.assertEqual(manifest["version"], claude["version"])

        skill = package / "skills" / name
        self.assertEqual(skill, (staging / claude["skills"][0]).resolve())
        self.assertFalse((package / ".git").exists())
        self.assertFalse((package / ".agent").exists())
        frontmatter = (skill / "SKILL.md").read_text().split("---", 2)[1]
        self.assertIn(f"name: {name}", frontmatter.splitlines())
        for asset in ("templates/AGENTS.md", "references/roles.md",
                      "scripts/check.sh", "dashboard/build.py"):
            self.assertTrue((skill / asset).is_file(), asset)


if __name__ == "__main__":
    unittest.main()
