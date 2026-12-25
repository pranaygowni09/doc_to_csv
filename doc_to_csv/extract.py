"""Read tables and "Label: value" fields from PDF, Word and text files."""
import re
from dataclasses import dataclass, field
from pathlib import Path

FIELD = re.compile(r"^\s*([A-Za-z][A-Za-z0-9 /&().#'-]{1,40}?)\s*[:\t]\s*(\S.*?)\s*$")


@dataclass
class Document:
    tables: list = field(default_factory=list)      # each table is a list of rows of strings
    fields: list = field(default_factory=list)      # (label, value) pairs in reading order


def clean(cell):
    return " ".join(str(cell or "").split())


def tidy(table):
    """Clean every cell, drop empty rows and columns, and make all rows equally long."""
    rows = [[clean(c) for c in r] for r in table]
    rows = [r for r in rows if any(r)]
    width = max(map(len, rows), default=0)
    rows = [r + [""] * (width - len(r)) for r in rows]
    used = [j for j in range(width) if any(r[j] for r in rows)]
    return [[r[j] for j in used] for r in rows]


def find_fields(text):
    out = []
    for line in text.splitlines():
        m = FIELD.match(line)
        if m and not m[2].startswith("//"):         # "https://..." is not a field
            out.append((clean(m[1]), clean(m[2])))
    return out


def join_continued(tables):
    """Merge a table that continues on the next page and repeats its header row."""
    out = []
    for t in tables:
        if out and t and out[-1][0] == t[0] and len(t) > 1:
            out[-1].extend(t[1:])
        elif t:
            out.append(t)
    return out


def _pdf(path):
    import pdfplumber
    tables, text = [], []
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            tables += [tidy(t) for t in page.extract_tables()]
            text.append(page.extract_text() or "")
    if not any(s.strip() for s in text):
        raise ValueError("This PDF has no text layer (it is probably a scan). Run OCR on it first.")
    return tables, "\n".join(text)


def _docx(path):
    import docx
    d = docx.Document(path)
    return ([tidy([[c.text for c in r.cells] for r in t.rows]) for t in d.tables],
            "\n".join(p.text for p in d.paragraphs))


def _txt(path):
    """Text tables: neighbouring lines that share a | or tab separator, or 2+ spaces."""
    text = Path(path).read_text(encoding="utf-8-sig", errors="replace")
    tables, block = [], []
    for line in text.splitlines() + [""]:
        sep = r"\|" if "|" in line else r"\t| {2,}"
        cells = re.split(sep, line.strip().strip("|"))
        if len(cells) > 1 and (not block or len(cells) == len(block[0])):
            if not all(re.fullmatch(r"\s*:?-{2,}:?\s*", c) for c in cells):     # Markdown rule line
                block.append(cells)
        else:
            if len(block) > 1:
                tables.append(tidy(block))
            block = []
    return tables, text


READERS = {".pdf": _pdf, ".docx": _docx, ".txt": _txt, ".md": _txt}


def read(path):
    path = Path(path)
    reader = READERS.get(path.suffix.lower())
    if reader is None:
        raise ValueError(f"Unsupported file type {path.suffix!r}. Supported: {', '.join(READERS)}")
    tables, text = reader(path)
    return Document(join_continued(tables), find_fields(text))
