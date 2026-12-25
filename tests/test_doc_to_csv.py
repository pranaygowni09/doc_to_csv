import csv

import docx
import pytest

from doc_to_csv.extract import find_fields, join_continued, read, tidy
from doc_to_csv.output import safe, save, to_csv


def test_tidy_cleans_pads_and_drops_empty_parts():
    assert tidy([["a\nb", None, " c "], [None, "", ""], ["d"]]) == [["a b", "c"], ["d", ""]]


def test_fields_are_found_and_urls_are_not():
    text = "Invoice No: 42\nsee https://example.com\nhttps://example.com\nTotal : ₹1,200.50\nno label here"
    assert find_fields(text) == [("Invoice No", "42"), ("Total", "₹1,200.50")]


def test_a_table_continued_on_the_next_page_is_joined():
    h = ["Item", "Price"]
    assert join_continued([[h, ["a", "1"]], [h, ["b", "2"]]]) == [[h, ["a", "1"], ["b", "2"]]]


@pytest.mark.parametrize("text", ["Item | Price\nPen | 10\nBook | 50\n",
                                  "| Item | Price |\n|---|---|\n| Pen | 10 |\n| Book | 50 |\n",
                                  "Item   Price\nPen    10\nBook   50\n"])
def test_text_tables(tmp_path, text):
    f = tmp_path / "t.txt"
    f.write_text(text, encoding="utf-8")
    assert read(f).tables == [[["Item", "Price"], ["Pen", "10"], ["Book", "50"]]]


def test_word_document_to_csv_files(tmp_path):
    d = docx.Document()
    d.add_paragraph("Customer: Asha Rao")
    t = d.add_table(2, 2)
    for cell, text in zip((c for r in t.rows for c in r.cells), ("Item", "Note", "Pen", "blue, fine")):
        cell.text = text
    d.save(tmp_path / "bill.docx")
    paths = save(read(tmp_path / "bill.docx"), "bill", tmp_path / "out")
    assert [p.name for p in paths] == ["bill_table1.csv", "bill_fields.csv"]
    with open(paths[0], encoding="utf-8-sig", newline="") as f:
        assert list(csv.reader(f)) == [["Item", "Note"], ["Pen", "blue, fine"]]


def test_formulas_are_neutralised_but_numbers_are_kept():
    assert safe("=HYPERLINK(1)") == "'=HYPERLINK(1)" and safe("@x") == "'@x"
    assert [safe(x) for x in ("-5", "+1,200.50", "-3%", "abc", "")] == ["-5", "+1,200.50", "-3%", "abc", ""]
    assert to_csv([["a,b", "c"]]) == '"a,b",c\n'


def test_unsupported_files_are_refused(tmp_path):
    with pytest.raises(ValueError, match="Unsupported"):
        read(tmp_path / "x.exe")
