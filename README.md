# musicality

Study notes for people who dance salsa, bachata or tango and want to understand the music: how it is built, which instruments to listen for, and where it comes from.

**Website:** [costineest.github.io/musicality](https://costineest.github.io/musicality/), the same notes as web pages, with the interactive pages working.

## Contents

- [Start here](#start-here)
- [Interactive pages](#interactive-pages)
- [What is in the repository](#what-is-in-the-repository)
- [Adding content](#adding-content)
- [Checking the notes](#checking-the-notes)
- [The website](#the-website)

## Start here

| Dance | Learning path | Listening | All notes |
| --- | --- | --- | --- |
| Salsa | [Learning path](salsa/learning-path.md) | [Essential listening](salsa/essential-listening.md) | [Salsa](salsa/README.md) |
| Bachata | [Learning path](bachata/learning-path.md) | [Essential listening](bachata/essential-listening.md) | [Bachata](bachata/README.md) |
| Tango | [Learning path](tango/learning-path.md) | [Essential listening](tango/essential-listening.md) | [Tango](tango/README.md) |

Notes for every dance are in [Shared](shared/README.md), and terms are explained in the [glossary](shared/glossary.md).

## Interactive pages

Pages to hear and try a concept, such as the [bachata rhythms](interactive/bachata-rhythms.html). Open them on the [website](https://costineest.github.io/musicality/interactive/), or from a clone of the repository: GitHub itself only shows their source. The full list is in [interactive/README.md](interactive/README.md).

## What is in the repository

```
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
inbox/            raw material, any format; done/ holds what has been curated
index.md          home page of the website
_config.yml       website settings
```

## Adding content

1. Drop notes, links or article excerpts into `inbox/`, or write a note directly in a topic folder.
2. Run `/curate` in Claude Code, or `$curate` in Codex. It sorts the material, checks facts, writes or updates notes, and refreshes the indexes.
3. Review the diff and commit.

Link to recordings, videos and articles instead of storing copies here, and do not paste lyrics.

## Checking the notes

```bash
python3 .claude/skills/curate/scripts/check_notes.py
```

It checks frontmatter, placement, sources, links and indexes, including the links on the website's home page.

The interactive pages have browser tests, which open each page in headless Chrome or Chromium and drive it:

```bash
python3 .claude/skills/curate/scripts/test_interactive.py
```

## The website

GitHub Pages builds the site from the `main` branch with Jekyll, using the settings in [`_config.yml`](_config.yml). Each push updates it within a few minutes. Notes become web pages, [`index.md`](index.md) is the home page, and the `inbox/` folder is left out.
