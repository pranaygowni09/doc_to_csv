"""streamlit run app.py"""
import tempfile
from pathlib import Path

import pandas as pd
import streamlit as st

from doc_to_csv.extract import READERS, read
from doc_to_csv.output import files

st.set_page_config(page_title="Doc to CSV")
st.title("Doc to CSV")
st.caption("Extracts tables and labelled fields. Files are processed on this computer and are not stored.")
upload = st.file_uploader("Choose a document", type=[s[1:] for s in READERS])
if upload:
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / ("document" + Path(upload.name).suffix.lower())
        path.write_bytes(upload.getvalue())
        try:
            doc = read(path)
        except Exception as e:
            st.error(f"Could not read this file. {e}")
            st.stop()
    results = files(doc, Path(upload.name).stem)
    if not results:
        st.warning("No tables or labelled fields were found.")
    previews = doc.tables + ([[("field", "value"), *doc.fields]] if doc.fields else [])
    for (name, text), rows in zip(results.items(), previews):
        st.subheader(name)
        st.dataframe(pd.DataFrame(rows), hide_index=True)
        st.download_button("Download CSV", text.encode("utf-8-sig"), name, "text/csv", key=name)
