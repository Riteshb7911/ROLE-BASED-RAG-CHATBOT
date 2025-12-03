# app/utils/document_loader.py
"""
Document loader for FinSolve RAG chatbot.

Enhancements:
 - Reads .md and .csv files from any department folder under BASE_DATA_PATH
 - Converts CSV files into Markdown-style human-readable text
 - Automatically saves the converted .md file under 'converted_md/<dept>/'
 - Returns a list of dicts: {"text": <str>, "source": "<dept>/<filename>"}
"""

import os
import csv
import pandas as pd
from typing import List, Dict

# === Base data path ===
BASE_DATA_PATH = r"D:\codebasics_rag_project\resources\data"

# === Output folder for auto-converted CSVs ===
CONVERTED_MD_PATH = os.path.join(BASE_DATA_PATH, "converted_md")

def _read_markdown(file_path: str) -> str:
    """Read a Markdown file and return its text."""
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        print(f"⚠️ Error reading markdown {file_path}: {e}")
        return ""


def _read_csv_as_text(file_path: str, max_rows: int = 500) -> str:
    """
    Read a CSV file and convert it to Markdown-like readable text.
    Each row becomes a short, natural-language line.
    """
    lines = []
    try:
        df = pd.read_csv(file_path, nrows=max_rows)

        lines.append(f"### CSV File: {os.path.basename(file_path)}")
        lines.append(f"**Columns:** {', '.join(df.columns)}\n")

        for i, row in df.iterrows():
            row_text = "; ".join([f"{col}: {row[col]}" for col in df.columns])
            lines.append(f"- Row {i+1}: {row_text}")
        if len(df) >= max_rows:
            lines.append("... (truncated for length)")
    except Exception as e:
        print(f"⚠️ CSV read error in {file_path}: {e}")
        return ""

    return "\n".join(lines)


def _save_converted_markdown(dept: str, filename: str, content: str):
    """Save converted CSV text as a .md file for easy reference."""
    try:
        out_dir = os.path.join(CONVERTED_MD_PATH, dept)
        os.makedirs(out_dir, exist_ok=True)
        out_path = os.path.join(out_dir, filename.replace(".csv", ".md"))
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"✅ Saved converted markdown: {out_path}")
    except Exception as e:
        print(f"⚠️ Could not save converted file for {filename}: {e}")


def load_documents(departments: List[str]) -> List[Dict]:
    """
    Updated document loader:
    - Accepts department names (relative)
    - Accepts absolute folder paths
    - Accepts absolute file paths
    - Converts CSV → Markdown
    Returns list[{"text": str, "source": "dept/filename"}]
    """

    documents: List[Dict] = []
    base_path = os.path.abspath(BASE_DATA_PATH)

    # If empty -> load all departments
    if not departments:
        departments = [
            d for d in os.listdir(base_path)
            if os.path.isdir(os.path.join(base_path, d))
            and not d.lower().startswith("converted_md")
        ]

    def _append_file(abs_path: str, dept_hint: str):
        """Load a single file and append document."""
        lower = abs_path.lower()
        text = ""

        if lower.endswith(".md"):
            text = _read_markdown(abs_path)

        elif lower.endswith(".csv"):
            text = _read_csv_as_text(abs_path)
            if text:
                _save_converted_markdown(dept_hint, os.path.basename(abs_path), text)

        if text.strip():
            documents.append({
                "text": text,
                "source": f"{dept_hint}/{os.path.basename(abs_path)}"
            })

    for entry in departments:
        entry = str(entry).strip()

        # CASE 1: Absolute FILE path
        if os.path.isabs(entry) and os.path.isfile(entry):
            # dept = folder name of the file
            dept_name = os.path.basename(os.path.dirname(entry))
            _append_file(entry, dept_name)
            continue

        # CASE 2: Absolute FOLDER path
        if os.path.isabs(entry) and os.path.isdir(entry):
            dept_name = os.path.basename(os.path.normpath(entry))
            for filename in os.listdir(entry):
                abs_path = os.path.join(entry, filename)
                if os.path.isfile(abs_path):
                    _append_file(abs_path, dept_name)
            continue

        # CASE 3: Relative department name
        folder_path = os.path.join(base_path, entry)
        if os.path.isdir(folder_path):
            for filename in os.listdir(folder_path):
                abs_path = os.path.join(folder_path, filename)
                if os.path.isfile(abs_path):
                    _append_file(abs_path, entry)
            continue

        # else: skip invalid entries silently

    print(f"📚 Loaded total documents: {len(documents)}")
    return documents
