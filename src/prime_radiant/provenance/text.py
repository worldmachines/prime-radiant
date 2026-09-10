"""Plain-text extraction and normalisation for source snapshots.

The extraction has one job: turn a fetched HTML page into text in which a sentence
an author copied from the rendered page still appears **verbatim** (modulo
whitespace). It therefore keeps every content element — paragraphs, headings,
lists, tables, infoboxes — and drops only what the reader never sees as prose:
scripts, styles, the ``[12]`` citation superscripts, edit-section links,
navboxes, the reference list, and category links.

PDFs go through :func:`pdf_to_text` (pypdf) instead, and land in the same
normalised shape — one text line per line the extractor emits, whitespace
collapsed — so a ``quoted_span`` is checked the same way whatever the source
format was.

Everything here is deterministic; the sha256 of the output is the snapshot's
content address, so this module must not change behaviour casually — a change
invalidates every stored hash. Bump ``EXTRACTOR_VERSION`` if it ever does.
``"2"`` adds the PDF path; the HTML/plain-text paths are byte-identical to
``"1"``, so every snapshot stored under ``"1"`` still hashes to its own name.
"""

from __future__ import annotations

import hashlib
import html
import io
import re
import unicodedata
from html.parser import HTMLParser

EXTRACTOR_VERSION = "2"

# Tags whose entire subtree is invisible prose-wise.
_SKIP_TAGS = frozenset({"script", "style", "noscript", "template", "head", "svg", "math"})
# Class names (MediaWiki output) whose subtree is chrome, not content.
_SKIP_CLASSES = frozenset({
    "reference",          # the [n] superscripts
    "mw-editsection",     # [edit] links
    "reflist",            # the references list
    "mw-references-wrap",
    "navbox",
    "navbox-styles",
    "catlinks",
    "printfooter",
    "mw-jump-link",
    "noprint",
    "sistersitebox",
    "metadata",           # maintenance templates
    "ambox",
    "mw-empty-elt",
    "mw-cite-backlink",
})
# Elements that break lines.
_BLOCK_TAGS = frozenset({
    "p", "div", "section", "article", "aside", "header", "footer", "main",
    "h1", "h2", "h3", "h4", "h5", "h6",
    "ul", "ol", "li", "dl", "dt", "dd",
    "table", "thead", "tbody", "tfoot", "tr", "td", "th", "caption",
    "blockquote", "pre", "hr", "br", "figure", "figcaption", "summary", "details",
})
_VOID_TAGS = frozenset({
    "area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta",
    "param", "source", "track", "wbr",
})


class _TextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self._stack: list[tuple[str, bool]] = []   # (tag, skipping)
        self._skip_depth = 0
        self._parts: list[str] = []

    # -- helpers ---------------------------------------------------------- #
    def _classes(self, attrs) -> set[str]:
        for k, v in attrs:
            if k == "class" and v:
                return set(v.split())
        return set()

    def _newline(self) -> None:
        if self._parts and self._parts[-1] != "\n":
            self._parts.append("\n")

    # -- parser callbacks ------------------------------------------------- #
    def handle_starttag(self, tag, attrs):
        skipping = tag in _SKIP_TAGS or bool(self._classes(attrs) & _SKIP_CLASSES)
        if tag in _BLOCK_TAGS and not self._skip_depth:
            self._newline()
        if tag in _VOID_TAGS:
            return
        self._stack.append((tag, skipping))
        if skipping:
            self._skip_depth += 1

    def handle_startendtag(self, tag, attrs):
        if tag in _BLOCK_TAGS and not self._skip_depth:
            self._newline()

    def handle_endtag(self, tag):
        # Pop to the matching open tag, tolerating unbalanced input.
        for i in range(len(self._stack) - 1, -1, -1):
            t, skipping = self._stack[i]
            if t == tag:
                for _, s in self._stack[i:]:
                    if s:
                        self._skip_depth -= 1
                del self._stack[i:]
                break
        if tag in _BLOCK_TAGS and not self._skip_depth:
            self._newline()

    def handle_data(self, data):
        if self._skip_depth or not data:
            return
        self._parts.append(data)

    def text(self) -> str:
        return "".join(self._parts)


def _clean_lines(raw: str) -> str:
    raw = raw.replace(" ", " ").replace("­", "")   # nbsp, soft hyphen
    lines = []
    for line in raw.split("\n"):
        line = " ".join(line.split())
        if line:
            lines.append(line)
    return "\n".join(lines) + ("\n" if lines else "")


def html_to_text(markup: str) -> str:
    """Render HTML to normalised plain text (one block element per line)."""
    parser = _TextExtractor()
    parser.feed(markup)
    parser.close()
    return _clean_lines(parser.text())


def plain_to_text(body: str) -> str:
    """Normalise a non-HTML body (text/plain, wikitext) the same way."""
    return _clean_lines(html.unescape(body))


PDF_MAGIC = b"%PDF-"


class PdfExtractionError(RuntimeError):
    """The bytes are not a PDF, or pypdf could not read them."""


def looks_like_pdf(data: bytes) -> bool:
    """True iff the body starts with the PDF magic (allowing leading junk bytes)."""
    return data[:1024].lstrip()[:5] == PDF_MAGIC


def pdf_to_text(data: bytes) -> str:
    """Extract a PDF's text layer, normalised like :func:`html_to_text`.

    Deterministic by construction: pages in document order, only each page's
    text layer, nothing from the document metadata (which carries creation
    timestamps and would move the sha256 between otherwise identical fetches).
    A PDF with no text layer — a pure scan — yields ``""``, which the callers
    treat exactly as they treat any other unextractable body.
    """
    if not looks_like_pdf(data):
        raise PdfExtractionError("body does not start with %PDF-")
    from pypdf import PdfReader          # imported lazily: only PDF fetches pay for it

    try:
        reader = PdfReader(io.BytesIO(data))
        pages = [page.extract_text() or "" for page in reader.pages]
    except Exception as e:  # noqa: BLE001 - a malformed PDF is a report, never a crash
        # pypdf raises PyPdfError subclasses for the cases it anticipates and
        # assorted ValueError/KeyError/struct.error for the ones it does not.
        # Either way the answer here is the same: this body is not extractable.
        raise PdfExtractionError(f"{type(e).__name__}: {e}") from e
    return _clean_lines("\n".join(pages))


def pdf_page_count(data: bytes) -> int | None:
    """Page count, or None if the bytes will not open. Never raises."""
    try:
        from pypdf import PdfReader
        return len(PdfReader(io.BytesIO(data)).pages)
    except Exception:  # noqa: BLE001 - a diagnostic, never a gate
        return None


_WS_RE = re.compile(r"\s+")


def normalize_ws(s: str) -> str:
    """Collapse all whitespace runs to single spaces and strip. Case-preserving."""
    return _WS_RE.sub(" ", s.replace(" ", " ")).strip()


_TYPOGRAPHY = str.maketrans({
    "‘": "'", "’": "'", "‚": "'", "‛": "'",
    "“": '"', "”": '"', "„": '"', "‟": '"',
    "–": "-", "—": "-", "−": "-", "‐": "-", "‑": "-",
    "…": "...",
})


def normalize_loose(s: str) -> str:
    """``normalize_ws`` plus typographic folding (curly quotes, dashes, NFKC).

    Used only when the strict match fails; a loose hit is still reported as a
    match but callers can distinguish the two via :func:`verify.find_span`.
    """
    return normalize_ws(unicodedata.normalize("NFKC", s).translate(_TYPOGRAPHY))


def sha256_text(text: str) -> str:
    """Content address of a snapshot body: sha256 over UTF-8 bytes."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()
