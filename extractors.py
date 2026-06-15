import os
import glob
import csv
import io
import streamlit as st
from PyPDF2 import PdfReader
from config import SUPPORTED_EXTENSIONS


def extract_text_from_pdf(file):
    try:
        pdf_reader = PdfReader(file)
        pages_text = []
        for i, page in enumerate(pdf_reader.pages):
            page_text = page.extract_text()
            if page_text and page_text.strip():
                pages_text.append({"text": page_text, "page": i + 1, "source": file.name})
        return pages_text
    except Exception as e:
        st.error(f"Error reading PDF '{file.name}': {e}")
        return []


def extract_text_from_docx(file):
    try:
        from docx import Document
        doc = Document(file)
        text = "\n".join([para.text for para in doc.paragraphs if para.text.strip()])
        if text.strip():
            return [{"text": text, "page": 1, "source": file.name}]
        return []
    except Exception as e:
        st.error(f"Error reading DOCX '{file.name}': {e}")
        return []


def extract_text_from_txt(file):
    try:
        text = file.read().decode("utf-8")
        if text.strip():
            return [{"text": text, "page": 1, "source": file.name}]
        return []
    except Exception as e:
        st.error(f"Error reading TXT '{file.name}': {e}")
        return []


def extract_text_from_csv(file):
    try:
        content = file.read().decode("utf-8")
        reader = csv.reader(io.StringIO(content))
        rows = [", ".join(row) for row in reader]
        text = "\n".join(rows)
        if text.strip():
            return [{"text": text, "page": 1, "source": file.name}]
        return []
    except Exception as e:
        st.error(f"Error reading CSV '{file.name}': {e}")
        return []


def extract_text(file):
    name = file.name.lower()
    if name.endswith(".pdf"):
        return extract_text_from_pdf(file)
    elif name.endswith(".docx"):
        return extract_text_from_docx(file)
    elif name.endswith(".txt"):
        return extract_text_from_txt(file)
    elif name.endswith(".csv"):
        return extract_text_from_csv(file)
    else:
        st.error(f"Unsupported file type: {file.name}")
        return []


def load_files_from_folder(folder_path):
    """Load all supported files from a local folder (including subfolders)."""
    all_pages = []
    found_files = []
    for filepath in glob.glob(os.path.join(folder_path, "**", "*.*"), recursive=True):
        if filepath.lower().endswith(SUPPORTED_EXTENSIONS):
            filename = os.path.basename(filepath)
            found_files.append(filename)
            try:
                with open(filepath, "rb") as f:
                    f.name = filename
                    pages = extract_text(f)
                    all_pages.extend(pages)
            except Exception as e:
                st.error(f"Error reading '{filename}': {e}")
    return all_pages, found_files
