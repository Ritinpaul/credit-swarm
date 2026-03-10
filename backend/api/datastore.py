from typing import Dict
from backend.core.schemas import AnalysisResult

# Centralized in-memory store to avoid circular imports between routes and demo modules
_analysis_store: Dict[str, AnalysisResult] = {}
_pipeline_states: Dict[str, dict] = {}
