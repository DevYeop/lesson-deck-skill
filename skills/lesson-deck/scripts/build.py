"""Build a standalone HTML lesson from reviewed JSON content."""

import argparse
import base64
import hashlib
import io
import json
import keyword
import re
import subprocess
import tokenize
from html import escape
from pathlib import Path
from string import Template
from tempfile import NamedTemporaryFile
from urllib.parse import urlsplit


ASSETS = Path(__file__).resolve().parents[1] / "assets"
ID = r"[a-z][a-z0-9-]*"
MEDIA = {".svg": "image/svg+xml", ".png": "image/png", ".jpg": "image/jpeg",
         ".jpeg": "image/jpeg", ".webp": "image/webp"}


def read_json(path):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"{path.name}: duplicate JSON key {key!r}")
            result[key] = value
        return result

    return json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)


def fields(value, required, optional=()):
    if not isinstance(value, dict):
        raise ValueError("Expected a JSON object")
    missing = set(required) - value.keys()
    unknown = value.keys() - set(required) - set(optional)
    if missing or unknown:
        raise ValueError(f"Missing keys: {sorted(missing)}; unknown keys: {sorted(unknown)}")


def plain(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Expected non-empty text")
    return escape(value)


def identifier(value):
    if not isinstance(value, str) or not re.fullmatch(ID, value):
        raise ValueError(f"Expected a lowercase identifier: {value!r}")
    return value


def items(value, minimum=1):
    if not isinstance(value, list) or len(value) < minimum:
        raise ValueError(f"Expected an array with at least {minimum} items")
    return value


def local_file(root, name):
    parts = name.split("/") if isinstance(name, str) else []
    if not parts or any(part in {"", ".", ".."} or "\\" in part or ":" in part for part in parts):
        raise ValueError(f"Expected a relative file path below the lesson source: {name!r}")
    path = root.joinpath(*parts).resolve(strict=True)
    if not path.is_relative_to(root) or not path.is_file():
        raise ValueError(f"Expected a file below the lesson source: {name!r}")
    return path


def source_link(url, label):
    if not isinstance(url, str) or any(char.isspace() for char in url):
        raise ValueError("Expected an absolute HTTP(S) source URL")
    parsed = urlsplit(url)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname or parsed.username is not None:
        raise ValueError("Expected an absolute HTTP(S) source URL without credentials")
    return f'<a href="{escape(url)}" target="_blank" rel="noopener noreferrer">{plain(label)}</a>'


def highlight_python(lines):
    colors = {tokenize.STRING: "literal", tokenize.NUMBER: "literal", tokenize.COMMENT: "comment"}
    tokens = [[] for _ in lines]
    try:
        for token in tokenize.generate_tokens(io.StringIO("\n".join(lines)).readline):
            (row, start), (last_row, end) = token.start, token.end
            css = colors.get(token.type)
            if token.type == tokenize.NAME and keyword.iskeyword(token.string):
                css = "keyword"
            if css and row == last_row and row <= len(lines):
                tokens[row - 1].append((start, end, css))
    except (IndentationError, tokenize.TokenError):
        # An excerpt can end inside a function, string or bracket.
        pass
    rendered = []
    for line, spans in zip(lines, tokens):
        pieces = []
        tail = 0
        for first, last, css in spans:
            pieces.append(escape(line[tail:first]))
            pieces.append(f'<span class="token-{css}">{escape(line[first:last])}</span>')
            tail = last
        pieces.append(escape(line[tail:]))
        rendered.append("".join(pieces))
    return "\n".join(rendered)


def render_code(block, root):
    fields(block, ("type", "path", "language", "first", "last"), ("url", "revision"))
    filename = block["path"]
    first, last = block["first"], block["last"]
    if type(first) is not int or type(last) is not int or not 1 <= first <= last or last - first >= 6:
        raise ValueError("Use a 1-based code range of at most six lines")
    path = local_file(root, filename)
    if "revision" in block:
        revision = block["revision"]
        if not isinstance(revision, str) or not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", revision):
            raise ValueError("Use a full Git commit ID for a pinned excerpt")
        git_root = Path(subprocess.check_output(
            ["git", "rev-parse", "--show-toplevel"], cwd=root, encoding="utf-8"
        ).strip())
        committed_path = path.relative_to(git_root.resolve()).as_posix()
        content = subprocess.check_output(
            ["git", "show", f"{revision}:{committed_path}"], cwd=git_root
        ).decode("utf-8-sig")
    else:
        content = path.read_text(encoding="utf-8-sig")
    lines = content.splitlines()
    if last > len(lines):
        raise ValueError(f"{filename}: excerpt ends at {last}, file has {len(lines)} lines")
    lines = lines[first - 1:last]
    language = plain(block["language"])
    excerpt = highlight_python(lines) if language.casefold() == "python" else escape("\n".join(lines))
    caption = plain(f"{filename} · {first}–{last}")
    if "url" in block:
        caption = source_link(block["url"], f"{filename} · {first}–{last}")
    return (
        f'<figure class="snippet"><figcaption>{caption}<span>{language}</span>'
        '<button type="button" data-copy hidden></button></figcaption>'
        f'<pre tabindex="0"><code>{excerpt}</code></pre></figure>'
    )


def render_block(block, root):
    if not isinstance(block, dict):
        raise ValueError("Expected a content block object")
    kind = block.get("type")
    if kind == "text":
        fields(block, ("type", "text"))
        return f'<p class="message" data-editable>{plain(block["text"])}</p>'
    if kind == "code":
        return render_code(block, root)
    if kind == "image":
        fields(block, ("type", "path", "alt"), ("caption",))
        path = local_file(root, block["path"])
        mime = MEDIA.get(path.suffix.lower())
        if not mime:
            raise ValueError(f"Unsupported image format: {path.suffix}")
        caption = f'<figcaption>{plain(block["caption"])}</figcaption>' if "caption" in block else ""
        payload = base64.b64encode(path.read_bytes()).decode("ascii")
        return f'<figure class="image"><img src="data:{mime};base64,{payload}" alt="{plain(block["alt"])}">{caption}</figure>'
    if kind == "cards":
        fields(block, ("type", "items"))
        cards = []
        for card in items(block["items"], 2):
            fields(card, ("title", "text"))
            cards.append(f'<li><strong>{plain(card["title"])}</strong><p data-editable>{plain(card["text"])}</p></li>')
        return f'<ul class="cards">{"".join(cards)}</ul>'
    if kind == "checklist":
        fields(block, ("type", "items"))
        rows = "".join(f'<li><label><input type="checkbox"> {plain(row)}</label></li>' for row in items(block["items"]))
        return f'<ul class="checklist">{rows}</ul>'
    if kind == "table":
        fields(block, ("type", "headers", "rows", "caption"))
        headers = items(block["headers"])
        columns = "".join(f'<th scope="col">{plain(cell)}</th>' for cell in headers)
        rows = []
        for row in items(block["rows"]):
            if len(items(row)) != len(headers):
                raise ValueError("Every table row must match the header count")
            values = "".join(f"<td>{plain(cell)}</td>" for cell in row[1:])
            rows.append(f'<tr><th scope="row">{plain(row[0])}</th>{values}</tr>')
        return (f'<div class="table-wrap" tabindex="0"><table><caption>{plain(block["caption"])}</caption>'
                f'<thead><tr>{columns}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>')
    raise ValueError(f"Unknown block type: {kind!r}")


def render_sources(values):
    if values == []:
        return ""
    links = []
    for value in items(values):
        fields(value, ("label", "url"))
        links.append(source_link(value["url"], value["label"]))
    return f'<footer class="sources">{"".join(links)}</footer>'


def render(spec, root, notes=None):
    fields(spec, ("id", "title", "lang", "chapters"))
    deck_id = identifier(spec["id"])
    lang = spec["lang"]
    if lang not in {"ko", "en"}:
        raise ValueError("Supported interface languages: ko, en")
    chapters, sections, known_ids = [], [], set()
    for chapter in items(spec["chapters"]):
        fields(chapter, ("title", "slides"))
        buttons = []
        for slide in items(chapter["slides"]):
            fields(slide, ("id", "file", "title", "blocks"), ("sources",))
            slide_id = identifier(slide["id"])
            if slide_id in known_ids:
                raise ValueError(f"Duplicate slide ID: {slide_id}")
            known_ids.add(slide_id)
            number = len(sections) + 1
            file = plain(slide["file"])
            buttons.append(f'<li><button type="button" data-go="{number}">{file}</button></li>')
            body = "".join(render_block(block, root) for block in items(slide["blocks"]))
            sources = render_sources(slide.get("sources", []))
            note = ""
            if notes is not None and slide_id in notes:
                note = f'<template class="presenter-note">{plain(notes[slide_id])}</template>'
            sections.append(
                f'<section class="slide" data-file="{file}" hidden>'
                f'<h1 tabindex="-1">{plain(slide["title"])}</h1>{body}{sources}{note}</section>'
            )
        chapters.append(f'<details open><summary>{plain(chapter["title"])}</summary><ul>{"".join(buttons)}</ul></details>')
    if notes is not None and notes.keys() - known_ids:
        raise ValueError(f"Unknown notes slide IDs: {sorted(notes.keys() - known_ids)}")

    instructor = notes is not None
    labels = {
        "ko": ("목차", "이전 장", "다음 장", "발표자 노트", "닫기"),
        "en": ("Contents", "Previous slide", "Next slide", "Presenter notes", "Close"),
    }
    contents, previous, following, note_label, close = labels[lang]
    title = plain(spec["title"])
    if instructor:
        title += f" · {note_label}"
    revision = hashlib.sha256("".join(sections).encode()).hexdigest()[:16]
    mode = "instructor" if instructor else "public"
    return Template((ASSETS / "deck.html").read_text(encoding="utf-8")).substitute(
        lang=lang, title=title, key=f"{deck_id}:{mode}:{revision}", contents=contents,
        previous=previous, following=following, close=close,
        chapters="".join(chapters), slides="".join(sections),
        css=(ASSETS / "deck.css").read_text(encoding="utf-8"),
        js=(ASSETS / "deck.js").read_text(encoding="utf-8"),
        note_button=(f'<button type="button" id="toggle-notes" aria-pressed="false">{note_label}</button>'
                     if instructor else ""),
        note_panel=(f'<aside id="notes" aria-label="{note_label}" hidden></aside>' if instructor else ""),
    )


def write_html(directory, content):
    directory.mkdir(parents=True, exist_ok=True)
    output = directory / "index.html"
    temporary = NamedTemporaryFile(mode="w", encoding="utf-8", newline="\n", dir=directory, delete=False)
    temp_path = Path(temporary.name)
    try:
        with temporary:
            temporary.write(content)
        temp_path.replace(output)
    finally:
        temp_path.unlink(missing_ok=True)
    print(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("deck", type=Path)
    parser.add_argument("--public-dir", type=Path, required=True)
    parser.add_argument("--notes", type=Path)
    parser.add_argument("--instructor-dir", type=Path)
    args = parser.parse_args()
    if (args.notes is None) != (args.instructor_dir is None):
        parser.error("--notes and --instructor-dir must be supplied together")
    try:
        spec_path = args.deck.resolve(strict=True)
        public_dir = args.public_dir.resolve()
        if spec_path.is_relative_to(public_dir):
            raise ValueError("Use a dedicated public output directory outside the source files")
        spec = read_json(spec_path)
        public_html = render(spec, spec_path.parent)
        if args.notes is not None:
            instructor_dir = args.instructor_dir.resolve()
            notes_path = args.notes.resolve(strict=True)
            if (instructor_dir.is_relative_to(public_dir) or public_dir.is_relative_to(instructor_dir)
                    or notes_path.is_relative_to(public_dir)):
                raise ValueError("Public output must be separate from instructor output and notes")
            notes = read_json(notes_path)
            if not isinstance(notes, dict):
                raise ValueError("Notes must be an object keyed by slide ID")
            instructor_html = render(spec, spec_path.parent, notes)
            write_html(instructor_dir, instructor_html)
        write_html(public_dir, public_html)
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Build failed: {error}\n")


if __name__ == "__main__":
    main()
