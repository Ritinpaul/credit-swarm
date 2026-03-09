"""Phase 3.2 Decision Committee Agents"""
from backend.agents.decision.prosecutor_agent       import ProsecutorAgent
from backend.agents.decision.defense_agent          import DefenseAgent
from backend.agents.decision.judge_agent            import JudgeAgent
from backend.agents.decision.constitutional_auditor import ConstitutionalAuditor

__all__ = ["ProsecutorAgent", "DefenseAgent", "JudgeAgent", "ConstitutionalAuditor"]
