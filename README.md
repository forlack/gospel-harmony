# A Harmony of the Gospels

A readable, web-based harmony of the four gospels. Each of the 136 events leads with the
fullest account; the other gospels sit alongside it in a panel. **Click any verse and the
panel shows exactly the verses that line up with it.**

**→ [Read it here](https://forlack.github.io/gospel-harmony/)**

![The reader, showing Mark 1:41 with its parallels in Matthew and Luke](docs/screenshot.png)

One self-contained HTML file. No server, no build step, no dependencies, no network — it
works offline and from `file://`.

---

## Using it

**Reading.** Scroll. Each event names its lead gospel and which others record it. The
parallel panel follows along as you read.

**Parallels.** Click a verse to see its counterparts. Where the alignment is known, the
panel opens with a boxed *Parallel to …* block containing just the matching verses; the
full accounts sit below it. Clicking pins the panel to that verse until you read on into
the next event.

**Search** — `/` or the search box. Handles free text (`wilderness`) and references
(`John 3:16`, `Mark 1`, `mt 5:3`). Arrow keys move through results, Enter opens.

**Keyboard**

| Key | Action |
|---|---|
| `/` | focus search |
| `j` / `n` | next event |
| `k` / `p` | previous event |
| `g` / `G` | first / last event |
| `s` | toggle settings |
| `?` | sources and credits |
| `Esc` | close search, then the panel |

**Deep links.** `#ev42` links an event, `#ev42/MAT3:1` a single verse. The URL updates as
you read, so any position is shareable.

**Settings** (the ☰ button) — translation, compare mode, line spacing, theme, and text
options. **Drag the divider** beside the panel to resize it; double-click it to reset.

Everything is remembered between visits — settings, panel size, and where you left off.

## Setup

Just open `index.html`. Nothing to install.

### Rebuilding from source

Needs Python 3 and `pdftotext` (from poppler-utils). The source documents are ~85 MB and
are **not** committed; fetch them first:

```sh
./build/fetch_sources.sh          # downloads the PDF and USFM texts, extracts text layers

python3 build/parse_toc.py        # PDF table of contents -> 136 events with refs
python3 build/parse_usfm.py       # USFM -> verse-level text, 2 translations
python3 build/extract_rows.py     # PDF table geometry -> verse-level parallel rows
python3 build/compile.py          # join everything -> data/harmony.json
python3 build/build_site.py       # -> index.html (self-contained, data inlined)
```

`data/*.json` is committed, so you can rebuild `index.html` without downloading anything.

Markdown export, if you want the harmony as a document:

```sh
python3 build/export_md.py        # all 136 events, KJV
python3 build/export_md.py 5 BSB  # first 5 events, BSB
```

### Hosting

The site is a single file at the repository root, so GitHub Pages serves it directly from
`main` / root — no workflow or build action needed. Any static host works the same way.

## How it works

### Two sources, kept separate

The PDF's four-column tables are hostile to text extraction: column widths change per
event, Greek is interleaved on alternating rows, and rows span page breaks. But the PDF's
**table of contents** already encodes the harmony — 136 events, each with title and
parallel references. So structure and text come from different places:

- **Structure** — event list, order, titles, parallel refs — parsed from the TOC.
- **Text** — clean verse-level English — parsed from the KJV and BSB USFM releases.

No scripture is scraped out of the table bodies, so there are no extraction artifacts in
what you read.

### Verse-level alignment

The TOC only says which passages belong to an event. Finer alignment comes from the
tables' *geometry* rather than their text (`build/extract_rows.py`):

- an event begins at the heading `Event N`;
- its header row (MATTHEW / MARK / LUKE / JOHN) fixes that table's column x-ranges;
- every English row is echoed in Greek, so the Greek bands are reliable row separators;
- verse references inside an English band are assigned to a column by x position.

Each table row is one parallel group. Extracted refs are then constrained to the verses
the event actually contains, which discards bleed across page boundaries.

**Coverage: 3665 of 3775 verse slots (97%).** Anything unmatched falls back to
event-level parallels — the full accounts are always shown.

### Choosing the lead account

`compile.py` picks the account with the most words, a decent proxy for "most detailed".
To override, add event IDs to `data/lead-overrides.json` and re-run `compile.py` and
`build_site.py`:

```json
{ "15": "JHN", "23": "MRK" }
```

Overrides are marked `"leadSource": "manual"` so hand picks stay distinguishable.

## Translations

Both are public domain, which is why they can be bundled offline:

| Code | Translation | Character |
|---|---|---|
| KJV | King James Version (1769) | Archaic; the traditional text. Default. Fullest verse set. |
| BSB | Berean Standard Bible | Contemporary English, released to the public domain in 2023. |

The KJV is public domain worldwide; a UK Crown letters-patent restricts *printing* it in
the United Kingdom, which does not affect use here. Modern translations (NIV, ESV, NLT,
CSB, NASB) are restrictively licensed and cannot be bundled — the BSB is the closest
freely-licensed equivalent. Adding a translation takes one line in `TRANSLATIONS` in
`build/parse_usfm.py`.

Where the KJV carries a verse the BSB treats as a footnoted variant (Matthew 17:21, 18:11,
23:14; Mark 7:16, 9:44, 9:46, 11:26, 15:28; Luke 17:36, 23:17; John 5:4), the reader shows
a small *not in BSB* marker rather than silently skipping it.

## Credits

**The harmony is Robert M. Sutherland's work.** The selection of the 136 events, their
chronological ordering, their titles, the parallel references, and the verse-by-verse
alignment recovered from his tables all come from *A Four-column Parallel and
Chronological Harmony of the Gospels of Matthew, Mark, Luke and John* (2020). This project
is a reading interface over that scholarship. His front matter grants reproduction
provided his authorship is acknowledged, so the credit is a condition of use, not a
courtesy — it appears in the app's colophon, the reading footer, and every export.
Greek text, textual apparatus and his commentary are not reproduced here.

[The original PDF](https://ebible.org/eng-web/helps/ParallelGospels.pdf) is freely
available and worth reading.

- **Scripture texts** — KJV and BSB, public domain, from the USFM releases at
  [eBible.org](https://ebible.org). Note the text here is *not* Sutherland's, whose book
  uses the World English Bible.
- **Icon** — head of Christ by *parkjisun* (the Noun Project), CC0, via Wikimedia Commons.
- **Code** — MIT.

## Known limitations

- ~2% of verses are never referenced by the TOC, mostly in Matthew and Mark; the body
  tables likely cover some of these.
- Events 45 and 133 yield no table rows and fall back to event-level parallels.
- Sutherland's bracketed editorial notes are not carried over.
