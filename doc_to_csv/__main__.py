"""python -m doc_to_csv invoice.pdf report.docx --out output"""
import argparse
import sys
from pathlib import Path

from .extract import read
from .output import save


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("files", nargs="+")
    p.add_argument("--out", default="output")
    a = p.parse_args()
    failed = False
    for f in a.files:
        try:
            paths = save(read(f), Path(f).stem, a.out)
            print(f"{f}: " + (", ".join(p.name for p in paths) or "no tables or fields found"))
        except Exception as e:                       # one bad file must not stop the others
            failed = True
            print(f"{f}: {e}", file=sys.stderr)
    raise SystemExit(failed)


if __name__ == "__main__":
    main()
