"""Run with: python3 .claude/skills/curate/scripts/test_check_notes.py"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CHECKER = Path(__file__).with_name("check_notes.py")
NOTE = """---
title: The clave
dance: salsa
topic: music
level: beginner
status: draft
---

# The clave

## Sources

- Personal notes
"""


class CheckNotes(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        for dance in ("salsa", "bachata", "tango", "shared"):
            self.write(f"{dance}/README.md", f"# {dance}\n")
            if dance != "shared":
                self.write(f"{dance}/learning-path.md", "# Path\n")
                self.write(f"{dance}/essential-listening.md", "# Listening\n")
        self.write("salsa/README.md", "# Salsa\n\n## Music\n\n- [Clave](music/clave.md) (draft)\n\n## Culture\n")
        self.write("salsa/music/clave.md", NOTE)

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def check(self, expected=None):
        run = subprocess.run([sys.executable, CHECKER, self.root], capture_output=True, text=True)
        self.assertEqual(run.stderr, "")
        if expected is None:
            self.assertEqual(run.returncode, 0, run.stdout)
        else:
            self.assertEqual(run.returncode, 1, run.stdout)
            self.assertIn(expected, run.stdout)
            self.assertIn(" 1 problems", run.stdout)

    def test_valid_note(self):
        self.check()

    def test_sources_inside_code_block(self):
        for fence in ("```", "~~~"):
            with self.subTest(fence):
                text = NOTE.replace("## Sources", f"{fence}\n## Sources") + f"{fence}\n"
                self.write("salsa/music/clave.md", text)
                self.check("no list under ## Sources")

    def test_empty_sources(self):
        self.write("salsa/music/clave.md", NOTE.replace("- Personal notes", "\n## Other\n\n- Item"))
        self.check("no list under ## Sources")

    def test_missing_heading(self):
        self.write("salsa/music/clave.md", NOTE + "- [x](#nowhere)\n")
        self.check("no such heading: #nowhere")

    def test_existing_headings(self):
        self.write("shared/glossary.md", "# Glossary\n\n## Bongó & güira\n\n## Bell\n\n## Bell\n")
        links = "- [a](../../shared/glossary.md#bongó--güira)\n- [b](../../shared/glossary.md#bell-1)\n- [c](#sources)\n"
        self.write("salsa/music/clave.md", NOTE + links)
        self.check()

    def test_wrong_index_section(self):
        self.write("salsa/README.md", "# Salsa\n\n## Music\n\n## Culture\n\n- [Clave](music/clave.md) (draft)\n")
        self.check("linked from the wrong section")

    def test_not_indexed(self):
        self.write("salsa/README.md", "# Salsa\n\n## Music\n")
        self.check("not linked from a section")

    def test_broken_link(self):
        self.write("salsa/learning-path.md", "[x](music/gone.md)\n")
        self.check("broken link: music/gone.md")

    def test_links_in_code_are_ignored(self):
        self.write("salsa/music/clave.md", NOTE + "\n`[x](gone.md)`\n\n```\n[x](gone.md)\n```\n")
        self.check()

    def test_wrong_folder(self):
        self.write("salsa/music/clave.md", NOTE.replace("dance: salsa", "dance: tango"))
        self.check("dance is tango but the folder is salsa")

    def test_reviewed_with_unverified_claim(self):
        self.mark_reviewed(NOTE + "- X (unverified)\n")
        self.check("a claim is marked (unverified)")

    def mark_reviewed(self, text):
        self.write("salsa/music/clave.md", text.replace("draft", "reviewed"))
        self.write("salsa/README.md", "# Salsa\n\n## Music\n\n- [Clave](music/clave.md)\n")

    def test_reviewed_note(self):
        self.mark_reviewed(NOTE)
        self.check()

    def test_draft_not_marked_in_index(self):
        self.write("salsa/README.md", "# Salsa\n\n## Music\n\n- [Clave](music/clave.md)\n")
        self.check("status is draft, but (draft)")

    def test_reviewed_marked_as_draft_in_index(self):
        self.write("salsa/music/clave.md", NOTE.replace("draft", "reviewed"))
        self.check("status is reviewed, but (draft)")

    def test_broken_link_on_home_page(self):
        self.write("index.md", "[Clave](salsa/music/clave.md) [Grid](interactive/gone.html)\n")
        self.check("index.md: broken link: interactive/gone.html")

    def test_interactive_page_note_link(self):
        self.write("interactive/grid.html", '<a href="../salsa/music/clave.html" data-note="../salsa/music/clave.md">')
        self.check()
        self.write("interactive/grid.html", '<a href="../salsa/music/gone.html" data-note="../salsa/music/gone.md">')
        self.check("interactive/grid.html: broken link: ../salsa/music/gone.md")

    def test_interactive_page_href_matches_note(self):
        self.write("interactive/grid.html", '<a href="../salsa/music/other.html" data-note="../salsa/music/clave.md">')
        self.check('href should be "../salsa/music/clave.html" for data-note "../salsa/music/clave.md"')

    def test_interactive_page_href_missing(self):
        self.write("interactive/grid.html", '<a data-note="../salsa/music/clave.md">')
        self.check('href should be "../salsa/music/clave.html"')

    def test_interactive_page_href_to_readme_and_anchor(self):
        self.write("interactive/grid.html", '<a data-note="../salsa/README.md#music" href="../salsa/#music">')
        self.check()

    def test_interactive_page_single_quotes(self):
        self.write("interactive/grid.html", "<a href='../salsa/music/clave.html#sources' data-note='../salsa/music/clave.md#sources'>")
        self.check()

    def test_interactive_page_missing_heading(self):
        self.write("interactive/grid.html", '<a href="../salsa/music/clave.html#gone" data-note="../salsa/music/clave.md#gone">')
        self.check("interactive/grid.html: no such heading: ../salsa/music/clave.md#gone")

    def test_missing_learning_path(self):
        (self.root / "tango/learning-path.md").unlink()
        self.check("learning-path.md: missing")


if __name__ == "__main__":
    unittest.main()
