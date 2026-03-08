"""
Base Agent class.
All 16 specialized agents inherit from this base class.
Provides: LLM client, ChromaDB access, WebSocket event emission,
retry logic, and standardized logging.
"""
from __future__ import annotations

import asyncio
import time
from abc import ABC, abstractmethod
from typing import Any, Optional

from loguru import logger
from tenacity import retry, stop_after_attempt, wait_exponential

from backend.core.llm_client import get_llm
from backend.core.vector_store import get_collection
from backend.core.schemas import AgentFinding, AgentLayer
from backend.api.ws import emit_event


class BaseAgent(ABC):
    """
    Abstract base for all Intelli-Credit agents.

    Subclasses must implement:
        async def run(self, state: dict) -> dict
    """

    name: str = "Base Agent"
    layer: AgentLayer = AgentLayer.META
    agent_id: int = 0

    def __init__(self, analysis_id: str):
        self.analysis_id = analysis_id
        self.llm = get_llm()
        self.collection = get_collection(f"intelli_credit_{analysis_id}")
        self._findings: list[AgentFinding] = []

    # ─── Lifecycle ───────────────────────────────────────────────────────────

    async def execute(self, state: dict) -> dict:
        """
        Public entry point. Handles logging, event emission, and timing.
        """
        logger.info(f"[{self.name}] ▶ Starting...")
        await self._emit("agent_started", {"status": "running"})
        start = time.monotonic()
        try:
            result = await self.run(state)
            elapsed = time.monotonic() - start
            logger.info(f"[{self.name}] ✓ Done in {elapsed:.1f}s")
            await self._emit("agent_started", {"status": "complete", "elapsed_s": round(elapsed, 1)})
            return result
        except Exception as e:
            logger.error(f"[{self.name}] ✗ Error: {e}")
            await self._emit("error", {"error": str(e)})
            raise

    @abstractmethod
    async def run(self, state: dict) -> dict:
        """
        Core agent logic. Must be implemented by every agent.
        Returns updated state dict with new findings appended.
        """
        ...

    # ─── Helpers ─────────────────────────────────────────────────────────────

    async def _emit(self, event_type: str, data: dict) -> None:
        """Emit a WebSocket event to the React frontend."""
        await emit_event(
            analysis_id=self.analysis_id,
            event_type=event_type,
            agent_name=self.name,
            agent_layer=self.layer.value,
            data=data,
        )

    async def _emit_finding(
        self,
        finding: str,
        confidence: float,
        source_doc: Optional[str] = None,
        source_page: Optional[int] = None,
        source_url: Optional[str] = None,
        risk_flag: bool = False,
    ) -> AgentFinding:
        """
        Record a finding and emit it to the frontend.
        All agents call this whenever they find something noteworthy.
        """
        record = AgentFinding(
            agent_name=self.name,
            agent_layer=self.layer,
            finding=finding,
            confidence=confidence,
            source_doc=source_doc,
            source_page=source_page,
            source_url=source_url,
            risk_flag=risk_flag,
        )
        self._findings.append(record)
        await self._emit("agent_finding", {
            "finding": finding,
            "confidence": confidence,
            "source_doc": source_doc,
            "source_page": source_page,
            "source_url": source_url,
            "risk_flag": risk_flag,
        })
        return record

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=2, max=10))
    async def _call_llm(self, prompt: str) -> str:
        """
        Call the LLM with automatic retry on failure.
        Tenacity: 3 attempts, exponential backoff 2-10s.
        """
        response = await asyncio.to_thread(self.llm.invoke, prompt)
        return response.content if hasattr(response, "content") else str(response)

    def search_knowledge(self, query: str, n_results: int = 5) -> list[dict]:
        """Search ingested documents via ChromaDB."""
        from backend.core.vector_store import similarity_search
        return similarity_search(self.collection, query, n_results)

    @property
    def findings(self) -> list[AgentFinding]:
        return self._findings
