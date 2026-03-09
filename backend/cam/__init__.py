"""
CAM (Credit Appraisal Memorandum) Generation Module.
Produces professional DOCX and PDF documents from pipeline state.
"""
from backend.cam.cam_generator import generate_cam_docx
from backend.cam.pdf_converter import generate_cam_pdf

__all__ = ["generate_cam_docx", "generate_cam_pdf"]
