import streamlit as st
from pypdf import PdfReader

f = st.file_uploader("Upload a file", type=["pdf"])
if f is not None:
    reader = PdfReader(f)
    text = ""
    for page in reader.pages:
        text += page.extract_text()
    st.write(text)