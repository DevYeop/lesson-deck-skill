"""Verify the bundled exercise and both HTML editions without a browser."""

import base64
import json
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples" / "text-search"
BUILDER = ROOT / "skills" / "lesson-deck" / "scripts" / "build.py"


class DeckHTML(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.excerpts = []
        self.images = []
        self.notes = []
        self.slides = 0
        self.capture = None
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "section" and attrs.get("class") == "slide":
            self.slides += 1
        if tag == "img":
            self.images.append((attrs["src"], attrs["alt"]))
        if tag == "code":
            self.excerpts.append("")
            self.capture = self.excerpts
        if tag == "template" and attrs.get("class") == "presenter-note":
            self.notes.append("")
            self.capture = self.notes

    def handle_data(self, data):
        if self.capture is not None:
            self.capture[-1] += data

    def handle_endtag(self, tag):
        if tag in ("template", "code"):
            self.capture = None


def check(ok, label):
    if not ok:
        raise SystemExit(f"FAIL: {label}")
    print(f"PASS: {label}")


def main():
    for query, expected in (("coffee", "Iced Coffee"), ("COFFEE", "Iced Coffee"), ("water", ""), ("", "")):
        output = subprocess.check_output([sys.executable, str(EXAMPLE / "search.py"), query], text=True)
        check(output.strip() == expected, f"exercise query {query!r}")

    with TemporaryDirectory() as temp:
        out = Path(temp)
        public = out / "public"
        instructor = out / "instructor"
        notes = EXAMPLE / "notes.example.json"
        command = [sys.executable, str(BUILDER), str(EXAMPLE / "lesson.json"), "--public-dir", str(public)]
        subprocess.run(command, check=True, capture_output=True)
        public_only = (public / "index.html").read_bytes()
        subprocess.run([*command, "--notes", str(notes), "--instructor-dir", str(instructor)],
                       check=True, capture_output=True)
        public_again = (public / "index.html").read_bytes()
        check(public_only == public_again, "public file is identical with or without the notes option")

        public_html = public_only.decode()
        public_deck = DeckHTML(public_html)
        instructor_deck = DeckHTML((instructor / "index.html").read_text(encoding="utf-8"))
        note_text = list(json.loads(notes.read_text(encoding="utf-8")).values())
        check(public_deck.slides == instructor_deck.slides == 4, "four slides in both editions")
        check(not public_deck.notes and 'id="toggle-notes"' not in public_html
              and all(note not in public_html for note in note_text), "public HTML contains no note data or controls")
        check(instructor_deck.notes == note_text, "instructor HTML contains the expected notes")

        code = (EXAMPLE / "search.py").read_text(encoding="utf-8").splitlines()
        check(public_deck.excerpts == ["\n".join(code[4:9])], "excerpt matches search.py lines 5-9")
        image, alt = public_deck.images[0]
        mime, data = image.split(",", 1)
        check(mime == "data:image/svg+xml;base64" and bool(alt)
              and base64.b64decode(data) == (EXAMPLE / "search-flow.svg").read_bytes(),
              "the local diagram is embedded with alternative text")

        rejected = subprocess.run(
            [*command, "--notes", str(notes), "--instructor-dir", str(public / "private")],
            capture_output=True,
        )
        check(rejected.returncode != 0 and not (public / "private").exists(),
              "an instructor output nested under the public directory is rejected")


if __name__ == "__main__":
    main()
