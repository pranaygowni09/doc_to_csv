# Doc to CSV

Turns documents into spreadsheets. It extracts tables, and labelled fields such as `Invoice No: 42`, from PDF, Word and text files and saves them as clean CSV files. It is built with Python, pdfplumber, python-docx and Streamlit.

## How it works

```
 PDF / Word / text ─► reader ─► tables ──► tidy ─► join pages ─► name_table1.csv
                        │
                        └─────► text ────► find "Label: value" ─► name_fields.csv
```

1. **Read.** Each file type has its own reader, and all of them return the same thing: tables and text.
2. **Tidy.** Line breaks inside cells are removed, empty rows and columns are dropped, and all rows get the same length.
3. **Join.** A long table is split over several PDF pages, and each page repeats the header. If two neighbouring tables have the same header, they become one.
4. **Find fields.** A pattern finds lines such as `Total: 1,200` and ignores web addresses.
5. **Write.** The CSV is saved so that Excel shows characters such as ₹ correctly.

## A security detail

Excel runs a cell that starts with `=` as a formula. A hostile document could hide one in a table and attack whoever opens the CSV. Such cells get a leading apostrophe, which turns them back into text. Ordinary numbers such as `-5` stay numbers.

## Run it

```
pip install -r requirements.txt
python -m doc_to_csv invoice.pdf report.docx --out output
streamlit run app.py
python -m pytest
```

Everything runs on your own computer. Documents are never uploaded.

## Files

| File | Purpose |
|---|---|
| `doc_to_csv/extract.py` | Readers, table cleaning and field detection |
| `doc_to_csv/output.py` | Safe CSV output |
| `doc_to_csv/__main__.py` | Command line for many files at once |
| `app.py` | Streamlit interface with preview and download |
| `tests/` | Tests for every step |

## Limits

- Scanned PDFs contain only pictures of text. They are detected and reported, but need OCR first.
- PDF tables are found best when they have ruled lines.
- Merged cells in Word repeat their text in every column they cover.

## Ideas for later

OCR for scans, tables without lines, and Excel output with one sheet per table.
