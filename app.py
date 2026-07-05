from pathlib import Path
from typing import Any
import uuid

import streamlit as st

from ai_engine import AIEngine
from fixer import DocumentFixer
from report import DocumentReport
from scanner import DocumentScanner

UPLOAD_DIR = Path(__file__).resolve().parent / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

st.set_page_config(page_title="DocMetaAI", page_icon="📄", layout="wide")
st.markdown(
    """
    <style>
    .stButton > button {
        width: 100%;
        height: 3em;
        border-radius: 0.8rem;
    }
    .block-container {
        padding-top: 1rem;
        padding-bottom: 2rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("DocMetaAI")
st.caption("Upload a Word document and use the web version of the assistant from your phone or computer.")
st.markdown("---")
st.markdown("<div style='text-align: center; font-size: 0.9em; color: #666;'>Created by <b>SK Debadatta</b></div>", unsafe_allow_html=True)

scanner = DocumentScanner()
report = DocumentReport()
fixer = DocumentFixer()
ai_engine = AIEngine()


def save_uploaded_file(uploaded_file: Any, base_dir: Path | None = None) -> Path:
    """Persist an uploaded DOCX file so later actions still work after reruns."""
    target_dir = base_dir or UPLOAD_DIR
    target_dir.mkdir(parents=True, exist_ok=True)

    original_name = Path(uploaded_file.name)
    safe_name = original_name.stem.replace(" ", "_")
    suffix = original_name.suffix.lower() or ".docx"
    output_path = target_dir / f"{safe_name}_{uuid.uuid4().hex}{suffix}"
    output_path.write_bytes(uploaded_file.getvalue())
    return output_path


uploaded_file = st.file_uploader("Upload a DOCX file", type=["docx"])

if uploaded_file is not None:
    input_path = save_uploaded_file(uploaded_file)
    st.session_state["input_path"] = str(input_path)
    st.success(f"File ready: {input_path.name}")
elif "input_path" in st.session_state:
    input_path = Path(st.session_state["input_path"])
    if input_path.exists():
        st.info(f"Using saved file: {input_path.name}")
    else:
        st.session_state.pop("input_path", None)
        st.info("Upload a DOCX file to begin.")
        st.stop()
else:
    st.info("Upload a DOCX file to begin.")
    st.stop()

if st.button("Analyze document"):
    with st.spinner("Scanning document..."):
        metrics = scanner.scan(str(input_path))
        health_score, health_label = report.compute_health(metrics)
        summary = report.format_document_summary(str(input_path), metrics, health_score, health_label)

    st.session_state["metrics"] = metrics
    st.session_state["health_score"] = health_score
    st.session_state["health_label"] = health_label
    st.session_state["summary"] = summary

if "summary" in st.session_state:
    st.subheader("Health report")
    st.success(f"Health Score: {st.session_state['health_score']} / 100 ({st.session_state['health_label']})")
    st.code(st.session_state["summary"], language="text")

if st.button("Apply fixes"):
    with st.spinner("Improving document..."):
        output_path = fixer.improve(str(input_path))
    st.success(f"Improved file saved as {output_path}")
    with open(output_path, "rb") as handle:
        st.download_button(
            label="Download improved DOCX",
            data=handle.read(),
            file_name=Path(output_path).name,
            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        )

if st.button("Get AI suggestions"):
    with st.spinner("Preparing suggestions..."):
        suggestions = ai_engine.get_suggestions(str(input_path))
    st.subheader("AI suggestions")
    st.write(suggestions)

if st.button("Export PDF"):
    with st.spinner("Exporting PDF..."):
        output_path = report.export_pdf(str(input_path))
    st.success(f"PDF saved as {output_path}")
    with open(output_path, "rb") as handle:
        st.download_button(
            label="Download PDF",
            data=handle.read(),
            file_name=Path(output_path).name,
            mime="application/pdf",
        )
