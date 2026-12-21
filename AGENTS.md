# musicality

Study notes on salsa, bachata and tango music for dancers. See [README.md](README.md) for the structure.

To add, review or tidy content, follow the `curate` skill in [.claude/skills/curate/SKILL.md](.claude/skills/curate/SKILL.md). `.agents/skills/curate` is a symlink to the same folder, so edit the skill only once.

After changing a note or the checker, run:

```bash
python3 .claude/skills/curate/scripts/check_notes.py
python3 .claude/skills/curate/scripts/test_check_notes.py
```

After changing a page in `interactive/`, also run its browser tests. They need Google Chrome or Chromium, and are skipped without one:

```bash
python3 .claude/skills/curate/scripts/test_interactive.py
```
