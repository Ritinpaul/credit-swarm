"""
CAM (Credit Appraisal Memorandum) Generation Module.
Produces professional DOCX and PDF documents from pipeline state.

Imports are deferred to avoid import-time crashes when optional
dependencies (fpdf2, python-docx) are not yet installed.
"""


def generate_cam_docx(state, output_dir):
    """Lazy-import wrapper for cam_generator.generate_cam_docx."""
    from backend.cam.cam_generator import generate_cam_docx as _gen
    return _gen(state, output_dir)


def generate_cam_pdf(state, output_dir):
    """Lazy-import wrapper for pdf_converter.generate_cam_pdf."""
    from backend.cam.pdf_converter import generate_cam_pdf as _gen
    return _gen(state, output_dir)


__all__ = ["generate_cam_docx", "generate_cam_pdf"]
