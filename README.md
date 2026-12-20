# musicality

Study notes for people who dance salsa, bachata or tango and want to understand the music: how it is built, which instruments to listen for, and where it comes from.

Start with a dance: [Salsa](salsa/README.md) · [Bachata](bachata/README.md) · [Tango](tango/README.md) · [Shared](shared/README.md) · [Glossary](shared/glossary.md)

## Structure

```
inbox/            raw material, any format; done/ holds what has been curated
salsa/            each dance has the same five folders
bachata/
tango/
  README.md              catalogue of all notes
  learning-path.md       what to study, in order, with a goal for each step
  essential-listening.md recordings that show a concept well
  music/          rhythm, song structure, subgenres
  instruments/    what each one plays and how to pick it out
  culture/        history, places, people, artists, social context
  listening/      guides to one song or recording
  practice/       exercises that connect hearing to movement
shared/           what applies to more than one dance, and comparisons
  glossary.md
interactive/      pages to hear and try a concept: HTML, CSS, JavaScript and SVG only
```

## Adding content

1. Drop notes, links or article excerpts into `inbox/`, or write a note directly in a topic folder.
2. Run `/curate` in Claude Code, or `$curate` in Codex. It sorts the material, checks facts, writes or updates notes, and refreshes the indexes.
3. Review the diff and commit.

To check the notes yourself:

```bash
python3 .claude/skills/curate/scripts/check_notes.py
```

Link to recordings, videos and articles instead of storing copies here, and do not paste lyrics.

The [interactive pages](interactive/README.md) open in a browser from a clone of the repository. GitHub only shows their source.
