# Lesson input

Keep `lesson.json` next to the approved images and runnable source files it references. Use UTF-8. The builder escapes text and accepts structured blocks.

| Object | Required fields | Optional fields |
| --- | --- | --- |
| Deck | `id`, `title`, `lang` (`ko` or `en`), `chapters` | |
| Chapter | `title`, `slides` | |
| Slide | `id`, `file` (display name for the tab), `title`, `blocks` | `sources` |
| Source | `label`, absolute HTTP(S) `url` | |

Deck and slide IDs start with a lowercase letter and use lowercase ASCII letters, digits and hyphens. Slide IDs are unique in the deck. For a code slide, use the actual practice filename as the display name. Put dates in filenames when the destination project uses dated lesson sources.

| Block `type` | Fields |
| --- | --- |
| `text` | `text` |
| `image` | `path`, `alt` and optional `caption`. SVG, PNG, JPEG and WebP are embedded. |
| `code` | `path`, `language`, inclusive one-based `first` and `last`. Aim for four to six lines. Optional `revision` is a full Git commit ID and optional `url` is the verified public file URL, including a range fragment when available. |
| `cards` | `items`, an array of at least two objects with `title` and `text`. |
| `checklist` | `items`, an array of text labels. |
| `table` | `caption`, `headers` (array of text) and `rows` (arrays of text matching the header count). The first cell labels the row. |

File paths use forward slashes and stay under the lesson folder. With `revision`, Git reads the excerpt from the committed file, even when the working copy contains local edits. Keep the learner-facing source checked out, and verify the linked revision and line numbers if a link is supplied. Without `revision`, the builder reads the working file. Shorten lines or use a tighter excerpt when horizontal scrolling would hide the main point.

Save instructor notes in a separate `notes.private.json` or another appropriately protected location. The JSON object maps slide IDs to note strings. Keep the notes and their HTML outside the dedicated public directory. In a project with public Git history, ignore private notes and instructor output or keep them outside the checkout. Build with Python 3.9+.

```text
python /path/to/lesson-deck/scripts/build.py lesson.json --public-dir dist/public
python /path/to/lesson-deck/scripts/build.py lesson.json --public-dir dist/public --notes notes.private.json --instructor-dir dist/instructor
```

The output in each directory is `index.html`. Assets are embedded and the presentation works offline. Source links are outbound and need a connection. When diagrams are authored in Mermaid, save the `.mmd` alongside an exported static SVG. Use an original local drawing when it better fits the lesson.
