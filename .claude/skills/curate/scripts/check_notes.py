#!/usr/bin/env python3
"""Check the study notes: frontmatter, placement, sources, links and indexes.

Usage: check_notes.py [repository root]
Exits with 1 if there are problems. Needs only the standard library.
"""
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote

DANCES = ("salsa", "bachata", "tango", "shared")
TOPICS = ("music", "instruments", "culture", "listening", "practice")
ALLOWED = {
    "dance": DANCES,
    "topic": TOPICS,
    "level": ("beginner", "intermediate", "advanced"),
    "status": ("draft", "reviewed"),
}
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
HEADING = re.compile(r"^ {0,3}(#{1,6})\s+(.+?)\s*#*\s*$")
CURRICULUM = ("learning-path.md", "essential-listening.md")


def prose(text):
    """Return the text without frontmatter and fenced code blocks."""
    text = re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.S)
    kept, fence = [], None
    for line in text.splitlines():
        mark = re.match(r" {0,3}(`{3,}|~{3,})(.*)$", line)
        if fence:
            if mark and mark[1].startswith(fence) and not mark[2].strip():
                fence = None
        elif mark:
            fence = mark[1]
        else:
            kept.append(line)
    return "\n".join(kept)


def anchors(text):
    """Return the heading anchors that GitHub generates."""
    found, seen = set(), {}
    for line in prose(text).splitlines():
        match = HEADING.match(line)
        if match:
            title = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", match[2])
            slug = re.sub(r"[^\w\- ]", "", title.lower()).replace(" ", "-")
            count = seen.get(slug, 0)
            seen[slug] = count + 1
            found.add(f"{slug}-{count}" if count else slug)
    return found


def sections(text):
    """Return the text under each level 2 heading."""
    found, title = {}, None
    for line in prose(text).splitlines():
        match = HEADING.match(line)
        if match and len(match[1]) <= 2:
            title = match[2] if len(match[1]) == 2 else None
        elif title:
            found[title] = found.get(title, "") + line + "\n"
    return found


def frontmatter(text):
    match = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not match:
        return None
    pairs = (line.split(":", 1) for line in match[1].splitlines() if ":" in line)
    return {k.strip(): v.split(" #")[0].strip().strip("\"'") for k, v in pairs}


def local_links(path, text):
    """Return (link, resolved path, anchor) for each link within the repository."""
    found = []
    for link in LINK.findall(re.sub(r"`[^`\n]+`", "", prose(text))):
        if not re.match(r"[a-z][a-z0-9+.-]*:", link, re.I):
            target, _, anchor = link.partition("#")
            file = (path.parent / unquote(target)).resolve() if target else path
            found.append((link, file, unquote(anchor)))
    return found


def check_note(path, dance, parts, text):
    if len(parts) != 2 or parts[0] not in TOPICS:
        yield "not in a topic folder"
        return
    if dance == "shared" and parts[0] == "listening":
        yield "listening guides belong to one dance, not shared"
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", path.stem):
        yield "file name is not kebab-case"
    meta = frontmatter(text)
    if meta is None:
        yield "no frontmatter"
    else:
        if not meta.get("title"):
            yield "no title"
        for key, values in ALLOWED.items():
            if meta.get(key) not in values:
                yield f"{key} must be one of: {', '.join(values)}"
        if meta.get("dance") in DANCES and meta["dance"] != dance:
            yield f"dance is {meta['dance']} but the folder is {dance}"
        if meta.get("topic") in TOPICS and meta["topic"] != parts[0]:
            yield f"topic is {meta['topic']} but the folder is {parts[0]}"
        if meta.get("status") == "reviewed" and "(unverified)" in text:
            yield "status is reviewed but a claim is marked (unverified)"
    if not re.search(r"^\s*[-*] \S", sections(text).get("Sources", ""), re.M):
        yield "no list under ## Sources"



class BackLinks(HTMLParser):
    """Collect (href, data-note) from every <a data-note> in a page, whatever the attribute quoting."""

    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "a" and "data-note" in attrs:
            self.links.append((attrs.get("href"), attrs["data-note"] or ""))


def check_back_links(page):
    """Interactive pages link back to their note as <a href="note.html" data-note="note.md">.

    The .md file and its section must exist, and href must be the note's web address
    (a README.md is served as its folder)."""
    parser = BackLinks()
    parser.feed(page.read_text(encoding="utf-8"))
    problems = []
    for href, link in parser.links:
        note, _, anchor = link.partition("#")
        target = (page.parent / unquote(note)).resolve()
        if not target.is_file():
            problems.append(f"broken link: {link}")
        elif anchor and target.suffix == ".md" and unquote(anchor) not in anchors(target.read_text(encoding="utf-8")):
            problems.append(f"no such heading: {link}")
        web = re.sub(r"README\.md$", "", note)
        web = web[:-3] + ".html" if web.endswith(".md") else web
        web += f"#{anchor}" if anchor else ""
        if href != web:
            problems.append(f'href should be "{web}" for data-note "{link}"')
    return problems

def main():
    default = Path(__file__).resolve().parents[4]
    root = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else default
    if not all((root / d / "README.md").is_file() for d in DANCES):
        sys.exit(f"{root} does not have a README.md in each of: {', '.join(DANCES)}")

    problems, notes = [], 0
    # Pages outside the dance folders whose links must work too: the README, the website's home page, interactive/.
    files = [p for p in (root / "README.md", root / "index.md", root / "interactive" / "README.md") if p.is_file()]
    for dance in DANCES:
        base = root / dance
        index = base / "README.md"
        indexed = {}
        for title, body in sections(index.read_text(encoding="utf-8")).items():
            for _, target, _ in local_links(index, body):
                indexed.setdefault(target, set()).add(title.lower())
        drafts = {t for line in index.read_text(encoding="utf-8").splitlines() if "(draft)" in line
                  for _, t, _ in local_links(index, line)}
        if dance != "shared":
            problems += [(base / n, "missing") for n in CURRICULUM if not (base / n).is_file()]
        for path in sorted(base.rglob("*.md")):
            files.append(path)
            if path in (index, root / "shared" / "glossary.md"):
                continue
            if dance != "shared" and path.parent == base and path.name in CURRICULUM:
                continue
            notes += 1
            text = path.read_text(encoding="utf-8")
            problems += [(path, p) for p in check_note(path, dance, path.relative_to(base).parts, text)]
            if path not in indexed:
                problems.append((path, f"not linked from a section of {dance}/README.md"))
            elif path.parent.name not in indexed[path]:
                problems.append((path, f"linked from the wrong section of {dance}/README.md"))
            else:
                status = (frontmatter(text) or {}).get("status")
                if status in ALLOWED["status"] and (status == "draft") != (path in drafts):
                    problems.append((path, f"status is {status}, but (draft) in {dance}/README.md does not match"))
    for path in files:
        for link, target, anchor in local_links(path, path.read_text(encoding="utf-8")):
            if not target.exists():
                problems.append((path, f"broken link: {link}"))
            elif anchor and target.suffix == ".md" and anchor not in anchors(target.read_text(encoding="utf-8")):
                problems.append((path, f"no such heading: {link}"))

    for page in sorted((root / "interactive").glob("*.html")):
        problems += [(page, p) for p in check_back_links(page)]

    for path, problem in problems:
        print(f"{path.relative_to(root)}: {problem}")
    inbox = root / "inbox"
    waiting = [p for p in inbox.iterdir() if p.name != "done" and not p.name.startswith(".")] if inbox.is_dir() else []
    print(f"{notes} notes, {len(problems)} problems, {len(waiting)} inbox items waiting")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
