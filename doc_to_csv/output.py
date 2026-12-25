"""Write results as CSV files that are safe to open in Excel."""
import csv
import io
import re
from pathlib import Path

NUMBER = re.compile(r"[-+]?[\d,]*\.?\d+%?")


def safe(cell):
    """Excel runs cells starting with = + - @ as formulas, so a hostile document could attack
    whoever opens the CSV. A leading apostrophe turns them back into text."""
    if cell[:1] in ("=", "+", "-", "@") and not NUMBER.fullmatch(cell):
        return "'" + cell
    return cell


def to_csv(rows):
    buffer = io.StringIO()
    csv.writer(buffer, lineterminator="\n").writerows([safe(c) for c in r] for r in rows)
    return buffer.getvalue()


def files(document, stem):
    """{file name: CSV text}"""
    out = {f"{stem}_table{i}.csv": to_csv(t) for i, t in enumerate(document.tables, 1)}
    if document.fields:
        out[f"{stem}_fields.csv"] = to_csv([("field", "value"), *document.fields])
    return out


def save(document, stem, folder):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    paths = []
    for name, text in files(document, stem).items():
        (folder / name).write_text(text, encoding="utf-8-sig", newline="")   # the BOM helps Excel read UTF-8
        paths.append(folder / name)
    return paths
